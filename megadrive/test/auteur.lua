-- auteur.sh : captures de l'ouverture aux images IMAGES ; PASSE=n : START a l'image n, puis capture du titre
local D,Q=os.getenv("TESTDIR"),os.getenv("CAS"); local a=tonumber(os.getenv("ETAT")); local r=mainmemory.read_u16_be; client.speedmode(6400); client.unpause()
local P=tonumber(os.getenv("PASSE") or "0"); local C={}; for v in (os.getenv("IMAGES") or ""):gmatch("%d+") do C[tonumber(v)]=true end; local der=0; local fin=0
for f=1,2600 do local n,m=r(a),r(a+12); if P>0 and m==7 and n>=P then joypad.set({Start=true},1) end; emu.frameadvance(); n,m=r(a),r(a+12)
 if m==7 and n~=der then der=n; if C[n] then client.screenshot(D..string.format("a%s_%04d.png",Q,n)) end end
 if m==3 then fin=fin+1; if fin==6 or fin==60 then client.screenshot(D..string.format("a%s_9%03d.png",Q,fin)) end; if fin>60 then break end end
 if P==0 and n>520 then break end end; client.exit()
