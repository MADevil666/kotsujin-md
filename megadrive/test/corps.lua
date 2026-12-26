-- test/corps.sh : corps du boss 3 au plan A dans la ROM : chaque image, le rectangle du plan A dans la memoire video = la carte corps_t (ou rien quand il n'y est pas) ; captures
local e=function(n) return tonumber(os.getenv(n)) end; local a=e("ETAT"); local r=mainmemory.read_u16_be; local w=mainmemory.write_u16_be; client.unpause(); client.speedmode(6400)
local CV,CP,CT,deb,fin,R=e("CVU"),e("CPL"),e("CT"),e("DEBUT"),e("LIMITE"),os.getenv("TESTDIR")
for i=1,900 do if r(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if r(a+12)==3 then break end end; w(a+48,1); while r(a)<20 do emu.frameadvance() end
w(a+34,1234); w(a+36,777); w(a+38,30000); w(a+32,3); while r(a)>=20 do emu.frameadvance() end
while r(a)<deb do emu.frameadvance() end
local n,on,f,chg,av,cap,der=0,0,0,0,-1,0,""
local function v(ad) return memory.read_u16_be(ad,"VRAM") end
while r(a)<fin do emu.frameadvance(); local cv,cp=r(CV),r(CP); local t=mainmemory.read_u32_be(CT)%65536; n=n+1
 if cv~=av then chg=chg+1; if cap<24 then client.screenshot(R.."corps_"..deb.."_"..cap..".png"); cap=cap+1 end av=cv end
 if cv~=0 then on=on+1; local pal=cv==2 and 0x2000 or 0; local p=cp%0x4000; local x=(p%64)/2; local bad=0
  for k=0,11 do local rg=(math.floor(p/64)+k)%32; if rg<27 then for i=0,15 do if x+i<28 then if v(0xC000+rg*64+(x+i)*2)~=r(t+(k*16+i)*2)+pal then bad=bad+1 end end end end end
  if bad>0 then f=f+1; der=der.." "..r(a)..":"..bad end end end
local h=io.open(R.."corps"..deb..".txt","w"); h:write("libre ",r(a+26)," carte ",string.format("%06x",mainmemory.read_u32_be(CT)%0x1000000)," "); h:write(string.format("images %d a %d : %d trames, corps au plan %d, changements %d, trames fausses %d %s\n",deb,fin,n,on,chg,f,der:sub(1,200))); h:close(); client.exit()
