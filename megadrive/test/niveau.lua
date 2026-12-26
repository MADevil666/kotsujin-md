-- joue un niveau entier (joueur invincible) et releve les durees : voir niveaux.sh
local D=os.getenv("TESTDIR"); local N=tonumber(os.getenv("NIV")); local G=tonumber(os.getenv("GRAINE")); local L=tonumber(os.getenv("LIMITE")); local a=tonumber(os.getenv("ETAT"))
client.speedmode(6400); client.unpause(); local r=mainmemory.read_u16_be; local rel=io.open(D.."niv"..N..".txt","w"); local der,pret=0,false
for i=1,900 do if mainmemory.read_u16_be(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if mainmemory.read_u16_be(a+12)==3 then break end end; mainmemory.write_u16_be(a+48,1)   -- titre, puis directement la demo 1
for f=1,40000 do emu.frameadvance(); local n=r(a)
 if not pret and n>=20 then mainmemory.write_u16_be(a+34,math.floor(G/65536)); mainmemory.write_u16_be(a+36,G%65536); mainmemory.write_u16_be(a+38,L); mainmemory.write_u16_be(a+32,N); pret=true; der=n; while r(a)>=20 do emu.frameadvance() end; der=0; n=r(a) end
 if pret and n~=der then der=n; rel:write(n,' ',r(a+18),' ',r(a+20),' ',r(a+22),' ',r(a+24),' ',r(a+2),' ',r(a+4),' ',r(a+6)*65536+r(a+8),' ',r(a+14),' ',r(a+16),' ',r(a+50),'\n'); if n%1000==500 then client.screenshot(D.."niv"..N.."_"..n..".png") end end
 if pret and r(a+12)==1 then break end end
rel:close(); client.exit()
