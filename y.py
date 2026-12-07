import re, sys
p = sys.argv[1] if len(sys.argv) > 1 else "."
for f, r in [("lib/main_tv.dart", [(r"Colors\.red\b", "const Color(0x55E50914)"), (r"milliseconds:\s*\d+", "milliseconds: 1400")]), ("lib/player.dart", [(r"seconds:\s*[12]", "seconds: 6")])]:
  s = open(f"{p}/{f}").read()
  for a, b in r: s = re.sub(a, b, s)
  open(f"{p}/{f}", "w").write(s)
print("OK")
