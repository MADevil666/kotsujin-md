-- titre, reglages, partie, pause, mort, CONTINUE ? (oui puis non), GAME OVER, retour au titre, demo : captures et journal
local D=os.getenv("TESTDIR"); local a=tonumber(os.getenv("ETAT")); local V=tonumber(os.getenv("JOU")); local r=mainmemory.read_u16_be; client.speedmode(6400); client.unpause(); local log=io.open(D.."titre.txt","w"); local k=0
local function av(n,b) for i=1,n do joypad.set(b or {},1); emu.frameadvance() end end
local function vue(t) k=k+1; client.screenshot(D..string.format("t%02d.png",k)); log:write(k," ",t," trame ",emu.framecount()," mode ",r(a+12)," niveau ",r(a+40)," images ",r(a)," score ",r(a+4),"\n"); log:flush() end
local function tape(b) av(3,b); av(6) end
local function attend(m,n) for i=1,n do if r(a+12)==m then return true end; av(1,r(a+12)==7 and i%8<4 and {Start=true} or nil) end; log:write("PAS DE MODE ",m,"\n"); return false end
attend(3,900); av(12); vue("titre"); tape({Down=true}); av(4); vue("titre score"); tape({Down=true}); tape({A=true}); av(40); vue("reglages")
tape({Right=true}); tape({Left=true}); tape({Down=true}); tape({Right=true}); tape({Left=true}); for i=1,5 do tape({Down=true}) end; tape({Right=true}); tape({A=true}); av(20); vue("reglages son")
tape({Down=true}); tape({Down=true}); tape({A=true}); attend(3,300); av(10); tape({Start=true}); av(200); vue("partie"); local x=r(a); tape({Start=true}); av(20); local y=r(a); av(60); vue("pause "..(r(a)-y).." images pendant la pause"); tape({Start=true}); av(20)
mainmemory.write_u8(V+31,0); local i=0; while i<900 do i=i+1; mainmemory.write_u8(V+31,0); av(10); if bit.band(mainmemory.read_u8(tonumber(os.getenv("F1708"))),1)==0 then break end end
av(100); vue("continue ?"); av(200); vue("continue 4 s apres"); tape({A=true}); av(60); vue("reprise"); av(200); vue("reprise 200")
i=0; while i<6000 do i=i+1; mainmemory.write_u8(V+31,0); av(10); if bit.band(mainmemory.read_u8(tonumber(os.getenv("F1708"))),1)==0 then break end end
av(100); vue("continue ? bis"); tape({Down=true}); av(4); vue("non"); tape({A=true}); av(60); vue("game over"); attend(3,900); av(10); vue("retour au titre")
for i=1,1200 do if r(a+12)==0 then break end; av(1) end; av(400); vue("demo"); tape({A=true}); attend(3,900); vue("titre apres demo"); for i=1,1200 do if r(a+12)==0 then break end; av(1) end; av(300); vue("demo 2"); log:close(); client.exit()
