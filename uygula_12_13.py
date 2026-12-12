#!/usr/bin/env python3
# 12 + 13 tek dosyada: canli normal yol + donma izleyici
import sys
L = sys.argv[1] if len(sys.argv) > 1 else "~/emretv/lib"

print("--- yama 12 ---")
try:
    sys.argv = ["x", L]
    exec(compile('#!/usr/bin/env python3\n# "Dogrudan video cikisi" sadece film/dizide; canli yayin normal (renk dogru) yoldan oynar\nimport os, shutil, sys\nL = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else \'~/emretv/lib\')\np = os.path.join(L, \'player.dart\')\ns = open(p, encoding=\'utf-8\').read()\na = "  static bool get _emb =>\\n      UiX.tv && (Store.prefs.getBool(\'tv_embed\') ?? false);"\nif a not in s:\n    print(\'HATA: _emb tanimi bulunamadi (uygula4 uygulanmis olmali)\'); sys.exit(1)\nshutil.copy(p, p + \'.yedek_tv12\')\ns = s.replace(a, "  bool get _emb =>\\n      UiX.tv && !live && (Store.prefs.getBool(\'tv_embed\') ?? false);", 1)\nopen(p, \'w\', encoding=\'utf-8\').write(s)\nprint(\'TAMAM\')\n', "uygula12", "exec"), {"__name__": "__main__"})
except SystemExit as e:
    print("yama 12 durdu:", e.code)

print("--- yama 13 ---")
try:
    sys.argv = ["x", L]
    exec(compile('#!/usr/bin/env python3\n# Canli yayin donmasi: goruntu karesi ilerlemiyorsa 6 sn icinde otomatik yeniden baglan\nimport os, shutil, sys\nL = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else \'~/emretv/lib\')\np = os.path.join(L, \'player.dart\')\ns = open(p, encoding=\'utf-8\').read()\nok = True\ndef rep(s, a, b, m):\n    global ok\n    if a not in s:\n        ok = False; print(\'HATA:\', m); return s\n    return s.replace(a, b, 1)\nshutil.copy(p, p + \'.yedek_tv13\')\ns = rep(s, "    var still = 0;\\n    _liveDog =", "    var still = 0;\\n    var lastFrame = \'\';\\n    _liveDog =", \'dog alan\')\ns = rep(s, """      if (st.position == lastPos) {\n        still++;\n      } else {\n        still = 0;\n        lastPos = st.position;\n      }\n      if (still >= 4) {""", """      var frame = \'\';\n      try {\n        frame =\n            \'${await (player.platform as dynamic).getProperty(\'estimated-frame-number\')}\';\n      } catch (_) {}\n      final stuck =\n          st.position == lastPos || (frame.isNotEmpty && frame == lastFrame);\n      lastFrame = frame;\n      if (stuck) {\n        still++;\n      } else {\n        still = 0;\n        lastPos = st.position;\n      }\n      if (still >= 2) {""", \'dog mantik\')\nopen(p, \'w\', encoding=\'utf-8\').write(s)\nprint(\'TAMAM\' if ok else \'BAZI YAMALAR UYGULANAMADI\')\n', "uygula13", "exec"), {"__name__": "__main__"})
except SystemExit as e:
    print("yama 13 durdu:", e.code)
