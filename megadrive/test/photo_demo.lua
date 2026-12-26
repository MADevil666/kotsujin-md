-- demo 1 : captures autour des images 700, 1100, 1500, a comparer a emulation/photo_demo.py
local D=os.getenv("TESTDIR"); local a=tonumber(os.getenv("ETAT")); local r=mainmemory.read_u16_be; client.speedmode(6400); client.unpause()
for i=1,900 do if r(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end; emu.frameadvance(); if r(a+12)==3 then break end end; mainmemory.write_u16_be(a+48,1)
local d=-1; for i=1,6000 do emu.frameadvance(); local n=r(a); if n~=d then d=n; for _,v in ipairs({700,1100,1500}) do if n>=v-24 and n<=v+4 then client.screenshot(D..string.format("d_%04d.png",n)) end end end; if n>1510 then break end end; client.exit()
