#!/usr/bin/env python3
# Hiz paketi: buyuk JSON'u arka planda coz, afis diske onbellek, tekrar eden hesaplari onle
import os, re, shutil, sys
R = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/emretv')
L = os.path.join(R, 'lib')
ok = True
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s):
    if os.path.exists(p): shutil.copy(p, p + '.yedek_tv6')
    open(p, 'w', encoding='utf-8').write(s)
def need(c, m):
    global ok
    if not c:
        ok = False; print('HATA:', m)
    return c
def P(n): return os.path.join(L, n)

# 1) api.dart: buyuk JSON ayri isolate'te cozulsun (arayuz donmasin)
s = rd(P('api.dart'))
a = "return jsonDecode(utf8.decode(r.bodyBytes, allowMalformed: true));"
if need(a in s, 'api jsonDecode'):
    s = s.replace(a, "final b = r.bodyBytes;\n    if (b.length > 120000) return compute(_decodeJson, b);\n    return _decodeJson(b);", 1)
    s = s.replace("import 'dart:convert';\n",
        "import 'dart:convert';\nimport 'dart:typed_data';\nimport 'package:flutter/foundation.dart' show compute;\n", 1)
    s = s.replace("enum Kind { live, movie, series }",
        "dynamic _decodeJson(Uint8List b) =>\n    jsonDecode(utf8.decode(b, allowMalformed: true));\n\nenum Kind { live, movie, series }", 1)
wr(P('api.dart'), s)

# 2) extras.dart: regex'leri bir kez derle, rozetleri onbellekle
s = rd(P('extras.dart'))
i = s.find('  static List<String> badges(Item i) {')
j = s.find('  static int year(Item i) {')
if need(0 < i < j, 'extras badges'):
    nb = """  static final _re4k = RegExp(r'\\b(4k|uhd|2160p?)\\b');
  static final _reHdr = RegExp(r'\\b(hdr|hdr10|dolby ?vision)\\b');
  static final _reDub = RegExp(r'dublaj|\\btr ?dub');
  static final Expando<List<String>> _bc = Expando<List<String>>();

  static List<String> badges(Item i) {
    final c = _bc[i];
    if (c != null) return c;
    final n = i.name.toLowerCase();
    return _bc[i] = [
      if (_re4k.hasMatch(n)) '4K',
      if (_reHdr.hasMatch(n)) 'HDR',
      if (_reDub.hasMatch(n)) 'DUBLAJ',
    ];
  }

"""
    s = s[:i] + nb + s[j:]
wr(P('extras.dart'), s)

# 3) store.dart: favori / son izlenen listesi degismedikce yeniden cozulmesin
s = rd(P('store.dart'))
a1 = """  static List<Item> favorites() => (prefs.getStringList('fav') ?? [])
      .map((s) => Item.fromJson(jsonDecode(s)))
      .toList();"""
a2 = """  static List<Item> recent() => (prefs.getStringList('recent') ?? [])
      .map((s) => Item.fromJson(jsonDecode(s)))
      .toList();"""
if need(a1 in s and a2 in s, 'store favorites/recent'):
    s = s.replace(a1, """  static List<String>? _favRaw, _recRaw;
  static List<Item>? _favC, _recC;

  static bool _same(List<String> a, List<String> b) {
    if (a.length != b.length) return false;
    for (var i = 0; i < a.length; i++) {
      if (a[i] != b[i]) return false;
    }
    return true;
  }

  static List<Item> favorites() {
    final raw = prefs.getStringList('fav') ?? <String>[];
    if (_favC == null || !_same(raw, _favRaw!)) {
      _favC = raw.map((s) => Item.fromJson(jsonDecode(s))).toList();
      _favRaw = List.of(raw);
    }
    return List.of(_favC!);
  }""", 1)
    s = s.replace(a2, """  static List<Item> recent() {
    final raw = prefs.getStringList('recent') ?? <String>[];
    if (_recC == null || !_same(raw, _recRaw!)) {
      _recC = raw.map((s) => Item.fromJson(jsonDecode(s))).toList();
      _recRaw = List.of(raw);
    }
    return List.of(_recC!);
  }""", 1)
wr(P('store.dart'), s)

# 4) TV: afislar diske onbelleklensin (her acilista tekrar inmesin)
pp = os.path.join(R, 'pubspec.yaml')
s = rd(pp)
if 'cached_network_image' not in s:
    if need('  workmanager: 0.5.2' in s, 'pubspec workmanager'):
        s = s.replace('  workmanager: 0.5.2', '  workmanager: 0.5.2\n  cached_network_image: ^3.4.1', 1)
wr(pp, s)

wr(P('tv_img.dart'), """part of 'main_tv.dart';

// Diske onbellekli ag gorseli (Image.network ile ayni parametreler)
Widget tvNet(String url,
    {Key? key,
    BoxFit? fit,
    int? cacheWidth,
    FilterQuality filterQuality = FilterQuality.low,
    bool gaplessPlayback = false,
    double? width,
    double? height,
    AlignmentGeometry alignment = Alignment.center,
    ImageErrorWidgetBuilder? errorBuilder,
    ImageLoadingBuilder? loadingBuilder}) {
  ImageProvider p = CachedNetworkImageProvider(url);
  if (cacheWidth != null) p = ResizeImage(p, width: cacheWidth);
  return Image(
      key: key,
      image: p,
      fit: fit,
      filterQuality: filterQuality,
      gaplessPlayback: gaplessPlayback,
      width: width,
      height: height,
      alignment: alignment,
      errorBuilder: errorBuilder,
      loadingBuilder: loadingBuilder);
}
""")
s = rd(P('main_tv.dart'))
if "part 'tv_img.dart';" not in s:
    if need("import 'notify.dart';" in s or "import 'tmdb.dart';" in s, 'main_tv import'):
        s = s.replace("import 'tmdb.dart';",
            "import 'tmdb.dart';\nimport 'package:cached_network_image/cached_network_image.dart';", 1)
    if need("part 'tv_wide.dart';" in s, 'main_tv part'):
        s = s.replace("part 'tv_wide.dart';", "part 'tv_wide.dart';\npart 'tv_img.dart';", 1)
s = s.replace('Image.network(', 'tvNet(')
wr(P('main_tv.dart'), s)
for n in ('tv_wide.dart', 'tv_welcome.dart'):
    if os.path.exists(P(n)):
        t = rd(P(n))
        wr(P(n), t.replace('Image.network(', 'tvNet('))

print('TAMAM' if ok else 'BAZI YAMALAR UYGULANAMADI')
