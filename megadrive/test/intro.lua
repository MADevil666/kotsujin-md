-- intro.sh : sprites de l'ouverture tels que la puce les montre (table en memoire video) : au-dela de 80, de 20 ou de 320 points par ligne, ce qui est perdu
local e=function(x) return tonumber(os.getenv(x)) end; local D,Q=os.getenv("TESTDIR"),os.getenv("NOM"); local a=e("ETAT"); local r=mainmemory.read_u16_be; client.speedmode(6400); client.unpause()
local f=io.open(D.."intro_"..Q..".txt","w"); local C={}; for v in (os.getenv("IMAGES") or ""):gmatch("%d+") do C[tonumber(v)]=true end; local der=-1
for i=1,5000 do emu.frameadvance(); local n,m=r(a),r(a+12); if m==3 then break end
 if n~=der then der=n; local t=memory.read_bytes_as_array(0xEC00,640,"VRAM"); local k,c,px,nb,perdu,tot={},0,{},{},0,0; local s={}
  for j=1,80 do local b=c*8; local y,tl,x=t[b+1]%4*256+t[b+2]-140,t[b+3],t[b+7]%2*256+t[b+8]-128; local w,h=(math.floor(tl/4)%4+1)*8,(tl%4+1)*8; tot=tot+1
   for l=math.max(0,y),math.min(199,y+h-1) do if (nb[l] or 0)>=20 or (px[l] or 0)>=320 then perdu=perdu+w else perdu=perdu+math.max(0,(px[l] or 0)+w-320) end; nb[l]=(nb[l] or 0)+1; px[l]=(px[l] or 0)+w end
   c=t[b+4]%128; if c==0 then break end end
  f:write(n," ",m," ",tot," ",perdu," ",r(a+14)," ",r(a+16)," ",r(a+24)," ",r(e("FF")),"\n"); if C[n] then client.screenshot(D.."intro_"..Q.."_"..n..".png") end end end
f:close(); client.exit()
