-- test/corps_pause.sh : pause, puis perte du dernier vaisseau (CONTINUE ?, YES) pendant que le corps du boss 3 est au plan A
local e=function(n) return tonumber(os.getenv(n)) end; local a=e("ETAT"); local r=mainmemory.read_u16_be; local w=mainmemory.write_u16_be; client.unpause(); client.speedmode(6400)
local CV,CP,CT,Q,R=e("CVU"),e("CPL"),e("CT"),os.getenv("Q"),os.getenv("TESTDIR"); local h=io.open(R.."cpause"..Q..".txt","w"); local der={}
local function plan() local cv,cp=r(CV),r(CP); if cv==0 then local z=0; for k=2,24 do for i=0,27 do if memory.read_u16_be(0xC000+k*64+i*2,"VRAM")%0x800>0 then z=z+1 end end end; return "hors du plan, cases non vides "..z end
 local t=mainmemory.read_u32_be(CT)%65536; local pal=cv==2 and 0x2000 or 0; local p=cp%0x4000; local x=(p%64)/2; local bad=0; for k=0,11 do local rg=(math.floor(p/64)+k)%32; if rg<27 then for i=0,15 do if x+i<28 and memory.read_u16_be(0xC000+rg*64+(x+i)*2,"VRAM")%0x2000~=r(t+(k*16+i)*2)%0x2000 then bad=bad+1 end end end end; return "au plan, cases fausses "..bad end
local k=0; local function dit(t) h:write(t," : image ",r(a)," ; ",plan(),"\n"); h:flush(); client.screenshot(R.."cp"..Q..k..".png"); k=k+1 end
local function av(n,b) for i=1,n do joypad.set(b or {},1); emu.frameadvance() end end
for i=1,900 do if r(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if r(a+12)==3 then break end end; w(a+48,1); while r(a)<20 do emu.frameadvance() end
w(a+34,1234); w(a+36,777); w(a+38,30000); w(a+32,3); while r(a)>=20 do emu.frameadvance() end; while r(a)<8480 do emu.frameadvance() end
w(a+48,0); mainmemory.write_u8(e("DEMO"),0); mainmemory.write_u8(e("F1707"),1); av(20); dit("jeu"); av(4,{Start=true}); av(20); dit("pause"); av(4,{Start=true}); av(20); dit("reprise")
if Q=="1" then mainmemory.write_u32_be(e("SCO"),0) end
mainmemory.write_u8(e("F1708"),0); av(3); dit("perdu"); av(60); dit("question")
if Q=="2" then for i=1,40 do av(3,{A=true}); av(12) if i==4 then dit("saisie") end; if i==30 then dit("saisie finie") end end else av(4,{Up=true}); av(6); av(4,{A=true}); end
av(40); dit("apres"); av(200); dit("plus tard"); h:close(); client.exit()
