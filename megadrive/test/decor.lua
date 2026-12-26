-- decor.sh : a chaque trame, compare le plan B et ses motifs (memoire video) au decor d'origine, sur les 200 lignes affichees
local D=os.getenv("TESTDIR"); local e=function(n) return tonumber(os.getenv(n)) end; local N,L,a=e("NIV"),e("LIMITE"),e("ETAT"); local DEF,NV=e("DEFIL"),e("NIVA"); local LG,LN,LR,DEB=e("LIG"),e("LIGN"),e("LIGR"),e("DEBUT")
client.speedmode(6400); client.unpause(); local r=mainmemory.read_u16_be; local w=mainmemory.write_u16_be
local function lit(p) local f=io.open(p,"rb"); local s=f:read("*a"); f:close(); return s end
local T=lit(os.getenv("SRC").."decors.bin"); local C=lit(os.getenv("SRC").."cartes.bin"); local ot,oc=e("OT"),e("OC"); local B=string.byte
local log=io.open(D.."decor"..N..".txt","w"); local vues,bad,cases,maxd,cap=0,0,0,0,0; local pret=false; local der=0
for i=1,900 do if mainmemory.read_u16_be(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if mainmemory.read_u16_be(a+12)==3 then break end end; mainmemory.write_u16_be(a+48,1)   -- titre, puis directement la demo 1
for f=1,40000 do emu.frameadvance(); local n=r(a)
 if not pret and n>=20 then w(a+34,1234); w(a+36,777); w(a+38,L); w(a+32,N); pret=true; while r(a)>=20 do emu.frameadvance() end; n=r(a) end
 if pret and r(NV)==N and n>DEB and n~=der then der=n
  local v=(-(memory.read_u16_be(2,"VSRAM"))-12)%256; local d=r(DEF); d=(d-((d-v)%256))%65536; if d>maxd then maxd=d end
  local m=memory.read_bytes_as_array(0xE000,2048,"VRAM"); local g=memory.read_bytes_as_array(0,0xC000,"VRAM"); vues=vues+1; local k=0; local bas,haut=999,-1
  for l=0,199 do local y=(199-l+d)%65536; local rg=math.floor(y/8); local li=7-y%8; local h=(r(LG+2*((r(LN)-(r(LR)-rg)%8192)%50))*28)%32768;   -- rangee de la carte : les 50 dernieres tournent avant les boss
   local ml=((24-rg)%32)*64
   for x=0,27 do local q=oc+((h+x)%32768)*2; local c=B(C,q+1)*256+B(C,q+2); local z=m[ml+x*2+1]*256+m[ml+x*2+2]; local s=ot+(c%1024)*32+li*4; local u=(z%2048)*32+li*4
    if math.floor(c/8192)%2~=math.floor(z/8192)%2 or u+4>0xC000 or g[u+1]~=B(T,s+1) or g[u+2]~=B(T,s+2) or g[u+3]~=B(T,s+3) or g[u+4]~=B(T,s+4) then k=k+1; if l<bas then bas=l end; if l>haut then haut=l end end end end
  if k>0 then bad=bad+1; cases=cases+k; if bad<=6 then log:write("image ",n," defil ",d," : ",k," segments faux, lignes ",bas," a ",haut,"\n") end; if cap<2 and k>8 then cap=cap+1; client.screenshot(D.."decor"..N.."_"..cap..".png") end end
 end
 if pret and r(a+12)==1 then break end end
log:write("niveau ",N," : ",vues," images controlees, ",bad," fausses, ",cases," segments ; defilement ",maxd,"\n"); log:close(); client.exit()
