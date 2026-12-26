-- regles.sh : reglages relus au titre apres un demarrage
local a=tonumber(os.getenv("ETAT")); client.speedmode(6400); client.unpause()
for i=1,900 do if mainmemory.read_u16_be(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if mainmemory.read_u16_be(a+12)==3 then break end end; for i=1,20 do emu.frameadvance() end
local L=io.open(os.getenv("SORTIE"),"w"); local R=tonumber(os.getenv("REG")); local t="reg"; for i=0,6 do t=t.." "..mainmemory.read_u8(R+i) end; for _,n in ipairs({"CAD30","SIMPLE","SIDE","MANIA"}) do t=t.." "..n.." "..mainmemory.read_u8(tonumber(os.getenv(n))) end; L:write(t,"\n"); L:close(); client.screenshot(os.getenv("SORTIE")..".png"); client.exit()
