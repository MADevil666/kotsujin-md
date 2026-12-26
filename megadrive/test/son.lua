-- ecoute d'un morceau ou d'un bruitage (son_essai dans src/son.c)
local a=tonumber(os.getenv("ETAT")); client.unpause(); client.speedmode(6400)
for i=1,900 do if mainmemory.read_u16_be(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if mainmemory.read_u16_be(a+12)==3 then break end end; mainmemory.write_u16_be(a+48,1); for i=1,20 do emu.frameadvance() end; mainmemory.write_u16_be(a+46,tonumber(os.getenv("CODE"))); while true do emu.frameadvance() end
