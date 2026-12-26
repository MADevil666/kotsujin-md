-- boss.sh : pendant le decor en boucle, plan A de la memoire video compare a la liste de la page affichee (boulettes, etoiles, fumees), tuiles des boulettes comparees a la cartouche et aux tampons
local D=os.getenv("TESTDIR"); local e=function(n) return tonumber(os.getenv(n)) end; local N,L,a,DEB=e("NIV"),e("LIMITE"),e("ETAT"),e("DEBUT")
client.speedmode(6400); client.unpause(); local r=mainmemory.read_u16_be; local w=mainmemory.write_u16_be; local P,ET,EN,EP=e("BALPRET"),e("ETOC"),e("ETON"),e("ETOPAGE"); local MX=e("MAXETO"); local NC,BT=e("BALNC"),e("BALT"); local TD,BN=e("TDECOR"),e("BALN")
local f=io.open(os.getenv("SRC").."bal_tuiles.bin","rb"); local TU=f:read("*a"); f:close()
local log=io.open(D.."boss"..N..".txt","w"); local pret=false; local der,vues,bad,npr,bm,nb,ft,fc,first,arr,mx,txt=0,0,0,0,0,0,0,0,0,0,0,0; local sprmax,perdus=0,0; local cap=0; local gel,calme=0,0
for i=1,900 do if r(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if r(a+12)==3 then break end end; w(a+48,1)
local HI={}; for f=1,40000 do emu.frameadvance(); local n=r(a)
 if mainmemory.read_u8(P)==1 then local h={}; for p=0,1 do local b=mainmemory.read_u32_be(BT+4*p)%65536; h[p]=mainmemory.read_bytes_as_array(b,1536) end; table.insert(HI,h); if #HI>5 then table.remove(HI,1) end end   -- le tampon de la page affichee est deja repris pour une image a venir : garder les derniers
 if not pret and n>=20 then w(a+34,1234); w(a+36,777); w(a+38,L); w(a+32,N); pret=true; while r(a)>=20 do emu.frameadvance() end; n=r(a) end
 if pret and n~=der then der=n
  if gel==0 and (mainmemory.read_u8(e("GEL"))==1 or os.getenv("AVANT") and n>=DEB) then gel=n; local q=e("F1707"); mainmemory.write_u8(q,mainmemory.read_u8(q)%128) end   -- plus de drapeau demo : GAME OVER garde les boulettes en sprites
  local pr=mainmemory.read_u8(P); if mainmemory.read_u8(e("TEXTEN"))==0 then calme=calme+1 else calme=0; txt=txt+1 end
  if pr==1 and first==0 then first=n end
  if pr==1 and n>first+1 and n>DEB and r(a+0)==n and mainmemory.read_u8(e("TEXTEN"))==0 and calme>3 then vues=vues+1
   local pg,cn=r(EP),r(EN); local W={}; local bul=0
   for i=cn-1,0,-1 do local q=ET+(pg*MX+i)*4; local h,t=r(q),r(q+2); W[(h-0x4000)/2]=t; if t>=0x8000 then bul=bul+1 end end
   if cn>mx then mx=cn end; if bul>bm then bm=bul end; nb=nb+bul
   local CB=nil; local cv=r(e("CVU"))   -- corps du boss 3 : 16x12 cases de corps_t, a la place corps_place
   if cv~=0 then ncorps=(ncorps or 0)+1; CB={}; local t=mainmemory.read_u32_be(e("CT"))%65536; local p=r(e("CPL"))%0x4000; local cx=(p%64)/2; for j=0,11 do local rg=(math.floor(p/64)+j)%32; if rg<25 then for q=0,15 do if cx+q<28 then CB[rg*32+cx+q]=r(t+(j*16+q)*2) end end end end end
   local m=memory.read_bytes_as_array(0xC000,1600,"VRAM"); local k=0
   for y=0,24 do for x=0,27 do local c=y*32+x; local v=m[c*2+1]*256+m[c*2+2]; local z=W[c] or 0; if CB and CB[c] and z==0 then z=CB[c]; if v%0x2000~=z%0x2000 then k=k+1 end elseif v~=z then k=k+1 end end end
   if k>0 then bad=bad+1; if bad<=5 then log:write("image ",n," : ",k," cases fausses, page ",cn,"\n") end; if cap<1 then cap=1; client.screenshot(D.."bossf"..N..".png") end end
   local vc={}; local kc=0; for c,t in pairs(W) do local g=t%2048-TD-BN; if t>=0x8000 and g>=0 and g<48 then vc[g]=true; kc=kc+1 end end
   if kc>0 then ncomp=(ncomp or 0)+1; if g_max==nil or kc>g_max then g_max=kc end; local ok=false; local vr={}; for g in pairs(vc) do vr[g]=memory.read_bytes_as_array((TD+BN+g)*32,32,"VRAM") end; for _,h in ipairs(HI) do for p=0,1 do local z=true; for g,v in pairs(vr) do for i=1,32 do if v[i]~=h[p][g*32+i] then z=false; break end end; if not z then break end end; ok=ok or z end end; if not ok then fcomp=(fcomp or 0)+1 end end
   if vues%16==1 then local g=memory.read_bytes_as_array(TD*32,BN*32,"VRAM"); local z=0; for i=1,BN*32 do if g[i]~=string.byte(TU,i) then z=z+1 end end; if z>0 then ft=ft+1; if ft<4 then log:write("image ",n," : ",z," octets de tuiles faux\n") end end end
   if bul>30 and cap<4 and bul>=arr then arr=bul+8; cap=cap+1; client.screenshot(D.."boss"..N.."_"..cap..".png") end
  end
 end
 if pret and r(a+12)==1 then break end end
log:write("cases composees : ",ncomp or 0," images (max ",g_max or 0,"), contenu faux ",fcomp or 0,"\n"); log:write("corps au plan : ",ncorps or 0," images\n"); log:write("niveau ",N," : libre ",r(a+26)," ; carte gelee image ",gel,", boulettes pretes image ",first," ; ",vues," images, ",bad," fausses, tuiles fausses ",ft," fois ; cases de boulettes ",string.format("%.1f",nb/math.max(vues,1))," (max ",bm,"), page max ",mx,"\n"); log:close(); client.exit()
