-- memoire.sh : adresses reservees au demarrage (aucune ne doit etre nulle) et place restante
local D=os.getenv("TESTDIR"); local e=function(x) return tonumber(os.getenv(x)) end; client.speedmode(6400); client.unpause(); for i=1,400 do emu.frameadvance() end
local f=io.open(D.."memoire.txt","w"); local ko=false; for _,n in ipairs({"IM","CASES","TEXTE","BALT0","BALT1","CORPST"}) do local v=mainmemory.read_u32_be(e(n)); f:write(n,string.format(" %08x ",v)); if v==0 then ko=true end end
f:write(" libre ",mainmemory.read_u16_be(e("ETAT")+26),ko and " : RESERVATION MANQUANTE\n" or " : bon\n"); f:close(); client.exit()
