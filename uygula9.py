#!/usr/bin/env python3
# TV: tek cerceve + sadece odaktaki kirmizi yansin, mobil tarzi giris ekrani,
# detay/sezon/bolum butonlari, buyuk launcher banner'i
import os, re, shutil, sys
R = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != 'banner' else '~/emretv')
ONLY_BANNER = 'banner' in sys.argv[1:]
L = os.path.join(R, 'lib')
ok = True
def rd(n): return open(os.path.join(L, n), encoding='utf-8').read()
def wr(n, s):
    p = os.path.join(L, n); shutil.copy(p, p + '.yedek_tv9')
    open(p, 'w', encoding='utf-8').write(s)
def rep(s, a, b, m):
    global ok
    if a not in s:
        ok = False; print('HATA:', m); return s
    return s.replace(a, b, 1)

NEUTRAL = "const [Color(0xCC0B0B0E), Color(0xCC14141A)]"

if not ONLY_BANNER:
    # 1) TvTile: kendi dis cercevesini kapatma secenegi (cift cerceve sebebi)
    s = rd('main_tv.dart')
    s = rep(s, "  final bool autofocus;\n  final double scale;\n  final FocusNode? focusNode;\n  const TvTile(\n      {super.key,",
               "  final bool autofocus;\n  final bool bare;\n  final double scale;\n  final FocusNode? focusNode;\n  const TvTile(\n      {super.key,\n      this.bare = false,", 'TvTile alanlari')
    s = rep(s, "child: Container(decoration: BoxDecoration(borderRadius: BorderRadius.circular(14), border: Border.all(color: f ? _glow",
               "child: Container(decoration: widget.bare ? null : BoxDecoration(borderRadius: BorderRadius.circular(14), border: Border.all(color: f ? _glow", 'TvTile dekor')
    # hero butonlari: tek cerceve, sadece odaktaki kirmizi
    s = rep(s, "      TvTile(\n          scale: 1.06,\n          onTap: onTap,\n          onFocus: _showTop,",
               "      TvTile(\n          bare: true,\n          scale: 1.06,\n          onTap: onTap,\n          onFocus: _showTop,", 'hero TvTile')
    s = rep(s, ": const [Color(0xE02A0508), Color(0xE06A0912)]),", ": " + NEUTRAL + "),", 'hero gradyan')
    s = rep(s, ": primary\n                              ? const Color(0xAAFF3B30)\n                              : Colors.white24,", ": Colors.white24,", 'hero kenar')
    s = rep(s, "Color(f ? 0xCCE50914 : 0x55E50914)", "Color(f ? 0xCCE50914 : 0x00000000)", 'hero golge')
    wr('main_tv.dart', s)

    # 2) karsilama ekrani + hesap penceresi
    w = rd('tv_welcome.dart')
    w = w.replace("TvTile(", "TvTile(bare: true, ")
    w = rep(w, ": main\n                              ? const [Color(0xE02A0508), Color(0xE06A0912)]\n                              : const [Color(0xCC0B0B0E), Color(0xCC14141A)]),",
               ": " + NEUTRAL + "),", 'welcome gradyan')
    w = rep(w, ": main\n                              ? const Color(0xAAFF3B30)\n                              : Colors.white24,", ": Colors.white24,", 'welcome kenar')
    w = rep(w, "Color(f ? 0xCCE50914 : main ? 0x55E50914 : 0x00000000)", "Color(f ? 0xCCE50914 : 0x00000000)", 'welcome golge')
    w = rep(w, "                      : const [Color(0xE02A0508), Color(0xE06A0912)]),", "                      : " + NEUTRAL + "),", 'dialog gradyan')
    w = rep(w, "                  color: f\n                      ? const Color(0xFFFF5A4D)\n                      : danger\n                          ? const Color(0x66FF3B30)\n                          : Colors.white24,",
               "                  color: f ? const Color(0xFFFF5A4D) : Colors.white24,", 'dialog kenar')
    wr('tv_welcome.dart', w)

    # 3) TV giris ekrani: mobildeki gibi
    t = rd('tv_login.dart')
    t = rep(t, "              decoration: InputDecoration(\n                  labelText: label, border: const OutlineInputBorder())));",
"""              decoration: InputDecoration(
                  labelText: label,
                  filled: true,
                  fillColor: const Color(0x14FFFFFF),
                  contentPadding: EdgeInsets.symmetric(
                      horizontal: _s(context, 20), vertical: _s(context, 18)),
                  border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(18),
                      borderSide: const BorderSide(color: Color(0x26FFFFFF))),
                  enabledBorder: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(18),
                      borderSide: const BorderSide(color: Color(0x26FFFFFF))),
                  focusedBorder: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(18),
                      borderSide: const BorderSide(
                          color: Color(0xFFE53935), width: 2)))));""", 'login alan')
    i = t.find("                TvTile(\n                    onTap: submit,")
    e = "fontWeight: FontWeight.w700)))),\n"
    j = t.find(e, i)
    if i < 0 or j < 0:
        ok = False; print('HATA: login buton blogu')
    else:
        nb = """                TvTile(
                    bare: true,
                    scale: 1.03,
                    onTap: submit,
                    builder: (c, f) => AnimatedContainer(
                        duration: const Duration(milliseconds: 160),
                        width: double.infinity,
                        alignment: Alignment.center,
                        padding: EdgeInsets.symmetric(vertical: _s(c, 15)),
                        decoration: BoxDecoration(
                            gradient: LinearGradient(
                                begin: Alignment.topCenter,
                                end: Alignment.bottomCenter,
                                colors: f
                                    ? const [Color(0xF03A0A10), Color(0xF0B0121E)]
                                    : const [Color(0xCC0B0B0E), Color(0xCC14141A)]),
                            borderRadius: BorderRadius.circular(40),
                            border: Border.all(
                                color: f ? const Color(0xFFFF5A4D) : Colors.white24,
                                width: f ? 2.5 : 1.5),
                            boxShadow: [
                              BoxShadow(
                                  color: Color(f ? 0xCCE50914 : 0x00000000),
                                  blurRadius: f ? 16 : 8,
                                  offset: const Offset(0, 6))
                            ]),
                        child: Row(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Icon(Icons.login_rounded,
                                  size: _s(c, 22), color: Colors.white),
                              SizedBox(width: _s(c, 10)),
                              Text(busy ? 'Bağlanıyor...' : 'Giriş yap',
                                  style: TextStyle(
                                      color: Colors.white,
                                      fontSize: _s(c, 20),
                                      fontWeight: FontWeight.w700)),
                            ]))),
"""
        t = t[:i] + nb + t[j + len(e):]
    wr('tv_login.dart', t)

    # 4) detay: butonlar, sezonlar, bolumler
    f = rd('tv_fancy.dart')
    f = rep(f, "const Color _fxRed = Color(0xFFE53935);",
"""const Color _fxRed = Color(0xFFE53935);

BoxDecoration _fxLamp(bool f, double r,
        {bool strong = false, bool mark = false, bool flat = false}) =>
    BoxDecoration(
        gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: f
                ? const [Color(0xF03A0A10), Color(0xF0B0121E)]
                : flat
                    ? const [Color(0x14FFFFFF), Color(0x14FFFFFF)]
                    : const [Color(0xCC0B0B0E), Color(0xCC14141A)]),
        borderRadius: BorderRadius.circular(r),
        border: Border.all(
            color: f
                ? const Color(0xFFFF5A4D)
                : flat
                    ? Colors.transparent
                    : mark
                        ? const Color(0x99FF3B30)
                        : strong
                            ? Colors.white38
                            : Colors.white24,
            width: f ? 2.5 : 1.5),
        boxShadow: f
            ? const [
                BoxShadow(
                    color: Color(0xCCE50914),
                    blurRadius: 16,
                    offset: Offset(0, 6))
              ]
            : null);""", 'fxLamp')
    # TvFxBtn
    a = f.find("            decoration: BoxDecoration(\n                color: primary")
    m = "                    : null),\n"
    b = f.find(m, a)
    if a < 0 or b < 0:
        ok = False; print('HATA: TvFxBtn dekor')
    else:
        f = f[:a] + "            decoration: _fxLamp(f, s(28), strong: primary),\n" + f[b + len(m):]
    # sezon
    a = f.find("                            decoration: BoxDecoration(\n                                color: f\n                                    ? _fxRed")
    m = "                                    width: f ? 3 : 1)),\n"
    b = f.find(m, a)
    if a < 0 or b < 0:
        ok = False; print('HATA: sezon dekor')
    else:
        f = f[:a] + "                            decoration: _fxLamp(f, s(24), mark: on),\n" + f[b + len(m):]
    # bolum
    a = f.find("                decoration: BoxDecoration(\n                    color: f\n                        ? _fxRed\n                        : Colors.white.withOpacity(0.08),")
    m = "                        width: 3)),\n"
    b = f.find(m, a)
    if a < 0 or b < 0:
        ok = False; print('HATA: bolum dekor')
    else:
        f = f[:a] + "                decoration: _fxLamp(f, s(18), flat: true),\n" + f[b + len(m):]
    wr('tv_fancy.dart', f)

# 5) launcher banner: buyuk logo, koyu zemin
def banner():
    try:
        from PIL import Image, ImageDraw, ImageFilter
    except Exception:
        print('BANNER ATLANDI: Pillow yok. Calistir: pkg install -y python-pillow && python3 uygula9.py banner')
        return
    lp = os.path.join(R, 'assets', 'logo.png')
    if not os.path.exists(lp):
        print('BANNER ATLANDI: assets/logo.png yok'); return
    logo = Image.open(lp).convert('RGBA')
    def make(w, h):
        bg = Image.new('RGB', (w, h), (14, 6, 9))
        px = bg.load()
        for y in range(h):
            for x in range(w):
                d = ((x - w / 2) ** 2 / (w * 0.55) ** 2 + (y - h / 2) ** 2 / (h * 0.9) ** 2)
                k = max(0.0, 1 - d)
                px[x, y] = (int(14 + 70 * k), int(6 + 8 * k), int(9 + 14 * k))
        glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        r = int(h * 0.42)
        gd.ellipse((w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r), fill=(229, 57, 53, 110))
        glow = glow.filter(ImageFilter.GaussianBlur(h * 0.12))
        bg = Image.alpha_composite(bg.convert('RGBA'), glow)
        th = int(h * 0.78)
        tw = int(logo.width * th / logo.height)
        if tw > w * 0.8:
            tw = int(w * 0.8); th = int(logo.height * tw / logo.width)
        lg = logo.resize((tw, th), Image.LANCZOS)
        bg.alpha_composite(lg, ((w - tw) // 2, (h - th) // 2))
        return bg.convert('RGB')
    sizes = {'mdpi': (320, 180), 'hdpi': (480, 270), 'xhdpi': (640, 360),
             'xxhdpi': (960, 540), 'xxxhdpi': (1280, 720), 'tvdpi': (426, 240)}
    found = []
    for root, _, files in os.walk(os.path.join(R, 'icons')):
        for fn in files:
            if fn.startswith('tv_banner.'):
                found.append((root, fn))
    if not found:
        found = [(os.path.join(R, 'icons', 'drawable-xhdpi'), 'tv_banner.png')]
    for root, fn in found:
        os.makedirs(root, exist_ok=True)
        dens = next((k for k in sizes if root.endswith('-' + k)), 'xhdpi')
        if not fn.endswith('.png'):
            os.remove(os.path.join(root, fn))
        make(*sizes[dens]).save(os.path.join(root, 'tv_banner.png'))
        print('banner yazildi:', os.path.relpath(root, R))
banner()
print('TAMAM' if ok else 'BAZI YAMALAR UYGULANAMADI')
