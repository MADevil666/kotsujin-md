-- ouverture entiere, sans toucher a rien (Q=1), ou passee avec START a l'image 300 (Q=2) : journal des changements (mode, fondu par la couleur 1 de la palette 2, glissement) et captures
local D=os.getenv("TESTDIR"); local Q=os.getenv("CAS"); local a=tonumber(os.getenv("ETAT")); local r=mainmemory.read_u16_be; client.speedmode(6400); client.unpause()
local log=io.open(D.."ouv"..Q..".txt","w"); memory.usememorydomain("VRAM"); local p,deb="",0; local tr=0; local der=0
for f=1,2600 do if Q=="2" and r(a)>=300 and r(a+12)==7 then joypad.set({Start=true},1) end; emu.frameadvance()
 local m=r(a+12); if deb==0 and m==7 and r(a)>0 then deb=f end
 local c=memory.read_u16_be(2,"CRAM"); local n=memory.read_u16_be(0x42,"CRAM"); local g=memory.read_u16_be(0xE802,"VRAM"); local s=m.." "..g.." "..string.format("%03x",n)
 if s~=p then log:write(f-deb," images ",r(a)," mode ",m," dx ",g," noir ",string.format("%03x",n)," c1 ",string.format("%03x",c),"\n"); p=s end
 if m==7 and r(a)>der and r(a)>0 then der=r(a); tr=f; if r(a+22)>75 then log:write("sprites ",r(a+22),"\n") end; if r(a+16)>0 or r(a+14)>0 then log:write("image ",r(a)," perdus ",r(a+14)," manques ",r(a+16),"\n") end end
 if Q=="1" and deb>0 then local i=r(a); local t=f-deb; if m==7 and i>0 and i%50==25 and i~=lasti then lasti=i; client.screenshot(D..string.format("o%04d.png",i)) elseif i==0 and m==7 and t>1330 and (t%6==0 or t>1680) then client.screenshot(D..string.format("p%04d.png",t)) end end
 if m==3 then for i=1,40 do emu.frameadvance() end; client.screenshot(D.."ouvz"..Q..".png"); log:write("titre a ",f-deb,"\n"); break end
end; log:close(); client.exit()
