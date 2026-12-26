-- partie complete en accelere : START, puis la fin de chaque niveau est provoquee (etat.saut) ; captures du bilan et des niveaux
local D=os.getenv("TESTDIR"); local a=tonumber(os.getenv("ETAT")); client.speedmode(6400); client.unpause(); local r=mainmemory.read_u16_be; local w=mainmemory.write_u16_be
local log=io.open(D.."suite.txt","w"); local inv=tonumber(os.getenv("INV")); local vu,t0,k,mode=0,0,0,0; local prev=-1; local eb=-1
for i=1,900 do if mainmemory.read_u16_be(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end emu.frameadvance(); if mainmemory.read_u16_be(a+12)==3 then break end end; -- titre : START choisit NORMAL MODE
for f=1,26000 do local t={}; if f>60 and f<70 then t.Start=true end; if f>80 and r(a+12)==6 and f%30<3 then t.A=true end; joypad.set(t,1); emu.frameadvance()
 if f>80 then mainmemory.write_u8(inv,1) end
 local n,b,m,im=r(a+40),r(a+42),r(a+12),r(a)
 if n~=prev and f>80 then log:write("trame ",f," niveau ",n," images ",im," score ",r(a+4)," mode ",m,"\n"); prev=n; t0=f; k=0 end
 if f>80 and b~=eb then log:write("   trame ",f," etape ",b,"\n"); eb=b; if b>=1 and b<=6 then k=k+1; if b==2 or b==6 then client.screenshot(D.."s"..n.."_"..b..".png") end end end
 if f>80 and (f-t0==20 or f-t0==60 or f-t0==200) then client.screenshot(D.."s"..n.."_t"..(f-t0)..".png") end
 if f>80 and n<6 and f-t0==260 then w(a+44,1) end
 if n==6 and f-t0>60 and (f-t0)%400==0 then client.screenshot(D.."s6_f"..(f-t0)..".png") end
 if prev==1 and f>3000 and n==1 then log:write("retour a la demo, trame ",f,"\n"); break end
end; log:close(); client.exit()
