p = "lib/player.dart"
c = open(p).read()
c = c.replace("['profile', 'fast']", "['profile', 'gpu-hq']")
c = c.replace("['scale', 'bilinear']", "['scale', 'spline36']")
c = c.replace("['cscale', 'bilinear']", "['cscale', 'spline36']")
c = c.replace("['dscale', 'bilinear']", "['dscale', 'catmull_rom']")
c = c.replace("['deband', 'no']", "['deband', 'yes']")
c = c.replace("['framedrop', 'decoder+vo']", "['framedrop', 'vo']")
open(p, "w").write(c)

m = open("lib/main_tv.dart").read()
m = m.replace("Color(0x55FFFFFF)", "Color(0x55E50914)")
open("lib/main_tv.dart", "w").write(m)
print("Y10_TEK_KALEM_OK")
