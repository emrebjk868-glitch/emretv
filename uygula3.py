#!/usr/bin/env python3
# TV: bildirim (yeni bolum), ayarlar girisleri, TMDB arama, mobil snackbar stili
import os, shutil, sys
L = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/emretv/lib')
ok = True

def rd(n): return open(os.path.join(L, n), encoding='utf-8').read()
def wr(n, s):
    p = os.path.join(L, n); shutil.copy(p, p + '.yedek_tv3')
    open(p, 'w', encoding='utf-8').write(s)
def rep(s, a, b, m):
    global ok
    if a not in s:
        ok = False; print('HATA:', m); return s
    return s.replace(a, b, 1)

s = rd('main_tv.dart')
s = rep(s, "import 'tmdb.dart';", "import 'tmdb.dart';\nimport 'notify.dart';", 'import')
s = rep(s, "  HardwareKeyboard.instance.addHandler(_kb);\n",
 "  HardwareKeyboard.instance.addHandler(_kb);\n"
 "  Future.delayed(const Duration(seconds: 6), () async {\n"
 "    try {\n      await Notifier.start();\n      await Notifier.check();\n    } catch (_) {}\n  });\n", 'main')
s = rep(s, "          useMaterial3: true,\n",
 "          useMaterial3: true,\n"
 "          snackBarTheme: const SnackBarThemeData(\n"
 "              behavior: SnackBarBehavior.floating,\n"
 "              backgroundColor: Color(0xF01B0A10),\n"
 "              elevation: 0,\n"
 "              insetPadding: EdgeInsets.fromLTRB(120, 0, 120, 28),\n"
 "              contentTextStyle: TextStyle(color: Colors.white, fontSize: 18),\n"
 "              shape: RoundedRectangleBorder(\n"
 "                  borderRadius: BorderRadius.all(Radius.circular(18)),\n"
 "                  side: BorderSide(color: Color(0x33FFFFFF)))),\n", 'theme')

# TMDB arama (IPTV'de yoksa)
s = rep(s, "  List<Item> res = [];\n  bool busy = false;\n  final first = FocusNode(debugLabel: 'tv-search-first');",
 "  List<Item> res = [];\n  List<TItem> tmdb = [];\n  bool busy = false;\n  final first = FocusNode(debugLabel: 'tv-search-first');", 'search fields')
s = rep(s, "if (mounted) setState(() => res = []);",
 "if (mounted) setState(() {\n        res = [];\n        tmdb = [];\n      });", 'search q<2')
s = rep(s, "      if (!mounted || _tvNorm(c.text) != q) return;\n      setState(() {\n        res = out;\n        busy = false;\n      });",
 "      var tm = <TItem>[];\n"
 "      if (out.isEmpty) {\n"
 "        try {\n"
 "          final k = await Store.tmdbKey();\n"
 "          if (k != null && k.isNotEmpty) {\n"
 "            tm = (await Tmdb(k).search(raw.trim()))\n"
 "                .where((t) => t.posterUrl.isNotEmpty)\n"
 "                .take(30)\n"
 "                .toList();\n"
 "          }\n"
 "        } catch (_) {}\n"
 "      }\n"
 "      if (!mounted || _tvNorm(c.text) != q) return;\n"
 "      setState(() {\n        res = out;\n        tmdb = tm;\n        busy = false;\n      });", 'search run')
s = rep(s, ": _msg('Sonuç bulunamadı.'))",
 ": tmdb.isNotEmpty\n                            ? _tmdbGrid(context)\n                            : _msg('Sonuç bulunamadı.'))", 'search build')
i = s.find('class _TvSearchState')
j = s.find("  @override\n  Widget build(BuildContext context) =>\n      Column(", i)
if i < 0 or j < 0:
    ok = False; print('HATA: search build konumu')
else:
    g = '''  Widget _tmdbGrid(BuildContext context) => Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
                padding: EdgeInsets.fromLTRB(
                    _s(context, 40), _s(context, 8), _s(context, 40), 4),
                child: Text('Listende yok. TMDB sonuçları (Fragman / detay):',
                    style: TextStyle(
                        color: Colors.white60, fontSize: _s(context, 15)))),
            Expanded(
                child: GridView.builder(
                    padding: EdgeInsets.fromLTRB(
                        _s(context, 40), _s(context, 12), _s(context, 40), 40),
                    gridDelegate: SliverGridDelegateWithMaxCrossAxisExtent(
                        maxCrossAxisExtent: _s(context, 190),
                        mainAxisSpacing: 16,
                        crossAxisSpacing: 16,
                        childAspectRatio: 190 / (190 * 1.5 + 52)),
                    itemCount: tmdb.length,
                    itemBuilder: (ctx, i) {
                      final t = tmdb[i];
                      return TvTile(
                          focusNode: i == 0 ? first : null,
                          scale: 1.06,
                          onTap: () => showTmdbDetail(ctx, widget.d.x, t),
                          builder: (c2, f) => Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Expanded(
                                        child: Container(
                                            decoration: BoxDecoration(
                                                borderRadius:
                                                    BorderRadius.circular(12),
                                                border: Border.all(
                                                    color: f
                                                        ? Colors.white
                                                        : Colors.transparent,
                                                    width: 3)),
                                            child: ClipRRect(
                                                borderRadius:
                                                    BorderRadius.circular(10),
                                                child: SizedBox.expand(
                                                    child: Image.network(
                                                        t.posterUrl,
                                                        fit: BoxFit.cover,
                                                        cacheWidth: 380,
                                                        errorBuilder: (_, __,
                                                                ___) =>
                                                            const ColoredBox(
                                                                color: Color(
                                                                    0xFF1A1C24))))))),
                                    const SizedBox(height: 6),
                                    Text(t.title,
                                        maxLines: 1,
                                        overflow: TextOverflow.ellipsis,
                                        style: TextStyle(
                                            color: Colors.white,
                                            fontSize: _s(c2, 14),
                                            fontWeight: FontWeight.w600)),
                                    Text(
                                        [
                                          if (t.year.isNotEmpty) t.year,
                                          if (t.rating > 0)
                                            '★ ${t.rating.toStringAsFixed(1)}'
                                        ].join(' • '),
                                        style: TextStyle(
                                            color: Colors.white54,
                                            fontSize: _s(c2, 12))),
                                  ]));
                    })),
          ]);

'''
    s = s[:j] + g + s[j:]
wr('main_tv.dart', s)

# Ayarlar: bildirim girisleri
t = rd('tv_extra.dart')
t = rep(t, "  Future<void> _logout() async {",
 "  Future<void> _checkNow() async {\n"
 "    say('Kontrol ediliyor...');\n"
 "    try {\n"
 "      final n = await Notifier.check();\n"
 "      say(n == 0 ? 'Yeni bölüm yok' : '$n dizide yeni bölüm var');\n"
 "    } catch (_) {\n"
 "      say('Kontrol edilemedi');\n"
 "    }\n"
 "  }\n\n  Future<void> _logout() async {", 'settings method')
t = rep(t, "          _tvBtn(context, 'Çıkış yap', Icons.logout_rounded, _logout,",
 "          _tvBtn(context, 'Yeni bölümleri kontrol et',\n"
 "              Icons.notifications_active_rounded, _checkNow),\n"
 "          _tvBtn(context, 'Test bildirimi', Icons.notifications_rounded,\n"
 "              () => Notifier.test().then(say)),\n"
 "          _tvBtn(context, 'Çıkış yap', Icons.logout_rounded, _logout,", 'settings buttons')
wr('tv_extra.dart', t)
print('TAMAM' if ok else 'BAZI YAMALAR UYGULANAMADI')
