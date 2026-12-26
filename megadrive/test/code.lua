-- code d'invincibilite : mauvais code, bon code (avec un haut de trop), partie immobile, demo ensuite, puis code refait
local D=os.getenv("TESTDIR"); local a=tonumber(os.getenv("ETAT")); local V=tonumber(os.getenv("JOU")); local F=tonumber(os.getenv("F1707")); local r=mainmemory.read_u16_be; client.speedmode(6400); client.unpause(); local log=io.open(D.."code.txt","w")
local function av(n,b) for i=1,n do joypad.set(b or {},1); emu.frameadvance() end end
local function tape(k) av(3,{[k]=true}); av(5) end
local function code(s) for k in s:gmatch("%a+") do tape(k) end end
local function dit(t) log:write(t," : 1707=",mainmemory.read_u8(F)," vies ",mainmemory.read_u8(V+31)," mort ",mainmemory.read_u8(V+32)," mode ",r(a+12)," images ",r(a)," score ",r(a+4),"\n"); log:flush() end
local function attend(m,n) for i=1,n do if r(a+12)==m then return end; av(1,r(a+12)==7 and i%8<4 and {Start=true} or nil) end; log:write("PAS DE MODE ",m,"\n") end
attend(3,900); av(10); code("Up Up Down Down Left Right Right Left"); av(5); client.screenshot(D.."code0.png")
code("Up Up Up Down Down Left Right Left Right"); av(5); client.screenshot(D.."code1.png"); tape("Start"); av(300); dit("partie"); local m=0
for i=1,2500 do av(1); if mainmemory.read_u8(V+32)~=0 then m=m+1 end end; dit("2500 trames sans bouger, trames mort "..m); client.screenshot(D.."code2.png"); log:close(); client.exit()
