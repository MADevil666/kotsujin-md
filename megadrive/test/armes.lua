-- arme a pleine puissance (TA, TS), niveau N, invincible : 4 captures a la suite, a deux moments
local D=os.getenv("TESTDIR"); local e=function(n) return tonumber(os.getenv(n)) end; local a,V,q=e("ETAT"),e("JOU"),os.getenv("Q"); local r=mainmemory.read_u16_be; local w=mainmemory.write_u16_be; client.speedmode(6400); client.unpause()
for i=1,900 do if r(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if r(a+12)==3 then break end end; w(a+48,1); for i=1,400 do emu.frameadvance(); if r(a)>=20 then break end end
w(a+34,1234); w(a+36,777); w(a+38,3500); w(a+32,e("N")); while r(a)>=20 do emu.frameadvance() end
local k=0; for f=1,900 do mainmemory.write_u8(V+26,6); mainmemory.write_u8(V+27,3); mainmemory.write_u8(V+28,e("TA")); mainmemory.write_u8(V+29,e("TS")); emu.frameadvance(); if (f>=500 and f<503) or (f>=800 and f<803) then k=k+1; client.screenshot(D.."a"..q..k..".png") end end; client.exit()
