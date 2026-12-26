-- passages.sh : toutes les images des changements d'ecran. CAS 1 partie, GAME OVER, BEST 10, titre, CONFIG, titre, partie ; 2 demo coupee, BEST 10, titre, SCORE MODE ; 3 PLAY INTRO, ouverture passee, titre ; 4 comme 1 avec saisie du nom, CONTINUE ? YES puis NO
local D=os.getenv("TESTDIR"); local Q=os.getenv("CAS"); local n=function(x) return tonumber(os.getenv(x)) end; local a,V=n("ETAT"),n("JOU"); local r=mainmemory.read_u16_be
client.speedmode(6400); client.unpause(); local log=io.open(D.."p"..Q..".txt","w"); local film=false; local m0=-1
local function av(k,b) for i=1,k do joypad.set(b or {},1); emu.frameadvance(); local m=r(a+12); if m~=m0 then log:write("trame ",emu.framecount()," mode ",m,"\n"); log:flush(); m0=m end; if film then client.screenshot(D..string.format("p%s_%05d.png",Q,emu.framecount())) end end end
local function tape(b) av(3,b); av(6) end
local function attend(m,k) for i=1,k do if r(a+12)==m then return true end; av(1,r(a+12)==7 and i%8<4 and {Start=true} or nil) end; log:write("PAS DE MODE ",m,"\n"); log:flush() end
local function meurt(points) for i=1,900 do mainmemory.write_u8(V+31,0); mainmemory.write_u8(V+30,0); if points then mainmemory.write_u32_be(V+8,points) end; if mainmemory.read_u8(V+32)==0 and i%60==1 then mainmemory.write_u8(V+32,20) end; av(1); if i>300 and r(a+12)==6 then break end; if i>620 then break end end end
attend(3,900); av(60)
if Q=="1" then tape({Start=true}); av(120); meurt(nil); film=true; tape({Down=true}); tape({A=true}); attend(5,900); av(60); film=false; attend(3,900); film=true; av(60)
 film=false; av(20); tape({Down=true}); tape({Down=true}); film=true; tape({A=true}); av(20); tape({Start=true}); av(60); film=false; tape({Up=true}); tape({Up=true}); film=true; tape({Start=true}); av(100)
elseif Q=="2" then attend(0,1200); av(200); film=true; tape({A=true}); attend(5,300); av(50); tape({A=true}); av(70); film=false; tape({Down=true}); film=true; tape({Start=true}); av(90)
elseif Q=="3" then for i=1,3 do tape({Down=true}) end; film=true; tape({A=true}); av(60); film=false; av(300); film=true; tape({Start=true}); av(90)
else tape({Start=true}); av(120); mainmemory.write_u32_be(V+8,60000); film=false; meurt(nil); film=true; av(30); tape({Left=true}); tape({Left=true}); tape({A=true}); av(40); tape({A=true}); av(60) end
log:close(); client.exit()
