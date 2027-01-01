-- manette_mame.lua (lance par test/manette.sh) : port 1 muet ou a 0 pendant 600 images, puis START ; T_MODE = pad, rien ou bas
local mode=os.getenv("T_MODE"); local n=0
local mem=manager.machine.devices[":maincpu"].spaces["program"]
local th=0x40
if mode~="pad" then
 TW=mem:install_write_tap(0xa10002,0xa10003,"w",function(o,d,m) if m&0xff~=0 then th=d&0x40 end end)
 TR=mem:install_read_tap(0xa10002,0xa10003,"r",function(o,d,m)
  if n<600 then local v=(mode=="rien") and (0x3f|th) or th; return v|(v<<8) end end)
end
local port=manager.machine.ioport.ports[":ctrl1:mdpad:PAD"]
T=emu.add_machine_frame_notifier(function() n=n+1
 if n==700 or n==1000 then port.fields["P1 Start"]:set_value(1) elseif n==706 or n==1006 then port.fields["P1 Start"]:set_value(0) end
 if n==590 or n==695 or n==960 or n==1300 then manager.machine.video:snapshot() end
 if n==1310 then manager.machine:exit() end end)
