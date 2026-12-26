/**
 * @file	ctlsrv.c
 * @brief	Serveur de controle TCP local (127.0.0.1) pour piloter/inspecter l'emulateur.
 *
 * Protocole : une commande texte par ligne, une reponse par ligne ("ok ..." ou "err ...").
 * Les commandes sont executees dans le thread d'emulation (ctlsrv_poll, appele a chaque tour
 * de la boucle principale ET pendant un arret sur point d'arret), jamais dans le thread reseau.
 */
#if defined(_WIN32)
#include <winsock2.h>
#include <windows.h>
#endif
#include <compiler.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <SDL.h>
#include "np2.h"
#include <pccore.h>
#include <cpucore.h>
#include <keystat.h>
#include <vram/scrnsave.h>
#include <statsave.h>
#include <cbus/ideio.h>
#include <fdd/sxsi.h>
#include <sound/pcm86.h>
#include "taskmng.h"
#include "ctlsrv.h"
#include <io/iocore.h>
#include <font/font.h>
#include <i386c/ia32/segments.h>
#include <statsave.h>

extern uint8_t g_u8ControlState;
extern _PCM86 g_pcm86;
extern unsigned char g_atapilog[64][20];
extern unsigned int g_atapilog_n;
extern unsigned int g_sxsi_lastret, g_sxsi_lastsec;
extern unsigned char *g_pcmrec_buf; extern UINT64 *g_pcmrec_clk;
extern unsigned int g_pcmrec_n, g_pcmrec_cap; extern int g_pcmrec_on, g_pcmbreak;
extern unsigned int g_pcmrec_fmt[4096][3]; extern unsigned int g_pcmrec_nfmt;

#define CTL_REQ_MAX		512
#define CTL_RESP_MAX	(64 * 1024)
#define CTL_BP_MAX		64

static char s_req[CTL_REQ_MAX];
static char s_resp[CTL_RESP_MAX];
static volatile int s_pending = 0;
static volatile int s_paused = 0;
static volatile int s_inbreak = 0;
static volatile int s_step = 0;
static HANDLE s_evDone = NULL, s_evBreak = NULL;
static SOCKET s_listen = INVALID_SOCKET;
static struct { unsigned cs, ip; } s_bp[CTL_BP_MAX];
static int s_nbp = 0;
static unsigned s_hitcs = 0, s_hitip = 0;
static const char *s_hitwhy = "";

int g_ctl_hook = 0;

/* --- 11/12 : points d'arret sur ECRITURE memoire (adresses physiques ET lineaires) --- */
#define CTL_WP_MAX 8
int g_ctl_wp_n = 0;
static struct { UINT32 lo, hi; int brk; } s_wp[CTL_WP_MAX];
#define CTL_WLOG 256
static struct { UINT32 addr, val; unsigned cs, ip, sz, pg; } s_wlog[CTL_WLOG];
static unsigned s_wlog_n = 0;
static UINT32 s_wphit_addr = 0, s_wphit_val = 0;
static void do_break(unsigned cs, unsigned ip, const char *why);
void ctl_wpcheck(UINT32 address, int size, UINT32 value, int paging) {
	int i;
	for (i = 0; i < g_ctl_wp_n; i++) {
		if (address <= s_wp[i].hi && address + (UINT32)size - 1 >= s_wp[i].lo) {
			unsigned k = s_wlog_n++ % CTL_WLOG;
			s_wlog[k].addr = address; s_wlog[k].val = value; s_wlog[k].cs = CPU_CS; s_wlog[k].ip = (unsigned)CPU_PREV_EIP;
			s_wlog[k].sz = (unsigned)size; s_wlog[k].pg = (unsigned)paging;
			if (s_wp[i].brk) { s_wphit_addr = address; s_wphit_val = value; do_break(CPU_CS, (unsigned)CPU_PREV_EIP, "wp"); }
			return;
		}
	}
}

/* --- 11/12 : trace des interruptions (INT n, filtre AH optionnel) --- */
int g_ctl_int_n = 0;
static struct { int num, ah, brk; } s_it[16];
#define CTL_ILOG 256
static struct { unsigned num, type, cs, ip, ax, bx, cx, dx, si, di, ds, es; } s_ilog[CTL_ILOG];
static unsigned s_ilog_n = 0;
void ctl_intcheck(int num, int intrtype) {
	int i;
	for (i = 0; i < g_ctl_int_n; i++) {
		if (s_it[i].num == num && (s_it[i].ah < 0 || s_it[i].ah == (int)CPU_AH)) {
			unsigned k = s_ilog_n++ % CTL_ILOG;
			s_ilog[k].num = (unsigned)num; s_ilog[k].type = (unsigned)intrtype; s_ilog[k].cs = CPU_CS; s_ilog[k].ip = (unsigned)CPU_EIP;
			s_ilog[k].ax = CPU_AX; s_ilog[k].bx = CPU_BX; s_ilog[k].cx = CPU_CX; s_ilog[k].dx = CPU_DX;
			s_ilog[k].si = CPU_SI; s_ilog[k].di = CPU_DI; s_ilog[k].ds = CPU_DS; s_ilog[k].es = CPU_ES;
			if (s_it[i].brk) do_break(CPU_CS, (unsigned)CPU_EIP, "int");
			return;
		}
	}
}
static void update_hook(void) { g_ctl_hook = (s_nbp > 0 || s_step) ? 1 : 0; }

/* ---------------------------------------------------------------- commandes (thread emulation) */

static void c_regs(char *out) {
	sprintf(out, "ok ax=%04x bx=%04x cx=%04x dx=%04x si=%04x di=%04x bp=%04x sp=%04x "
			"cs=%04x ds=%04x es=%04x ss=%04x eip=%08x flags=%04x",
			(unsigned)CPU_AX, (unsigned)CPU_BX, (unsigned)CPU_CX, (unsigned)CPU_DX,
			(unsigned)CPU_SI, (unsigned)CPU_DI, (unsigned)CPU_BP, (unsigned)CPU_SP,
			(unsigned)CPU_CS, (unsigned)CPU_DS, (unsigned)CPU_ES, (unsigned)CPU_SS,
			(unsigned)CPU_EIP, (unsigned)CPU_FLAG);
}

static void c_mem(char *out, UINT32 addr, UINT32 len) {
	UINT32 i;
	char *p = out;
	if (len > 16384) len = 16384;
	p += sprintf(p, "ok ");
	for (i = 0; i < len; i++) {
		p += sprintf(p, "%02x", (unsigned)(memp_read8(addr + i) & 0xff));
	}
}


/* traduction adresse lineaire -> physique via les tables de pages (EMM386/V86 : les UMB sont pagines) */
static UINT32 rd32(UINT32 pa) {
	return (UINT32)(memp_read8(pa) & 0xff) | ((UINT32)(memp_read8(pa + 1) & 0xff) << 8) |
		((UINT32)(memp_read8(pa + 2) & 0xff) << 16) | ((UINT32)(memp_read8(pa + 3) & 0xff) << 24);
}
static int lin2phys(UINT32 lin, UINT32 *pa) {
	if (!(CPU_CR0 & 0x80000000u)) { *pa = lin; return 1; }
	{
		UINT32 pde = rd32((CPU_CR3 & 0xfffff000u) + ((lin >> 22) & 0x3ff) * 4), pte;
		if (!(pde & 1)) return 0;
		if ((pde & 0x80) && (CPU_CR4 & 0x10)) { *pa = (pde & 0xffc00000u) | (lin & 0x3fffff); return 1; }
		pte = rd32((pde & 0xfffff000u) + ((lin >> 12) & 0x3ff) * 4);
		if (!(pte & 1)) return 0;
		*pa = (pte & 0xfffff000u) | (lin & 0xfff);
		return 1;
	}
}
static void c_lmem(char *out, UINT32 lin, UINT32 len) {
	UINT32 i, pa; char *p = out;
	if (len > 16384) len = 16384;
	p += sprintf(p, "ok ");
	for (i = 0; i < len; i++) {
		if (lin2phys(lin + i, &pa)) p += sprintf(p, "%02x", (unsigned)(memp_read8(pa) & 0xff));
		else p += sprintf(p, "??");
	}
}

static int hexbytes(const char *h, unsigned char *buf, int max) {
	int n = 0; unsigned v;
	while (h[0] && h[1] && n < max && sscanf(h, "%2x", &v) == 1) { buf[n++] = (unsigned char)v; h += 2; }
	return n;
}

static void c_text(char *out) {
	int r, c;
	char *p = out;
	p += sprintf(p, "ok ");
	for (r = 0; r < 25; r++) {
		for (c = 0; c < 80; c++) {
			UINT32 a = 0xA0000 + (r * 80 + c) * 2;
			unsigned lo = memp_read8(a) & 0xff, hi = memp_read8(a + 1) & 0xff;
			char ch = ' ';
			if (hi == 0 && lo >= 0x20 && lo < 0x7f) ch = (char)lo;
			else if (hi != 0) ch = '#';
			*p++ = ch;
		}
		*p++ = '|';
	}
	*p = '\0';
}

static void c_pcmsave(char *out, const char *path) {
	char fn[400];
	FILE *f;
	unsigned i;
	sprintf(fn, "%s.raw", path);
	f = fopen(fn, "wb"); if (!f) { strcpy(out, "err open raw"); return; }
	fwrite(g_pcmrec_buf, 1, g_pcmrec_n, f); fclose(f);
	sprintf(fn, "%s.clk", path);
	f = fopen(fn, "wb"); if (!f) { strcpy(out, "err open clk"); return; }
	fwrite(g_pcmrec_clk, 8, (g_pcmrec_n + 15) >> 4, f); fclose(f);
	sprintf(fn, "%s.fmt", path);
	f = fopen(fn, "w"); if (!f) { strcpy(out, "err open fmt"); return; }
	fprintf(f, "realclock %u\nbaseclock %u\nmultiple %u\nbytes %u\n", (unsigned)pccore.realclock, (unsigned)pccore.baseclock, (unsigned)pccore.multiple, g_pcmrec_n);
	for (i = 0; i < g_pcmrec_nfmt; i++) fprintf(f, "fmt %u %u %u\n", g_pcmrec_fmt[i][0], g_pcmrec_fmt[i][1], g_pcmrec_fmt[i][2]);
	fclose(f);
	sprintf(out, "ok bytes=%u formats=%u", g_pcmrec_n, g_pcmrec_nfmt);
}

/* 13/12 : relais. Sauve le tampon courant (comme pcmsave) puis garde [off, n) en tete du tampon,
   sans arreter l'enregistrement : chevauchement entre deux morceaux successifs, aucune perte. off arrondi a 16. */
static void c_pcmcut(char *out, unsigned off, const char *path) {
	unsigned n = g_pcmrec_n, i, j, k, f0 = 0;
	char tmp[128];
	c_pcmsave(out, path);
	if (strncmp(out, "ok", 2)) return;
	off &= ~15u; if (off > (n & ~15u)) off = n & ~15u;
	k = n - off;
	memmove(g_pcmrec_buf, g_pcmrec_buf + off, k);
	memmove(g_pcmrec_clk, g_pcmrec_clk + (off >> 4), ((k + 15) >> 4) * 8);
	for (i = 0; i < g_pcmrec_nfmt; i++) if (g_pcmrec_fmt[i][0] <= off) f0 = i;
	for (i = f0, j = 0; i < g_pcmrec_nfmt; i++, j++) {
		g_pcmrec_fmt[j][0] = (i == f0) ? 0 : g_pcmrec_fmt[i][0] - off;
		g_pcmrec_fmt[j][1] = g_pcmrec_fmt[i][1]; g_pcmrec_fmt[j][2] = g_pcmrec_fmt[i][2];
	}
	if (g_pcmrec_nfmt) g_pcmrec_nfmt = j;
	g_pcmrec_n = k;
	sprintf(tmp, " cut=%u off=%u keep=%u", n, off, k); strcat(out, tmp);
}

static void c_exec(const char *line, char *out) {
	char cmd[32], sub[32];
	unsigned a = 0, b = 0, d = 0, vc = 0;
	char path[300];

	out[0] = '\0';
	if (sscanf(line, "%31s", cmd) != 1) { strcpy(out, "err empty"); return; }
	if (!strcmp(cmd, "ping")) { strcpy(out, "ok pong"); return; }
	if (!strcmp(cmd, "regs")) { c_regs(out); return; }
	if (!strcmp(cmd, "text")) { c_text(out); return; }
	if (!strcmp(cmd, "nowait") && sscanf(line, "%*s %u", &a) == 1) {
		np2oscfg.NOWAIT = (UINT8)(a ? 1 : 0); np2oscfg.DRAW_SKIP = (UINT8)(a ? 20 : 0);
		sprintf(out, "ok nowait=%d", (int)np2oscfg.NOWAIT); return;
	}
	if (!strcmp(cmd, "clock")) {
		sprintf(out, "ok clock=%llu realclock=%u pcmbytes=%u", (unsigned long long)(CPU_CLOCK + CPU_BASECLOCK - CPU_REMCLOCK), (unsigned)pccore.realclock, g_pcmrec_n); return;
	}
	if (!strcmp(cmd, "state")) {
		sprintf(out, "ok %s hit=%04x:%04x why=%s nbp=%d", s_paused ? "paused" : "running", s_hitcs, s_hitip, s_hitwhy, s_nbp);
		return;
	}
	if (!strcmp(cmd, "bp") && sscanf(line, "%*s %31s", sub) == 1) {
		int i;
		if (!strcmp(sub, "add") && sscanf(line, "%*s %*s %x %x", &a, &b) == 2) {
			if (s_nbp < CTL_BP_MAX) { s_bp[s_nbp].cs = a; s_bp[s_nbp].ip = b; s_nbp++; }
			update_hook(); sprintf(out, "ok nbp=%d", s_nbp); return;
		}
		if (!strcmp(sub, "del") && sscanf(line, "%*s %*s %x %x", &a, &b) == 2) {
			for (i = 0; i < s_nbp; i++) if (s_bp[i].cs == a && s_bp[i].ip == b) { s_bp[i] = s_bp[--s_nbp]; break; }
			update_hook(); sprintf(out, "ok nbp=%d", s_nbp); return;
		}
		if (!strcmp(sub, "clear")) { s_nbp = 0; update_hook(); strcpy(out, "ok"); return; }
		if (!strcmp(sub, "list")) {
			char *p = out; p += sprintf(p, "ok");
			for (i = 0; i < s_nbp; i++) p += sprintf(p, " %04x:%04x", s_bp[i].cs, s_bp[i].ip);
			return;
		}
	}
	if (!strcmp(cmd, "step")) { s_step = 1; s_paused = 0; update_hook(); strcpy(out, "ok"); return; }
	if (!strcmp(cmd, "pcmbreak")) { g_pcmbreak = 1; strcpy(out, "ok armed"); return; }
	if (!strcmp(cmd, "pcmrec") && sscanf(line, "%*s %31s", sub) == 1) {
		if (!strcmp(sub, "on")) {
			if (!g_pcmrec_buf) {
				g_pcmrec_cap = 192u * 1024 * 1024;
				g_pcmrec_buf = (unsigned char *)malloc(g_pcmrec_cap);
				g_pcmrec_clk = (UINT64 *)malloc((g_pcmrec_cap >> 4) * 8 + 8);
				if (!g_pcmrec_buf || !g_pcmrec_clk) { strcpy(out, "err nomem"); return; }
			}
			g_pcmrec_n = 0; g_pcmrec_nfmt = 0; g_pcmrec_on = 1; strcpy(out, "ok recording"); return;
		}
		if (!strcmp(sub, "off")) { g_pcmrec_on = 0; sprintf(out, "ok bytes=%u", g_pcmrec_n); return; }
		if (!strcmp(sub, "status")) { sprintf(out, "ok on=%d bytes=%u fifo=%02x dactrl=%02x", g_pcmrec_on, g_pcmrec_n, (unsigned)g_pcm86.fifo, (unsigned)g_pcm86.dactrl); return; }
	}
	if (!strcmp(cmd, "pcmsave") && sscanf(line, "%*s %299[^\r\n]", path) == 1) { c_pcmsave(out, path); return; }
	if (!strcmp(cmd, "pcmcut") && sscanf(line, "%*s %u %299[^\r\n]", &a, path) == 2) {
		if (!g_pcmrec_buf) { strcpy(out, "err not recording"); return; }
		c_pcmcut(out, a, path); return;
	}
	if (!strcmp(cmd, "atapilog")) {
		char *p = out; unsigned n = g_atapilog_n, i, k;
		p += sprintf(p, "ok total=%u", n);
		for (i = (n > 24 ? n - 24 : 0); i < n; i++) {
			unsigned char *e = g_atapilog[i & 63];
			p += sprintf(p, " |");
			for (k = 0; k < 12; k++) p += sprintf(p, "%02x", e[k]);
			p += sprintf(p, " sk=%02x asc=%02x%02x media=%02x d%u", e[12], e[14], e[13], e[15], e[16]);
		}
		return;
	}
	if (!strcmp(cmd, "ide")) {
		char *p = out; int i;
		p += sprintf(p, "ok usecdecc=%d lastret=%02x lastsec=%u", (int)np2cfg.usecdecc, g_sxsi_lastret, g_sxsi_lastsec);
		for (i = 0; i < 4; i++) {
			SXSIDEV sx = sxsi_getptr((REG8)i);
			IDEDRV dr = &ideio.dev[i >> 1].drv[i & 1];
			p += sprintf(p, " | d%d cfgtype=%d sxsi(devtype=%d flag=%02x) drv(device=%d media=%02x status=%02x err=%02x sk=%02x asc=%04x cmd=%02x)",
					i, (int)np2cfg.idetype[i], sx ? (int)sx->devtype : -1, sx ? (unsigned)sx->flag : 0,
					(int)dr->device, (unsigned)dr->media, (unsigned)dr->status, (unsigned)dr->error,
					(unsigned)dr->sk, (unsigned)dr->asc, (unsigned)dr->cmd);
		}
		return;
	}
	if (!strcmp(cmd, "lmem") && sscanf(line, "%*s %x %u", &a, &b) == 2) { c_lmem(out, a, b); return; }
	if (!strcmp(cmd, "lmemseg") && sscanf(line, "%*s %x %x %u", &a, &b, &d) == 3) { c_lmem(out, (a << 4) + b, d); return; }
	if (!strcmp(cmd, "cr")) { sprintf(out, "ok cr0=%08x cr3=%08x cr4=%08x", (unsigned)CPU_CR0, (unsigned)CPU_CR3, (unsigned)CPU_CR4); return; }
	if (!strcmp(cmd, "mem") && sscanf(line, "%*s %x %u", &a, &b) == 2) { c_mem(out, a, b); return; }
	if (!strcmp(cmd, "memseg") && sscanf(line, "%*s %x %x %u", &a, &b, &d) == 3) {
		c_mem(out, (a << 4) + b, d); return;
	}
	if (!strcmp(cmd, "shot") && sscanf(line, "%*s %299[^\r\n]", path) == 1) {
		SCRNSAVE bmp = scrnsave_create();
		if (bmp) {
			BRESULT r = scrnsave_writebmp(bmp, path, SCRNSAVE_AUTO);
			scrnsave_destroy(bmp);
			sprintf(out, "%s", r == SUCCESS ? "ok" : "err write");
		} else strcpy(out, "err nobmp");
		return;
	}
	if (!strcmp(cmd, "keydown") && sscanf(line, "%*s %x", &a) == 1) { keystat_senddata((REG8)(a & 0x7f)); strcpy(out, "ok"); return; }
	if (!strcmp(cmd, "keyup") && sscanf(line, "%*s %x", &a) == 1) { keystat_senddata((REG8)((a & 0x7f) | 0x80)); strcpy(out, "ok"); return; }
	if (!strcmp(cmd, "mousemove")) {
		int dx = 0, dy = 0; SDL_Event ev;
		if (sscanf(line, "%*s %d %d", &dx, &dy) == 2) {
			memset(&ev, 0, sizeof(ev));
			ev.type = SDL_MOUSEMOTION; ev.motion.xrel = dx; ev.motion.yrel = dy;
			SDL_PushEvent(&ev); strcpy(out, "ok"); return;
		}
	}
	if (!strcmp(cmd, "mousebtn") && sscanf(line, "%*s %u %u", &a, &b) == 2) {
		SDL_Event ev; memset(&ev, 0, sizeof(ev));
		ev.type = b ? SDL_MOUSEBUTTONDOWN : SDL_MOUSEBUTTONUP;
		ev.button.button = (Uint8)a; ev.button.state = b ? SDL_PRESSED : SDL_RELEASED; ev.button.clicks = 1;
		SDL_PushEvent(&ev); strcpy(out, "ok"); return;
	}
	if (!strcmp(cmd, "savestate")) { g_u8ControlState = 1; strcpy(out, "ok"); return; }
	if (!strcmp(cmd, "loadstate")) { g_u8ControlState = 2; strcpy(out, "ok"); return; }
	/* 17/12 : boite noire : etat complet de la machine dans un fichier au choix */
	if (!strcmp(cmd, "stsave") && sscanf(line, "%*s %299[^\r\n]", path) == 1) { sprintf(out, "ok stsave=%d", statsave_save(path)); return; }
	if (!strcmp(cmd, "stload") && sscanf(line, "%*s %299[^\r\n]", path) == 1) { sprintf(out, "ok stload=%d", statsave_load(path)); return; }
	if (!strcmp(cmd, "pause")) { s_paused = 1; strcpy(out, "ok paused"); return; }
	if (!strcmp(cmd, "resume")) { s_paused = 0; strcpy(out, "ok running"); return; }
	/* ---- 11/12 : ecriture memoire / registres / glyphes / points d'arret ecriture / trace INT ---- */
	if ((!strcmp(cmd, "wmem") || !strcmp(cmd, "lwmem") || !strcmp(cmd, "wmemseg") || !strcmp(cmd, "lwmemseg"))) {
		static unsigned char buf[4096]; char hx[CTL_REQ_MAX]; UINT32 ad; int n, i, lin = (cmd[0] == 'l');
		if (strstr(cmd, "seg")) { if (sscanf(line, "%*s %x %x %511s", &a, &b, hx) != 3) { strcpy(out, "err args"); return; } ad = (a << 4) + b; }
		else { if (sscanf(line, "%*s %x %511s", &a, hx) != 2) { strcpy(out, "err args"); return; } ad = a; }
		n = hexbytes(hx, buf, sizeof(buf));
		for (i = 0; i < n; i++) {
			UINT32 pa = ad + i;
			if (lin && !lin2phys(ad + i, &pa)) { sprintf(out, "err nopage %x", ad + i); return; }
			memp_write8(pa, buf[i]);
		}
		sprintf(out, "ok wrote=%d", n); return;
	}
	if (!strcmp(cmd, "setreg") && sscanf(line, "%*s %31s %x", sub, &a) == 2) {
		if (!strcmp(sub, "ax")) CPU_AX = (UINT16)a; else if (!strcmp(sub, "bx")) CPU_BX = (UINT16)a;
		else if (!strcmp(sub, "cx")) CPU_CX = (UINT16)a; else if (!strcmp(sub, "dx")) CPU_DX = (UINT16)a;
		else if (!strcmp(sub, "si")) CPU_SI = (UINT16)a; else if (!strcmp(sub, "di")) CPU_DI = (UINT16)a;
		else if (!strcmp(sub, "bp")) CPU_BP = (UINT16)a; else if (!strcmp(sub, "sp")) CPU_SP = (UINT16)a;
		else if (!strcmp(sub, "eip")) CPU_EIP = a; else if (!strcmp(sub, "flags")) CPU_FLAG = (UINT16)a;
		else if (!strcmp(sub, "ds")) LOAD_SEGREG(CPU_DS_INDEX, (UINT16)a);
		else if (!strcmp(sub, "es")) LOAD_SEGREG(CPU_ES_INDEX, (UINT16)a);
		else { strcpy(out, "err reg (ax bx cx dx si di bp sp eip flags ds es)"); return; }
		c_regs(out); return;
	}
	if (!strcmp(cmd, "gdc")) {
		/* 11/12 : etat d'affichage graphique : page accedee/affichee, parametres SCROLL du GDC esclave (SAD/LEN x4) */
		int i; char *p = out;
		p += sprintf(p, "ok access=%u disp=%u grphdisp=%x scroll=", (unsigned)gdcs.access, (unsigned)gdcs.disp, (unsigned)gdcs.grphdisp);
		for (i = 0; i < 16; i++) p += sprintf(p, "%02x", (unsigned)gdc.s.para[GDC_SCROLL + i]);
		p += sprintf(p, " mscroll=");
		for (i = 0; i < 16; i++) p += sprintf(p, "%02x", (unsigned)gdc.m.para[GDC_SCROLL + i]);
		return;
	}
	if (!strcmp(cmd, "vram") && sscanf(line, "%*s %u %u %x %u", &a, &b, &vc, &d) == 4) {
		/* 11/12 : vram PAGE(0/1) PLAN(0=B 1=R 2=G 3=E) OFF LEN : lecture brute de mem[] (sans passer par la page d'acces) */
		static const UINT32 pl[4] = { VRAM_B, VRAM_R, VRAM_G, VRAM_E };
		UINT32 base = (a ? VRAM_STEP : 0) + pl[b & 3], i; char *p = out;
		if (d > 8000) d = 8000;
		p += sprintf(p, "ok ");
		for (i = 0; i < d; i++) p += sprintf(p, "%02x", (unsigned)mem[base + ((vc + i) & 0x7fff)]);
		return;
	}
	if (!strcmp(cmd, "cg") && sscanf(line, "%*s %x", &a) == 1) {
		/* mot de cellule VRAM texte (ex. 7656 pour le gaiji 0x7776) -> 16 octets moitie gauche + 16 moitie droite */
		UINT32 base = (a & 0x7f7f) << 4; int i; char *p = out;
		p += sprintf(p, "ok L=");
		for (i = 0; i < 16; i++) p += sprintf(p, "%02x", (unsigned)fontrom[base + i]);
		p += sprintf(p, " R=");
		for (i = 0; i < 16; i++) p += sprintf(p, "%02x", (unsigned)fontrom[base + 0x800 + i]);
		return;
	}
	if (!strcmp(cmd, "textraw") && sscanf(line, "%*s %u %u", &a, &b) == 2) {
		/* rangees a..b : mots de cellule (texte) + attributs */
		unsigned r, c; char *p = out; p += sprintf(p, "ok");
		for (r = a; r <= b && r < 25; r++) {
			p += sprintf(p, " |%u:", r);
			for (c = 0; c < 80; c++) {
				UINT32 ad = 0xA0000 + (r * 80 + c) * 2;
				p += sprintf(p, "%02x%02x.%02x ", (unsigned)(memp_read8(ad + 1) & 0xff), (unsigned)(memp_read8(ad) & 0xff), (unsigned)(memp_read8(0xA2000 + (r * 80 + c) * 2) & 0xff));
			}
		}
		return;
	}
	if (!strcmp(cmd, "wp") && sscanf(line, "%*s %31s", sub) == 1) {
		unsigned brk = 1; int i;
		if ((!strcmp(sub, "add") || !strcmp(sub, "log")) && sscanf(line, "%*s %*s %x %x", &a, &b) == 2) {
			if (g_ctl_wp_n >= CTL_WP_MAX) { strcpy(out, "err full"); return; }
			if (!strcmp(sub, "log")) brk = 0;
			s_wp[g_ctl_wp_n].lo = a; s_wp[g_ctl_wp_n].hi = b; s_wp[g_ctl_wp_n].brk = (int)brk; g_ctl_wp_n++;
			sprintf(out, "ok nwp=%d", g_ctl_wp_n); return;
		}
		if (!strcmp(sub, "clear")) { g_ctl_wp_n = 0; strcpy(out, "ok"); return; }
		if (!strcmp(sub, "list")) { char *p = out; p += sprintf(p, "ok"); for (i = 0; i < g_ctl_wp_n; i++) p += sprintf(p, " %x-%x%s", s_wp[i].lo, s_wp[i].hi, s_wp[i].brk ? "" : "(log)"); return; }
		if (!strcmp(sub, "hit")) { sprintf(out, "ok addr=%x val=%x", s_wphit_addr, s_wphit_val); return; }
		if (!strcmp(sub, "logread")) {
			char *p = out; unsigned n = s_wlog_n, k;
			p += sprintf(p, "ok total=%u", n);
			for (k = (n > 200 ? n - 200 : 0); k < n; k++) { unsigned j = k % CTL_WLOG; p += sprintf(p, " |%x=%x/%u%s @%04x:%04x", s_wlog[j].addr, s_wlog[j].val, s_wlog[j].sz, s_wlog[j].pg ? "L" : "", s_wlog[j].cs, s_wlog[j].ip); }
			return;
		}
		if (!strcmp(sub, "logclear")) { s_wlog_n = 0; strcpy(out, "ok"); return; }
	}
	if (!strcmp(cmd, "int") && sscanf(line, "%*s %31s", sub) == 1) {
		int i; int ah = -1;
		if ((!strcmp(sub, "log") || !strcmp(sub, "break")) && sscanf(line, "%*s %*s %x", &a) == 1) {
			if (g_ctl_int_n >= 16) { strcpy(out, "err full"); return; }
			if (sscanf(line, "%*s %*s %*x %x", &b) == 1) ah = (int)b;
			s_it[g_ctl_int_n].num = (int)a; s_it[g_ctl_int_n].ah = ah; s_it[g_ctl_int_n].brk = !strcmp(sub, "break"); g_ctl_int_n++;
			sprintf(out, "ok nint=%d", g_ctl_int_n); return;
		}
		if (!strcmp(sub, "clear")) { g_ctl_int_n = 0; strcpy(out, "ok"); return; }
		if (!strcmp(sub, "logclear")) { s_ilog_n = 0; strcpy(out, "ok"); return; }
		if (!strcmp(sub, "logread")) {
			char *p = out; unsigned n = s_ilog_n, k;
			p += sprintf(p, "ok total=%u", n);
			for (k = (n > 200 ? n - 200 : 0); k < n; k++) { unsigned j = k % CTL_ILOG;
				p += sprintf(p, " |int%02x t%u @%04x:%04x ax=%04x bx=%04x cx=%04x dx=%04x si=%04x di=%04x ds=%04x es=%04x", s_ilog[j].num, s_ilog[j].type, s_ilog[j].cs, s_ilog[j].ip,
					s_ilog[j].ax, s_ilog[j].bx, s_ilog[j].cx, s_ilog[j].dx, s_ilog[j].si, s_ilog[j].di, s_ilog[j].ds, s_ilog[j].es); }
			return;
		}
	}
	if (!strcmp(cmd, "help")) {
		strcpy(out, "ok ping regs text textraw cg nowait clock state bp(add/del/clear/list) step waitbreak pause resume pcmrec pcmsave pcmbreak atapilog ide mem memseg lmem lmemseg wmem wmemseg lwmem lwmemseg setreg wp(add/log/clear/list/hit/logread/logclear) int(log/break/clear/logread/logclear) cr shot keydown keyup mousemove mousebtn savestate loadstate quit");
		return;
	}
	if (!strcmp(cmd, "quit")) { taskmng_exit(); s_paused = 0; strcpy(out, "ok bye"); return; }
	sprintf(out, "err unknown or bad args: %s", cmd);
}

static void service(void) {
	if (s_pending) {
		c_exec(s_req, s_resp);
		s_pending = 0;
		SetEvent(s_evDone);
	}
}

/** Appele depuis la boucle principale d'emulation (thread emulation). */
void ctlsrv_poll(void) {
	service();
	while (s_paused) {
		taskmng_rol();
		if (!taskmng_isavail()) break;
		service();
		SDL_Delay(1);
	}
}

/** Arret demande depuis l'interieur de la boucle CPU (point d'arret / pas / FIFO). */
static void do_break(unsigned cs, unsigned ip, const char *why) {
	if (s_inbreak) return;
	s_inbreak = 1; s_paused = 1; s_step = 0; update_hook();
	s_hitcs = cs; s_hitip = ip; s_hitwhy = why;
	SetEvent(s_evBreak);
	while (s_paused) {
		SDL_PumpEvents();
		service();
		if (!taskmng_isavail()) break;
		SDL_Delay(1);
	}
	s_inbreak = 0;
}

void ctl_hook(unsigned int cs, unsigned int eip) {
	int i;
	if (s_step) { do_break(cs, eip, "step"); return; }
	for (i = 0; i < s_nbp; i++) {
		if (s_bp[i].cs == cs && s_bp[i].ip == eip) { do_break(cs, eip, "bp"); return; }
	}
}

void ctl_pcmbreak_hit(void) { do_break((unsigned)CPU_CS, (unsigned)CPU_EIP, "pcmout"); }

/* ---------------------------------------------------------------- thread reseau */

static int sendall(SOCKET s, const char *buf, int n) {
	while (n > 0) {
		int k = send(s, buf, n, 0);
		if (k <= 0) return -1;
		buf += k; n -= k;
	}
	return 0;
}

static DWORD WINAPI srv_thread(LPVOID unused) {
	(void)unused;
	for (;;) {
		SOCKET c = accept(s_listen, NULL, NULL);
		char acc[CTL_REQ_MAX];
		int have = 0;
		if (c == INVALID_SOCKET) break;
		for (;;) {
			int k = recv(c, acc + have, (int)sizeof(acc) - 1 - have, 0), i;
			if (k <= 0) break;
			have += k;
			for (;;) {
				char *nl = memchr(acc, '\n', have);
				int len;
				if (!nl) break;
				len = (int)(nl - acc);
				if (len > 0 && acc[len - 1] == '\r') len--;
				if (len >= CTL_REQ_MAX) len = CTL_REQ_MAX - 1;
				memcpy(s_req, acc, len); s_req[len] = '\0';
				i = (int)(nl - acc) + 1;
				memmove(acc, acc + i, have - i); have -= i;
				if (!strncmp(s_req, "waitbreak", 9)) {		/* gere ici : attend un arret sans bloquer l'emulation */
					int ms = 5000; DWORD r;
					sscanf(s_req, "%*s %d", &ms);
					r = WaitForSingleObject(s_evBreak, (DWORD)ms);
					if (r == WAIT_OBJECT_0) { ResetEvent(s_evBreak); sprintf(s_resp, "ok hit %04x:%04x %s", s_hitcs, s_hitip, s_hitwhy); }
					else strcpy(s_resp, "ok timeout");
				} else {
					ResetEvent(s_evDone);
					s_pending = 1;
					if (WaitForSingleObject(s_evDone, 10000) != WAIT_OBJECT_0) {
						s_pending = 0;
						strcpy(s_resp, "err timeout");
					}
				}
				if (sendall(c, s_resp, (int)strlen(s_resp)) || sendall(c, "\n", 1)) { have = -1; break; }
			}
			if (have < 0) break;
			if (have >= (int)sizeof(acc) - 1) have = 0;
		}
		closesocket(c);
	}
	return 0;
}

void ctlsrv_start(int port) {
	WSADATA wsa;
	struct sockaddr_in addr;
	if (port <= 0) return;
	if (WSAStartup(MAKEWORD(2, 2), &wsa)) return;
	s_listen = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
	if (s_listen == INVALID_SOCKET) return;
	memset(&addr, 0, sizeof(addr));
	addr.sin_family = AF_INET;
	addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);		/* local uniquement */
	addr.sin_port = htons((unsigned short)port);
	if (bind(s_listen, (struct sockaddr *)&addr, sizeof(addr)) || listen(s_listen, 2)) {
		fprintf(stderr, "ctlsrv: bind/listen impossible sur le port %d\n", port);
		closesocket(s_listen); s_listen = INVALID_SOCKET; return;
	}
	s_evDone = CreateEvent(NULL, TRUE, FALSE, NULL);
	s_evBreak = CreateEvent(NULL, TRUE, FALSE, NULL);
	CreateThread(NULL, 0, srv_thread, NULL, 0, NULL);
	fprintf(stderr, "ctlsrv: ecoute sur 127.0.0.1:%d\n", port);
}
