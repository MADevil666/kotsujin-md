-- sauve.sh : relit le classement au titre apres un demarrage
local a=tonumber(os.getenv("ETAT")); local S=tonumber(os.getenv("SCORES")); client.speedmode(6400); client.unpause()
for i=1,900 do if mainmemory.read_u16_be(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if mainmemory.read_u16_be(a+12)==3 then break end end
local L=io.open(os.getenv("SORTIE"),"w"); for m=0,1 do local t=""; for i=0,9 do local p=S+80*m+8*i; t=t..mainmemory.read_u32_be(p).." ["..string.char(mainmemory.read_u8(p+4),mainmemory.read_u8(p+5),mainmemory.read_u8(p+6)).."] "..mainmemory.read_u8(p+7).."  " end; L:write(t,"\n") end; L:close(); client.exit()
