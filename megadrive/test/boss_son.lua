-- vraie mort du boss : niveau N joue par les touches de reference ; a l'image SAUT, tout ennemi porteur du drapeau 0800 (boss) n'a plus qu'un point de vie
local e=function(n) return tonumber(os.getenv(n)) end; local a=e("ETAT"); local r=mainmemory.read_u16_be; local w=mainmemory.write_u16_be; local N,S=e("NIV"),e("SAUT"); local EN,OC,BI,F7=e("ENN"),e("OCC"),e("BILAN"),e("F1707")
client.unpause(); client.speedmode(6400); local log=io.open(os.getenv("BD").."bs"..N..".txt","w"); local f=0; local function adv() emu.frameadvance(); f=f+1 end
for i=1,900 do if r(a+12)==7 and i%8<4 then joypad.set({Start=true},1) end adv(); if r(a+12)==3 then break end end; w(a+48,1); while r(a)<20 do adv() end
w(a+34,1234); w(a+36,777); w(a+38,30000); w(a+32,N); while r(a)>=20 do adv() end
local pb=255; local vus={}
while true do adv(); local n=r(a); local b=mainmemory.read_u8(BI); if b~=pb then log:write("trame ",f," image ",n," bilan ",b,"\n"); log:flush(); pb=b end
 if n>=S and b==255 and f%4==0 then for i=0,127 do if mainmemory.read_u8(OC+i)~=255 then local p=EN+56*i; if math.floor(r(p+34)/2048)%2==1 then if not vus[i] then vus[i]=1; log:write("trame ",f," image ",n," boss place ",i," vie ",r(p+22)," op ",mainmemory.read_u8(p+27),"\n"); log:flush() end; if r(p+22)>1 and r(p+22)<0x8000 then w(p+22,1) end end end end end
end
