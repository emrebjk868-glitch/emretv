#!/usr/bin/env python3
# TV arayuz akiciligi: agir efektleri (blur, cift ShaderMask, sayfa fade) hafiflet
import os, re, shutil, sys
L = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/emretv/lib')
ok = True
def rd(n): return open(os.path.join(L, n), encoding='utf-8').read()
def wr(n, s):
    p = os.path.join(L, n); shutil.copy(p, p + '.yedek_tv5')
    open(p, 'w', encoding='utf-8').write(s)
def need(c, m):
    global ok
    if not c:
        ok = False; print('HATA:', m)
    return c

s = rd('main_tv.dart')
# 1) hero: ic ShaderMask'i kaldir
s, n = re.subn(r"child: ShaderMask\(\s*blendMode: BlendMode\.dstIn,\s*shaderCallback: \(r\) => const LinearGradient\(\s*begin: Alignment\.topCenter,\s*end: Alignment\.bottomCenter,\s*colors: \[\s*Color\(0xFF000000\),.*?\.createShader\(r\),\s*child: _background\(item, h\)\)\)\),",
               "child: _background(item, h))),", s, count=1, flags=re.S)
need(n == 1, 'hero ic ShaderMask')
# 2) hero: dis ShaderMask yerine alt gradyan kaplamasi
a = re.compile(r"ShaderMask\(\s*blendMode: BlendMode\.dstIn,\s*shaderCallback: \(r\) => const LinearGradient\(\s*begin: Alignment\.topCenter,\s*end: Alignment\.bottomCenter,\s*colors: \[Colors\.white, Colors\.white, Color\(0x00FFFFFF\)\],\s*stops: \[0\.0, 0\.55, 1\.0\]\)\.createShader\(r\),\s*child: Stack\(fit: StackFit\.expand, children: \[", re.S)
s, n = a.subn("Stack(fit: StackFit.expand, children: [", s, count=1)
need(n == 1, 'hero dis ShaderMask')
b = "                  ])),\n              Positioned(\n                  left: _s(context, 40),\n                  top: _s(context, 56),"
need(s.count(b) == 1, 'hero kapanis')
s = s.replace(b, "                    DecoratedBox(\n                        decoration: BoxDecoration(\n                            gradient: LinearGradient(\n                                begin: Alignment.topCenter,\n                                end: Alignment.bottomCenter,\n                                colors: [const Color(0x00000000), _bg],\n                                stops: const [0.55, 1.0]))),\n                  ]),\n              Positioned(\n                  left: _s(context, 40),\n                  top: _s(context, 56),", 1)
# 3) sayfa gecisi: tam sayfa fade yerine aninda
a = "FadeTransition(opacity: CurvedAnimation(parent: animation, curve: Curves.easeOut), child: child);"
need(a in s, 'TvFade')
s = s.replace(a, "child;", 1)
# 4) odak golgesi hafif
s = s.replace("blurRadius: f ? 28 : 14", "blurRadius: f ? 16 : 8")
wr('main_tv.dart', s)

t = rd('tv_fancy.dart')
a = """                child: ImageFiltered(
                    imageFilter: ImageFilter.blur(sigmaX: 28, sigmaY: 28),
                    child: Image.network(i.icon,
                        fit: BoxFit.cover,
                        cacheWidth: 320,
                        errorBuilder: (_, __, ___) => const SizedBox()))),"""
need(a in t, 'detay blur')
t = t.replace(a, """                child: Image.network(i.icon,
                    fit: BoxFit.cover,
                    cacheWidth: 320,
                    filterQuality: FilterQuality.low,
                    errorBuilder: (_, __, ___) => const SizedBox())),""", 1)
wr('tv_fancy.dart', t)

w = os.path.join(L, 'tv_welcome.dart')
if os.path.exists(w):
    x = open(w, encoding='utf-8').read().replace("blurRadius: f ? 28 : 14", "blurRadius: f ? 16 : 8")
    shutil.copy(w, w + '.yedek_tv5'); open(w, 'w', encoding='utf-8').write(x)
print('TAMAM' if ok else 'BAZI YAMALAR UYGULANAMADI')
