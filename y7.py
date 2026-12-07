m = open("lib/main_tv.dart").read()
m = m.replace("Color(0x55FFFFFF)", "Color(0x55E50914)")
old_w = "TvWideRow(\n              'İzleneye devam et',"
new_w = "FocusTraversalGroup(child: TvWideRow(\n              'İzleneye devam et',"
if old_w in m:
  m = m.replace(old_w, new_w, 1).replace("d.x),\n            if (top.isNotEmpty)", "d.x)),\n            if (top.isNotEmpty)", 1)
open("lib/main_tv.dart", "w").write(m)
p = open("lib/player.dart").read()
p = p.replace("Duration(seconds: 4)", "Duration(seconds: 8)")
p = p.replace("displaySeekBar: !live,", "displaySeekBar: true,")
open("lib/player.dart", "w").write(p)
print("Y7_OK")
