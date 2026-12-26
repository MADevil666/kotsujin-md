-- depart : apres une ouverture regardee en entier (n) ou passee (p), demo / code / partie ; ecran, memoire video et memoire vive a trois moments
-- CAS : passe (START pendant l'ouverture) ou non ; code / demo / partie
local D=os.getenv("TESTDIR"); local C=os.getenv("CAS"); local a=tonumber(os.getenv("ETAT")); local r=mainmemory.read_u16_be
client.speedmode(6400); client.unpause()
local passe=C:sub(1,1)=="p"; local quoi=C:sub(2); local log=io.open(D..C..".txt","w")
local function av(n,b) for i=1,n do joypad.set(b or {},1); emu.frameadvance() end end
local function tape(k) av(3,{[k]=true}); av(5) end
local function dump(n) client.screenshot(D..C..n..".png"); local f=io.open(D..C..n..".vram","wb"); local t=memory.read_bytes_as_array(0,65536,"VRAM"); local s={}; for i=1,#t do s[#s+1]=string.char(t[i]) end; f:write(table.concat(s)); f:close()
 f=io.open(D..C..n..".ram","wb"); t=memory.read_bytes_as_array(0,65536,"68K RAM"); s={}; for i=1,#t do s[#s+1]=string.char(t[i]) end; f:write(table.concat(s)); f:close() end
if C=="pdemo" then for i=1,60 do av(1); client.screenshot(D.."boot"..i..".png") end end
for i=1,6000 do local m=r(a+12); if m==3 then break end; av(1,passe and m==7 and i%8<4 and {Start=true} or nil) end
log:write("mode ",r(a+12)," trame ",emu.framecount(),"\n"); log:flush(); av(10)
if quoi=="code" then for _,k in ipairs{"Up","Up","Down","Down","Left","Right","Left","Right"} do tape(k) end end
if quoi=="demo" then for i=1,1500 do if r(a+12)==0 then break end; av(1) end else tape("Start") end
av(150+tonumber(os.getenv("PLUS") or "0")); dump(0); av(250); dump(1); av(400); dump(2); log:write("fin mode ",r(a+12)," images ",r(a),"\n"); log:close(); client.exit()
