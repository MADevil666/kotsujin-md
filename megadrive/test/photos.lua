-- photos.sh : vraie partie (invincible), une capture toutes les PAS images ; NIV 1 a 5, ou 7 (SCORE MODE)
local e=function(n) return tonumber(os.getenv(n)) end; local D=os.getenv("TESTDIR"); local N,a,V,F7,G,PAS,TA,TS,FIN=e("NIV"),e("ETAT"),e("JOU"),e("F1707"),e("REG"),e("PAS"),e("TA"),e("TS"),e("FIN"); local r=mainmemory.read_u16_be
client.speedmode(6400); client.unpause()
local function av(n,b) for i=1,n do joypad.set(b or {},1); emu.frameadvance() end end
for i=1,900 do if r(a+12)==3 then break end; av(1,r(a+12)==7 and i%8<4 and {Start=true} or nil) end; av(12)
if N==7 then av(3,{Down=true}); av(6) else mainmemory.write_u8(G+1,N) end
av(3,{Start=true}); av(60); local d=-1;
for f=1,60000 do local n=r(a); local q=mainmemory.read_u8(F7); if q%2==0 then mainmemory.write_u8(F7,q+1) end; if n>200 then mainmemory.write_u8(V+26,6); mainmemory.write_u8(V+27,3); mainmemory.write_u8(V+28,TA); mainmemory.write_u8(V+29,TS) end
 local b={}; if n>150 then b.A=true end; local p=math.floor(n/70)%4; if p==0 then b.Left=true elseif p==2 then b.Right=true end; if n>150 and n<165 then b.Up=true end
 av(1,b); n=r(a); if n~=d and n%PAS==0 and n>=(e("DEB") or 301) then client.screenshot(D..string.format("p%d_%05d.png",N,n)) end; d=n; if n>=FIN then break end end
client.exit()
