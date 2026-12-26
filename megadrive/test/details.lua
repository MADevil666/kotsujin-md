-- petits details de l'original. CAS : options (30 images, SIMPLE, CREDIT), fin4 / fin0 (messages de fin, rang 4 ou 0), exit
local e=function(n) return tonumber(os.getenv(n)) end; local D=os.getenv("TESTDIR"); local C=os.getenv("CAS"); local Q=C..(os.getenv("COTE") or ""); local a=e("ETAT"); local r=mainmemory.read_u16_be; local b=mainmemory.read_u8
client.speedmode(6400); client.unpause(); local log=io.open(D.."det_"..Q..".txt","w"); local k=0
local function L(...) log:write(table.concat({...}," "),"\n"); log:flush() end
local function av(n,t) for i=1,n do joypad.set(t or {},1); emu.frameadvance() end end
local function tape(t) av(3,t); av(6) end
local function vue(t) k=k+1; client.screenshot(D..string.format("d_%s_%02d.png",Q,k)); L(k,t,"trame",emu.framecount(),"mode",r(a+12),"niveau",r(a+40),"images",r(a)) end
local function attend(m,n) for i=1,n do if r(a+12)==m then return true end; av(1,r(a+12)==7 and i%8<4 and {Start=true} or nil) end; L("PAS DE MODE",m); return false end
attend(3,900); av(12)
if C=="options" then
 tape({Down=true}); tape({Down=true}); tape({A=true}); av(40); tape({Down=true}); tape({Down=true}); tape({Right=true}); tape({Down=true}); tape({Right=true}); local sd=tonumber(os.getenv('COTE') or '1'); tape({Down=true}); if sd==2 then tape({Right=true}) elseif sd==0 then tape({Left=true}) end; tape({Up=true}); for i=1,4 do tape({Down=true}) end; tape({Left=true}); av(10); vue("reglages")
 L("cad30",b(e("CAD30")),"simple",b(e("SIMPLE"))); tape({Start=true}); attend(3,300); av(10); vue("titre habille"); tape({Start=true}); for i=1,30 do av(1) end; mainmemory.write_u8(e('INV'),1); av(150)
 local n0,s0=r(a),emu.framecount(); av(600); mainmemory.write_u8(e("INV"),1); L("images de logique",r(a)-n0,"en",emu.framecount()-s0,"trames"); vue("partie 30")
 local z,al,et=-1,0,0; for i=1,256 do av(1); if b(e("CLIGN"))~=0 then et=et+1 else al=al+1 end; if b(e("CLIGN"))~=z then z=b(e("CLIGN")); av(2); if k<6 then vue("CREDIT etat "..z) end end end; L("CREDIT allume",al,"eteint",et)
elseif C=="exit" then
 for i=1,3 do tape({Down=true}) end; av(4); vue("EXIT au menu"); mainmemory.write_u8(e("SIMPLE"),1); tape({A=true}); for i=1,5 do av(90); vue("apres EXIT") end; L("simple garde",b(e("SIMPLE"))); L("titre",tostring(attend(3,6000))); av(10); vue("retour au titre"); tape({Start=true}); av(400); vue("partie")
else
 tape({Start=true}); local t0,p,vu,fin=0,-1,0,0
 for f=1,16000 do local n=r(a+40); if f>80 then mainmemory.write_u8(e("INV"),1) end; av(1,(r(a+12)==6 and f%30<3) and {A=true} or nil)
  if n~=p then p=n; t0=f; L("niveau",n,"trame",f) end; if f>80 and n<6 and f-t0==200 then mainmemory.write_u16_be(a+44,1) end
  if C=="fin0" and n==6 then local im=r(a); if im==imv then fige=(fige or 0)+1; if fige%40==20 and k<14 then vue("fige "..fige.." mode "..r(a+12)) end else fige=0; imv=im end end
  if n==6 then if C=="fin0" then mainmemory.write_u16_be(e("RANG"),0) end
   if b(e("MESSAGE"))~=0 then vu=vu+1; if vu==1 or vu==20 or vu==40 or vu==56 or vu==90 or vu==130 or vu==170 then vue("message "..vu) end elseif vu>0 then fin=fin+1; if fin%60==1 and fin<520 then vue("ensuite "..fin.." mania "..b(e("MANIA"))) end; if fin>560 then break end end end
 end; L("images du message",vu,"mania",b(e("MANIA")))
end; log:close(); client.exit()
