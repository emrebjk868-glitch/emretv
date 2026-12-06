import re, shutil, time, sys
f = 'lib/main_tv.dart'
s = open(f, encoding='utf-8').read()
if "part 'tv_live.dart';" in s:
    sys.exit('Yama zaten uygulanmis')
shutil.copy(f, f + '.yedek_tv2')

def rep(a, b):
    global s
    assert s.count(a) == 1, 'bulunamadi: ' + a[:50]
    s = s.replace(a, b)

# 1) video paketi + part dosyalari
rep("import 'package:media_kit/media_kit.dart';\n",
    "import 'package:media_kit/media_kit.dart';\n"
    "import 'package:media_kit_video/media_kit_video.dart';\n")
rep("import 'store.dart';\n",
    "import 'store.dart';\n\npart 'tv_live.dart';\npart 'tv_login.dart';\n")

# 2) eski TvLive sinifini sil (yenisi tv_live.dart icinde)
a = s.index('class TvLive extends StatefulWidget {')
m = re.search(r'^// -+ film / dizi', s[a:], re.M)
assert m, 'film/dizi isareti yok'
s = s[:a] + s[a + m.start():]

# 3) TV giris ekrani + eski 2 sn'lik bekleme zamanlayicisini kapat
rep('const LoginScreen()', 'const TvLogin()')
rep("    if (widget.x == null) {\n      // Giris yapilinca",
    "    if (false) {\n      // Giris yapilinca")

open(f, 'w', encoding='utf-8').write(s)
print('tamam')
