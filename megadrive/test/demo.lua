-- demo.sh : la demo NUMERO (0 a 3 : niveaux 1, 2, 4, 7) jouee en entier jusqu'au classement ; noir avant celui-ci, sprites et captures aux images IMAGES
local e=function(x) return tonumber(os.getenv(x)) end; local D,N=os.getenv("TESTDIR"),e("NUMERO"); local a,dn=e("ETAT"),e("DEMON"); local r=mainmemory.read_u16_be; client.speedmode(6400); client.unpause()
local log=io.open(D..os.getenv("NOM")..".txt","w"); local C={}; for v in (os.getenv("IMAGES") or ""):gmatch("%d+") do C[#C+1]=tonumber(v) end; local ci=1
for i=1,900 do if r(a+12)==3 then break end; joypad.set(i%8<4 and {Start=true} or {},1); emu.frameadvance() end
mainmemory.write_u8(dn,N); local t0,fin,noir,der,pl,tot,tb,m=nil,nil,0,0,0,0,{},0
for i=1,24000 do emu.frameadvance(); local z=r(a+12); if not t0 and z==0 then t0=i end
 if t0 and z==5 then fin=i; break end
 if t0 then local n=r(a); if n~=der then der=n; local s=r(a+22); local b=math.floor(n/150)*150; tb[b]=tb[b] or {0,0,0}; tb[b][1]=tb[b][1]+1; tb[b][2]=tb[b][2]+s; if s>=80 then tb[b][3]=tb[b][3]+1 end end
  if ci<=#C and n>=C[ci] then client.screenshot(D..os.getenv("NOM").."_"..C[ci]..".png"); client.screenshot(D..os.getenv("NOM").."_"..C[ci]..".png"); ci=ci+1 end end end
log:write("demo ",N," : derniere image ",der,", trames ",(fin or 24000)-(t0 or 0)," classement ",tostring(fin~=nil),"\n"); local k={}; for b in pairs(tb) do k[#k+1]=b end; table.sort(k)
for _,b in ipairs(k) do if b>=(e("DEPUIS") or 0) then log:write(b," sprites ",string.format("%.0f",tb[b][2]/tb[b][1])," table pleine ",string.format("%.0f%%",100*tb[b][3]/tb[b][1]),"\n") end end
if fin then for i=1,150 do emu.frameadvance() end; client.screenshot(D..os.getenv("NOM").."_fin.png") end; log:close(); client.exit()
