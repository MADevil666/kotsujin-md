-- START puis pilotage simple : verifie que le mode jouable tourne
local D=os.getenv("TESTDIR"); client.speedmode(6400); client.unpause(); local log=io.open(D.."joue.txt","w"); local a=tonumber(os.getenv("ETAT"))
for i=1,900 do if mainmemory.read_u16_be(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if mainmemory.read_u16_be(a+12)==3 then break end end; -- titre : START choisit NORMAL MODE
for f=1,2600 do local t={}
 if f>60 and f<70 then t.Start=true elseif f>=70 then t.A=true; if f%160<80 then t.Left=true else t.Right=true end; if f%900==0 then t.B=true end end
 joypad.set(t,1); emu.frameadvance()
 if f%650==0 then log:write("trame ",f," images ",mainmemory.read_u16_be(a)," position ",mainmemory.read_u16_be(a+2)," score ",mainmemory.read_u16_be(a+4)," mode ",mainmemory.read_u16_be(a+12),"\n"); client.screenshot(D.."j"..math.floor(f/650)..".png") end end
log:close(); client.exit()
