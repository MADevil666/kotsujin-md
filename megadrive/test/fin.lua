-- fin.sh : fin du jeu en NORMAL MODE (niveau 1 -> 5 -> 6 provoques), saisie du nom, BEST 10, titre. RG : rang ; FILM : "a-b,c-d" trames filmees image par image
local D=os.getenv("TESTDIR"); local Q=os.getenv("NOM"); local n=function(x) return tonumber(os.getenv(x)) end; local a,V,F7=n("ETAT"),n("JOU"),n("F1707"); local r=mainmemory.read_u16_be
client.speedmode(6400); client.unpause(); local log=io.open(D..Q..".txt","w"); local m0,n0=-1,-1; local W={}; for x,y in string.gmatch(os.getenv("FILM") or "","(%d+)-(%d+)") do W[#W+1]={tonumber(x),tonumber(y)} end
local function un() emu.frameadvance(); local f=emu.framecount(); local m,v=r(a+12),r(a+40); if m~=m0 or v~=n0 then log:write("trame ",f," mode ",m," niveau ",v," images ",r(a)," ",os.clock(),"\n"); log:flush(); m0=m; n0=v end
 for i=1,#W do if f>=W[i][1] and f<=W[i][2] then client.screenshot(D..string.format("%s_%05d.png",Q,f)) end end; if #W==0 and f%150==0 then client.screenshot(D..string.format("%s_%05d.png",Q,f)) end end
local function av(k) for i=1,k do un() end end
local function tape(b) for i=1,3 do joypad.set(b,1); un() end; av(6) end
local function attend(m,k) for i=1,k do if r(a+12)==m then return true end; if r(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end; un() end; log:write("PAS DE MODE ",m,"\n"); log:flush() end
attend(3,900); av(10); tape({Start=true}); av(100); mainmemory.write_u16_be(n("RANG"),n("RG")); mainmemory.write_u8(F7,bit.bor(mainmemory.read_u8(F7),1)); av(90)
mainmemory.write_u16_be(n("NIVEAU"),5); av(5); mainmemory.write_u32_be(V+8,120000); mainmemory.write_u16_be(a+44,1)
if attend(6,12000) then av(120); for _,b in ipairs({"Right","A","Right","A","Right","A"}) do tape({[b]=true}) end; attend(5,300); attend(3,900); av(60) end
log:write("mania ",mainmemory.read_u8(n("MANIA"))," fini trame ",emu.framecount()," ",os.clock(),"\n"); log:close(); client.exit()
