#!/usr/bin/env python3
# Canli yayin donmasi: goruntu karesi ilerlemiyorsa 6 sn icinde otomatik yeniden baglan
import os, shutil, sys
L = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/emretv/lib')
p = os.path.join(L, 'player.dart')
s = open(p, encoding='utf-8').read()
ok = True
def rep(s, a, b, m):
    global ok
    if a not in s:
        ok = False; print('HATA:', m); return s
    return s.replace(a, b, 1)
shutil.copy(p, p + '.yedek_tv13')
s = rep(s, "    var still = 0;\n    _liveDog =", "    var still = 0;\n    var lastFrame = '';\n    _liveDog =", 'dog alan')
s = rep(s, """      if (st.position == lastPos) {
        still++;
      } else {
        still = 0;
        lastPos = st.position;
      }
      if (still >= 4) {""", """      var frame = '';
      try {
        frame =
            '${await (player.platform as dynamic).getProperty('estimated-frame-number')}';
      } catch (_) {}
      final stuck =
          st.position == lastPos || (frame.isNotEmpty && frame == lastFrame);
      lastFrame = frame;
      if (stuck) {
        still++;
      } else {
        still = 0;
        lastPos = st.position;
      }
      if (still >= 2) {""", 'dog mantik')
open(p, 'w', encoding='utf-8').write(s)
print('TAMAM' if ok else 'BAZI YAMALAR UYGULANAMADI')
