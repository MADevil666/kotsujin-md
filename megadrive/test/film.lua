-- film.sh : captures toutes les 6 trames autour de la transition vers le niveau APRES (fin provoquee des niveaux precedents)
local D=os.getenv("TESTDIR"); local a=tonumber(os.getenv("ETAT")); local inv=tonumber(os.getenv("INV")); local A=tonumber(os.getenv("APRES")); client.speedmode(6400); client.unpause(); local r=mainmemory.read_u16_be
local prev,t0,k,film,der=0,0,0,false,0
for i=1,900 do if mainmemory.read_u16_be(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if mainmemory.read_u16_be(a+12)==3 then break end end; -- titre : START choisit NORMAL MODE
for f=1,9000 do local t={}; if f>60 and f<70 then t.Start=true end; joypad.set(t,1); emu.frameadvance()
 if f>80 then mainmemory.write_u8(inv,1); local n,b=r(a+40),r(a+42); if n~=prev then prev=n; t0=f end
  if n<6 and f-t0==260 then mainmemory.write_u16_be(a+44,1) end
  if n==A-1 and (b==7 or b>=0xFE) and f-t0>300 and not film then film=true; der=f end
  if film and (f-der)%6==0 and k<48 then client.screenshot(D.."film"..A.."_"..string.format("%02d",k)..".png"); k=k+1 end; if k==48 then break end end
end; client.exit()
