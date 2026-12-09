# Kullanim (proje kokunde): python3 tv_ana_ekran.py
# Yeni ana ekran (hero) yamasi: yedekli, eslesme yoksa atlar/durur.
import pathlib, shutil, subprocess, sys, time
t = time.strftime('%H%M%S')
HERO = r"""class _HeroInfo {
  final String backdrop, plot, genre, year;
  const _HeroInfo(
      [this.backdrop = '', this.plot = '', this.genre = '', this.year = '']);
}

class TvHero extends StatefulWidget {
  final List<Item> items;
  final Xtream x;
  final VoidCallback onReload;
  const TvHero(this.items, this.x, {required this.onReload, super.key});
  @override
  State<TvHero> createState() => _TvHeroState();
}

class _TvHeroState extends State<TvHero> {
  static final Map<String, _HeroInfo> _cache = {};
  int _idx = 0;
  bool _focused = false;
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _load();
    _timer = Timer.periodic(const Duration(seconds: 7), (_) {
      if (mounted && !_focused) _step(1);
    });
  }

  @override
  void didUpdateWidget(covariant TvHero old) {
    super.didUpdateWidget(old);
    _load();
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _load() async {
    for (final item in List<Item>.of(widget.items)) {
      if (_cache.containsKey(item.key)) continue;
      var m = <String, String>{};
      try {
        m = await widget.x.info(item);
      } catch (_) {}
      var back = RegExp(r'https?://[^,\]\s]+')
              .firstMatch(m['backdrop_path'] ?? '')
              ?.group(0) ??
          '';
      if (back.isEmpty) {
        try {
          final k = await Store.tmdbKey();
          if (k != null) back = await Tmdb(k).backdropByTitle(item.title);
        } catch (_) {}
      }
      final y = RegExp(r'(19|20)\d{2}')
              .firstMatch(m['releasedate'] ?? m['release_date'] ?? '')
              ?.group(0) ??
          (Extras.year(item) > 0 ? '${Extras.year(item)}' : '');
      _cache[item.key] = _HeroInfo(
          hiRes(back, 'w1280'),
          m['plot'] ?? m['description'] ?? '',
          (m['genre'] ?? '').split(RegExp(r'[,/]')).first.trim(),
          y);
      if (!mounted) return;
      setState(() {});
    }
  }

  void _step(int d) {
    if (widget.items.isEmpty) return;
    setState(() => _idx = (_idx + d) % widget.items.length);
  }

  Future<void> _play(Item item) async {
    await Navigator.push(
        context, UiX.route(PlayerScreen(widget.x.url(item), item)));
    Refresh.tick.value++;
  }

  Future<void> _detail(Item item) async {
    await openItem(context, widget.x, item);
    Refresh.tick.value++;
  }

  void _showTop() => Scrollable.ensureVisible(context,
      duration: const Duration(milliseconds: 220), alignment: 0);

  Widget _button(String label, IconData icon, bool primary,
          VoidCallback onTap) =>
      TvTile(
          scale: 1.05,
          onTap: onTap,
          onFocus: _showTop,
          builder: (c, f) => Container(
              padding: EdgeInsets.symmetric(
                  horizontal: _s(c, 24), vertical: _s(c, 11)),
              decoration: BoxDecoration(
                  color: f
                      ? Colors.white
                      : primary
                          ? _red
                          : const Color(0x66000000),
                  borderRadius: BorderRadius.circular(30),
                  border: Border.all(color: Colors.white30)),
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                Icon(icon,
                    size: _s(c, 19), color: f ? Colors.black : Colors.white),
                SizedBox(width: _s(c, 8)),
                Text(label,
                    style: TextStyle(
                        color: f ? Colors.black : Colors.white,
                        fontSize: _s(c, 15),
                        fontWeight: FontWeight.w700)),
              ])));

  Widget _pill(String t) => Container(
      margin: EdgeInsets.only(right: _s(context, 8)),
      padding: EdgeInsets.symmetric(
          horizontal: _s(context, 12), vertical: _s(context, 4)),
      decoration: BoxDecoration(
          color: Colors.white12,
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: Colors.white24)),
      child: Text(t,
          style: TextStyle(
              color: Colors.white,
              fontSize: _s(context, 12),
              fontWeight: FontWeight.w700)));

  Widget _background(Item item, _HeroInfo h) {
    // Genis gorsel yoksa posteri esnetme: sagda tam haliyle goster
    Widget poster() => item.icon.isEmpty
        ? const SizedBox.expand()
        : Align(
            alignment: Alignment.centerRight,
            child: Padding(
                padding: EdgeInsets.only(right: _s(context, 90)),
                child: Image.network(hiRes(item.icon, 'w780'),
                    fit: BoxFit.contain,
                    cacheWidth: 780,
                    filterQuality: FilterQuality.medium,
                    errorBuilder: (_, __, ___) => const SizedBox())));
    if (h.backdrop.isEmpty) return SizedBox.expand(child: poster());
    return Image.network(h.backdrop,
        fit: BoxFit.cover,
        alignment: Alignment.topCenter,
        width: double.infinity,
        height: double.infinity,
        cacheWidth: 1280,
        filterQuality: FilterQuality.medium,
        errorBuilder: (_, __, ___) => poster());
  }

  @override
  Widget build(BuildContext context) {
    if (widget.items.isEmpty) return const SizedBox.shrink();
    final n = _idx % widget.items.length;
    final item = widget.items[n];
    final h = _cache[item.key] ?? const _HeroInfo();
    final badges = Extras.badges(item);
    return Focus(
        canRequestFocus: false,
        skipTraversal: true,
        onFocusChange: (v) => _focused = v,
        child: SizedBox(
            height: _s(context, 430),
            child: Stack(fit: StackFit.expand, children: [
              AnimatedSwitcher(
                  duration: const Duration(milliseconds: 500),
                  child: KeyedSubtree(
                      key: ValueKey(item.key),
                      child: _background(item, h))),
              const DecoratedBox(
                  decoration: BoxDecoration(
                      gradient: LinearGradient(colors: [
                _bg,
                Color(0xCC0B0B0F),
                Color(0x000B0B0F)
              ], stops: [
                0,
                0.38,
                0.75
              ]))),
              const DecoratedBox(
                  decoration: BoxDecoration(
                      gradient: LinearGradient(
                          begin: Alignment.topCenter,
                          end: Alignment.bottomCenter,
                          colors: [Color(0x000B0B0F), _bg],
                          stops: [0.7, 1]))),
              Positioned(
                  left: _s(context, 40),
                  top: _s(context, 56),
                  width: _s(context, 560),
                  child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text('YENİ EKLENEN FİLMLER',
                            style: TextStyle(
                                color: const Color(0xFFFF6B6B),
                                fontSize: _s(context, 13),
                                fontWeight: FontWeight.w800,
                                letterSpacing: 1.1)),
                        SizedBox(height: _s(context, 8)),
                        Text(item.title,
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                            style: TextStyle(
                                color: Colors.white,
                                fontSize: _s(context, 38),
                                fontWeight: FontWeight.w900,
                                height: 1.1)),
                        SizedBox(height: _s(context, 12)),
                        Row(children: [
                          if (h.year.isNotEmpty) _pill(h.year),
                          if (h.genre.isNotEmpty) _pill(h.genre),
                          if (item.score > 0)
                            _pill('★ ${item.score.toStringAsFixed(1)}'),
                          if (badges.isNotEmpty) _pill(badges.first),
                        ]),
                        SizedBox(height: _s(context, 12)),
                        SizedBox(
                            height: _s(context, 46),
                            child: Text(h.plot,
                                maxLines: 2,
                                overflow: TextOverflow.ellipsis,
                                style: TextStyle(
                                    color: Colors.white70,
                                    fontSize: _s(context, 15)))),
                        SizedBox(height: _s(context, 16)),
                        Row(children: [
                          _button('Şimdi izle', Icons.play_arrow_rounded, true,
                              () => _play(item)),
                          SizedBox(width: _s(context, 14)),
                          Focus(
                              canRequestFocus: false,
                              skipTraversal: true,
                              onKeyEvent: (node, e) {
                                if (e is KeyDownEvent &&
                                    e.logicalKey ==
                                        LogicalKeyboardKey.arrowRight) {
                                  _step(1);
                                  return KeyEventResult.handled;
                                }
                                return KeyEventResult.ignored;
                              },
                              child: _button('Daha fazla bilgi',
                                  Icons.info_outline_rounded, false,
                                  () => _detail(item))),
                        ]),
                      ])),
              Positioned(
                  left: 0,
                  right: 0,
                  bottom: _s(context, 12),
                  child: Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        for (var i = 0; i < widget.items.length; i++)
                          Container(
                              margin: const EdgeInsets.symmetric(horizontal: 4),
                              width: _s(context, i == n ? 28 : 8),
                              height: _s(context, 8),
                              decoration: BoxDecoration(
                                  color: i == n ? _red : Colors.white30,
                                  borderRadius: BorderRadius.circular(8)))
                      ])),
              Positioned(
                  right: _s(context, 32),
                  top: _s(context, 22),
                  child: _button('Güncelle', Icons.refresh_rounded, false,
                      widget.onReload)),
            ])));
  }
}

"""

def oku(f): return pathlib.Path(f).read_text(encoding='utf-8')
def yaz(f, s):
    p = pathlib.Path(f)
    shutil.copy(p, f'{p}.yedek_ana_{t}')
    p.write_text(s, encoding='utf-8')

def var(s):
    r = subprocess.run(['grep', '-rEn', s, 'lib'], capture_output=True, text=True)
    return bool(r.stdout.strip())

if not var(r'tmdbKey') or not var(r'badges\('):
    print('DURDU: Store.tmdbKey veya Extras.badges lib icinde yok')
    sys.exit(1)

# 1) api.dart: hiRes
a = oku('lib/api.dart')
if 'String hiRes(' not in a:
    a += ("\n/// TMDB resim adresini istenen boyuta cevirir.\n"
          "String hiRes(String url, [String size = 'w500']) => url.replaceFirstMapped(\n"
          "    RegExp(r'(image\\.tmdb\\.org/t/p/)[^/]+/'), (m) => '${m[1]}$size/');\n")
    yaz('lib/api.dart', a); print('TAMAM api.dart')

# 2) tmdb.dart: backdropByTitle
m = oku('lib/tmdb.dart')
anc = '  Future<String?> logoByTitle('
if 'backdropByTitle' not in m:
    if m.count(anc) != 1: print('ATLANDI tmdb.dart'); sys.exit(1)
    yeni = ("  Future<String> backdropByTitle(String title) async {\n"
            "    final j = await _get('search/movie', {'query': title});\n"
            "    for (final e in (j['results'] as List)) {\n"
            "      final b = e['backdrop_path'];\n"
            "      if (b != null) return 'https://image.tmdb.org/t/p/w1280$b';\n"
            "    }\n    return '';\n  }\n\n")
    yaz('lib/tmdb.dart', m.replace(anc, yeni + anc)); print('TAMAM tmdb.dart')

# 3) main_tv.dart
s = oku('lib/main_tv.dart')
if "import 'tmdb.dart';" not in s:
    s = s.replace("import 'extras.dart';", "import 'extras.dart';\nimport 'tmdb.dart';", 1)
i = s.find('class TvHero extends StatefulWidget')
j = s.find('void _tvAll(')
if i < 0 or j < i or 'class _HeroInfo' in s:
    print('ATLANDI main_tv.dart hero (bulunamadi/zaten var)'); sys.exit(1)
s = s[:i] + HERO + s[j:]
# ust baslik + Guncelle satiri kalkar (zip'te hero icinde)
b1 = s.find("        Padding(\n          padding: EdgeInsets.fromLTRB(_s(context, 40), _s(context, 18)")
b2 = s.find("        FutureBuilder<List<List<Item>>>(\n          future: d.both,")
if b1 < 0 or b2 < b1: print('ATLANDI baslik blogu'); sys.exit(1)
s = s[:b1] + s[b2:]
eski = "TvHero(top.isNotEmpty ? top.take(10).toList() : newMovies.take(10).toList(), d.x),"
if s.count(eski) != 1: print('ATLANDI TvHero cagrisi'); sys.exit(1)
s = s.replace(eski, "TvHero(\n                      (top.isNotEmpty ? top : newMovies)\n                          .where((m) => m.icon.isNotEmpty)\n                          .take(10)\n                          .toList(),\n                      d.x,\n                      onReload: _reload),")
yaz('lib/main_tv.dart', s); print('TAMAM main_tv.dart')
