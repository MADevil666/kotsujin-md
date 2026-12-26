-- classement et saisie : 1) demo interrompue -> BEST 10 ; 2) partie, dernier vaisseau perdu avec 60000 points -> saisie, CONTINUE ? non, GAME OVER, BEST 10 ; 3) fin du jeu (FIN=niveau 6 ou 7 provoque) -> saisie, BEST 10
local D=os.getenv("TESTDIR"); local Q=os.getenv("CAS"); local a=tonumber(os.getenv("ETAT")); local V=tonumber(os.getenv("JOU")); local F8=tonumber(os.getenv("F1708")); local F7=tonumber(os.getenv("F1707")); local S=tonumber(os.getenv("SCORES"))
local r=mainmemory.read_u16_be; client.speedmode(6400); client.unpause(); local log=io.open(D.."classe"..Q..".txt","w"); local k=0
local function av(n,b) for i=1,n do joypad.set(b or {},1); emu.frameadvance() end end
local function vue(t) k=k+1; client.screenshot(D..string.format("k%s%02d.png",Q,k)); log:write(k," ",t," trame ",emu.framecount()," mode ",r(a+12)," niveau ",r(a+40)," score ",r(a+4),"\n"); log:flush() end
local function tape(b) av(3,b); av(6) end
local function attend(m,n) for i=1,n do if r(a+12)==m then return true end; av(1,r(a+12)==7 and i%8<4 and {Start=true} or nil) end; log:write("PAS DE MODE ",m,"\n"); log:flush(); return false end
local function tables() for m=0,1 do local t=""; for i=0,9 do local p=S+80*m+8*i; t=t..mainmemory.read_u32_be(p).." ["..string.char(mainmemory.read_u8(p+4),mainmemory.read_u8(p+5),mainmemory.read_u8(p+6)).."] "..mainmemory.read_u8(p+7).."  " end; log:write(t,"\n") end end
local function nom() for _,b in ipairs({"Right","Right","A","Left","A","Left","Left","A"}) do tape({[b]=true}) end; av(4); vue("apres C B DEL"); for _,b in ipairs({"Right","A","Left","Left","Left","A"}) do tape({[b]=true}) end end
attend(3,900); av(10)
if Q=="1" then attend(0,1200); av(200); tape({A=true}); attend(5,200); av(15); vue("fondu"); av(100); vue("BEST 10"); attend(3,400); av(20); vue("titre")
elseif Q=="2" then tape({Start=true}); av(120); mainmemory.write_u32_be(V+8,60000)
 for i=1,900 do mainmemory.write_u8(V+31,0); mainmemory.write_u8(V+30,0); if mainmemory.read_u8(V+32)==0 and i%60==1 then mainmemory.write_u8(V+32,20) end; av(1); if r(a+12)==6 then break end end
 attend(6,10); av(20); vue("saisie"); tape({Left=true}); av(4); vue("DEL"); tape({Left=true}); av(4); vue("END"); tape({Right=true}); tape({Right=true}); nom(); av(60); vue("continue ?"); tape({Down=true}); tape({A=true}); av(60); vue("game over"); attend(5,900); for i=1,5 do av(23+i); vue("BEST 10 "..i) end; attend(3,900); av(20); tables(); vue("titre")
else local n=tonumber(os.getenv("FIN")); if n==7 then tape({Down=true}) end; tape({Start=true}); local f=0; local t0=0; local p=-1
 for i=1,20000 do av(1); f=f+1; mainmemory.write_u8(F7,bit.bor(mainmemory.read_u8(F7),1)); local v=r(a+40); if v~=p then p=v; if v==5 then t0=f-150 else t0=f end; log:write("niveau ",v," trame ",f,"\n"); log:flush() end; if v==1 and f-t0==195 then mainmemory.write_u16_be(tonumber(os.getenv('NIVEAU')),5) end; if (v==5 or v==7) and f-t0==200 then mainmemory.write_u32_be(V+8,120000); mainmemory.write_u16_be(a+44,1) end; if i%1000==0 then log:write('trame ',f,' etape ',r(a+42),' images ',r(a),' ',os.clock(),' s\n'); log:flush() end; if r(a+12)==6 then break end end
 attend(6,10); av(5); vue("saisie fondu"); av(90); vue("saisie"); av(120); vue("saisie +2 s"); nom(); attend(5,100); for i=1,3 do av(40+i); vue("BEST 10 "..i) end; attend(3,900); av(20); tables(); vue("titre") end
log:close(); client.exit()
