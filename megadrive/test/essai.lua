-- rejoue la demo du niveau 1 dans la ROM ; captures, etat final et releve des durees (releve.bin)
local D=os.getenv("TESTDIR"); client.speedmode(6400); client.unpause(); local log=io.open(D.."essai.txt","w"); local a=tonumber(os.getenv("ETAT"))
local vues={250,500,700,950,1200,1450,1700,1950}; local k=1; local der=0; local rel=io.open(D.."releve.txt","w"); local d=0
for i=1,900 do if mainmemory.read_u16_be(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if mainmemory.read_u16_be(a+12)==3 then break end end; mainmemory.write_u16_be(a+48,1)   -- titre, puis directement la demo 1
for f=1,9000 do emu.frameadvance(); local n=mainmemory.read_u16_be(a)
 if n==1 and d==0 then d=emu.framecount() end
 if n~=der then der=n; rel:write(n,' ',mainmemory.read_u16_be(a+18),' ',mainmemory.read_u16_be(a+20),' ',mainmemory.read_u16_be(a+22),' ',mainmemory.read_u16_be(a+24),' ',mainmemory.read_u16_be(a+28),' ',mainmemory.read_u16_be(a+30),'\n') end
 if k<=#vues and n>=vues[k] then client.screenshot(D.."e"..k..".png"); k=k+1 end
 if mainmemory.read_u16_be(a+12)==1 or (f==600 and n<20) then client.screenshot(D.."fin.png"); for i=1,8 do emu.frameadvance(); log:write(string.format("PC %x SP %x\n",emu.getregister("M68K PC"),emu.getregister("M68K SP") or emu.getregister("M68K A7"))) end break end end
log:write("images ",mainmemory.read_u16_be(a)," position ",mainmemory.read_u16_be(a+2)," score ",mainmemory.read_u16_be(a+4)," alea ",mainmemory.read_u32_be(a+6)," trames ",emu.framecount()-d," perdus ",mainmemory.read_u16_be(a+14)," reportes ",mainmemory.read_u16_be(a+16),"\n"); log:close()
rel:close(); client.exit()
