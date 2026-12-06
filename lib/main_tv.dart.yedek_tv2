import 'dart:async';
import 'dart:ui' show ImageFilter;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:media_kit/media_kit.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'api.dart';
import 'posters.dart';
import 'screens.dart';
import 'store.dart';

const _bg = Color(0xFF0B0B0F);
const _red = Color(0xFFE53935);

// TV ekran olcegi: 1280 genislige gore
double _s(BuildContext c, double v) => v * MediaQuery.of(c).size.width / 1280;

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  MediaKit.ensureInitialized();
  Store.prefs = await SharedPreferences.getInstance();
  HardwareKeyboard.instance.addHandler(_kb);
  runApp(TvApp(await Store.account()));
}

// Yazi alaninda OK'a basinca ekran klavyesini ac
bool _kb(KeyEvent e) {
  if (e is! KeyDownEvent) return false;
  if (e.logicalKey != LogicalKeyboardKey.select &&
      e.logicalKey != LogicalKeyboardKey.enter) {
    return false;
  }
  final n = FocusManager.instance.primaryFocus;
  final c = n?.context;
  if ((n?.debugLabel ?? '').contains('EditableText') ||
      (c != null && c.findAncestorWidgetOfExactType<EditableText>() != null)) {
    SystemChannels.textInput.invokeMethod('TextInput.show');
  }
  return false;
}

class TvApp extends StatefulWidget {
  final Xtream? x;
  const TvApp(this.x, {super.key});
  @override
  State<TvApp> createState() => _TvAppState();
}

class _TvAppState extends State<TvApp> {
  final nav = GlobalKey<NavigatorState>();
  Timer? t;

  @override
  void initState() {
    super.initState();
    if (widget.x == null) {
      // Giris yapilinca TV arayuzune gec
      t = Timer.periodic(const Duration(seconds: 2), (_) async {
        final a = await Store.account();
        if (a != null && mounted) {
          t?.cancel();
          nav.currentState?.pushAndRemoveUntil(
              MaterialPageRoute(builder: (_) => TvHome(a)), (r) => false);
        }
      });
    }
  }

  @override
  void dispose() {
    t?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => MaterialApp(
      navigatorKey: nav,
      title: 'EmreTV',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
          useMaterial3: true,
          brightness: Brightness.dark,
          colorScheme: ColorScheme.fromSeed(
              seedColor: const Color(0xFFD32F2F), brightness: Brightness.dark),
          scaffoldBackgroundColor: _bg),
      home: widget.x == null ? const LoginScreen() : TvHome(widget.x!));
}

// ---------------------------------------------------------------- veri

class TvData {
  final Xtream x;
  final Future<List<Item>> movies, series;
  final Future<List<List<Item>>> both;
  Future<List<Item>>? _live;
  final Map<String, Future<List<Item>>> _cache = {};
  final Map<int, Future<List<Category>>> _cats = {};

  TvData._(this.x, this.movies, this.series)
      : both = Future.wait<List<Item>>([movies, series]);

  factory TvData(Xtream x) =>
      TvData._(x, x.items(Kind.movie), x.items(Kind.series));

  Future<List<Item>> get live => _live ??= x.items(Kind.live);

  Future<List<Item>> cat(Kind k, String id) =>
      _cache.putIfAbsent('${k.index}:$id', () => x.items(k, id));

  Future<List<Category>> cats(Kind k) =>
      _cats.putIfAbsent(k.index, () => x.categories(k));
}

// ---------------------------------------------------------------- ortak parcalar

Widget _msg(String t) => Center(
    child: Padding(
        padding: const EdgeInsets.all(24),
        child: Text(t,
            textAlign: TextAlign.center,
            style: const TextStyle(color: Colors.white60, fontSize: 18))));

Widget _img(BuildContext c, Item i) {
  Widget ph() => Container(
      alignment: Alignment.center,
      padding: const EdgeInsets.all(8),
      decoration: const BoxDecoration(
          gradient: LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              colors: [Color(0xFF3A1218), Color(0xFF14090B)])),
      child: Text(i.name,
          maxLines: 4,
          overflow: TextOverflow.ellipsis,
          textAlign: TextAlign.center,
          style: TextStyle(color: Colors.white70, fontSize: _s(c, 12))));
  if (i.icon.isEmpty) return ph();
  if (i.kind == Kind.live) {
    return Container(
        color: const Color(0xFF1A1C24),
        padding: const EdgeInsets.all(8),
        child: Image.network(i.icon,
            fit: BoxFit.contain,
            cacheWidth: 200,
            gaplessPlayback: true,
            errorBuilder: (_, __, ___) => ph()));
  }
  return Image.network(i.icon,
      fit: BoxFit.cover,
      cacheWidth: 300,
      gaplessPlayback: true,
      errorBuilder: (_, __, ___) => ph());
}

class TvTile extends StatefulWidget {
  final Widget Function(BuildContext, bool) builder;
  final VoidCallback onTap;
  final VoidCallback? onFocus;
  final bool autofocus;
  final double scale;
  const TvTile(
      {super.key,
      required this.builder,
      required this.onTap,
      this.onFocus,
      this.autofocus = false,
      this.scale = 1.08});
  @override
  State<TvTile> createState() => _TvTileState();
}

class _TvTileState extends State<TvTile> {
  bool f = false;

  @override
  Widget build(BuildContext context) => Focus(
        autofocus: widget.autofocus,
        onFocusChange: (v) {
          if (!mounted) return;
          setState(() => f = v);
          if (v) widget.onFocus?.call();
        },
        onKeyEvent: (n, e) {
          if (e is KeyDownEvent &&
              (e.logicalKey == LogicalKeyboardKey.select ||
                  e.logicalKey == LogicalKeyboardKey.enter)) {
            widget.onTap();
            return KeyEventResult.handled;
          }
          return KeyEventResult.ignored;
        },
        child: GestureDetector(
            onTap: widget.onTap,
            child: AnimatedScale(
                scale: f ? widget.scale : 1,
                duration: const Duration(milliseconds: 140),
                child: widget.builder(context, f))),
      );
}

class TvPoster extends StatelessWidget {
  final Item item;
  final Xtream x;
  final double? w;
  const TvPoster(this.item, this.x, {this.w, super.key});

  @override
  Widget build(BuildContext context) => SizedBox(
      width: w ?? _s(context, 150),
      child: TvTile(
          onTap: () => openItem(context, x, item),
          builder: (c, f) => Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    AspectRatio(
                        aspectRatio: 2 / 3,
                        child: Container(
                            decoration: BoxDecoration(
                                borderRadius: BorderRadius.circular(12),
                                border: Border.all(
                                    color:
                                        f ? Colors.white : Colors.transparent,
                                    width: 3),
                                boxShadow: f
                                    ? const [
                                        BoxShadow(
                                            color: Color(0x99E53935),
                                            blurRadius: 24)
                                      ]
                                    : null),
                            child: ClipRRect(
                                borderRadius: BorderRadius.circular(9),
                                child: Stack(fit: StackFit.expand, children: [
                                  _img(c, item),
                                  if (item.kind != Kind.live && item.score > 0)
                                    Positioned(
                                        top: 6,
                                        left: 6,
                                        child: Container(
                                            padding: const EdgeInsets.symmetric(
                                                horizontal: 7, vertical: 2),
                                            decoration: BoxDecoration(
                                                color: const Color(0xCCB71C1C),
                                                borderRadius:
                                                    BorderRadius.circular(8)),
                                            child: Text(
                                                item.score.toStringAsFixed(1),
                                                style: TextStyle(
                                                    color: Colors.white,
                                                    fontSize: _s(c, 12),
                                                    fontWeight:
                                                        FontWeight.w700)))),
                                ])))),
                    const SizedBox(height: 6),
                    Text(item.name,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                            color: f ? Colors.white : Colors.white70,
                            fontSize: _s(c, 13))),
                  ])));
}

class TvRow extends StatelessWidget {
  final String title;
  final List<Item> items;
  final Xtream x;
  const TvRow(this.title, this.items, this.x, {super.key});

  @override
  Widget build(BuildContext context) =>
      Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Padding(
            padding: EdgeInsets.fromLTRB(
                _s(context, 40), _s(context, 22), 0, 0),
            child: Row(children: [
              Container(width: 4, height: _s(context, 20), color: _red),
              const SizedBox(width: 10),
              Text(title,
                  style: TextStyle(
                      color: Colors.white,
                      fontSize: _s(context, 22),
                      fontWeight: FontWeight.w700)),
            ])),
        SizedBox(
            height: _s(context, 150) * 1.5 + _s(context, 82),
            child: ListView.builder(
                scrollDirection: Axis.horizontal,
                padding: EdgeInsets.symmetric(
                    horizontal: _s(context, 40), vertical: _s(context, 14)),
                itemCount: items.length,
                itemBuilder: (c, i) => Padding(
                    padding: const EdgeInsets.only(right: 18),
                    child: TvPoster(items[i], x)))),
      ]);
}

class TvHero extends StatelessWidget {
  final Item item;
  final Xtream x;
  const TvHero(this.item, this.x, {super.key});

  @override
  Widget build(BuildContext context) => SizedBox(
      height: _s(context, 340),
      child: Stack(fit: StackFit.expand, children: [
        if (item.icon.isNotEmpty)
          ImageFiltered(
              imageFilter: ImageFilter.blur(sigmaX: 22, sigmaY: 22),
              child: Image.network(item.icon,
                  fit: BoxFit.cover,
                  cacheWidth: 200,
                  errorBuilder: (_, __, ___) => const SizedBox())),
        const DecoratedBox(
            decoration: BoxDecoration(
                gradient: LinearGradient(
                    begin: Alignment.centerLeft,
                    end: Alignment.centerRight,
                    colors: [Color(0xF00B0B0F), Color(0x990B0B0F)]))),
        Padding(
            padding: EdgeInsets.symmetric(
                horizontal: _s(context, 40), vertical: _s(context, 24)),
            child: Row(children: [
              Expanded(
                  child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                    Text('ÖNE ÇIKAN',
                        style: TextStyle(
                            color: _red,
                            fontSize: _s(context, 14),
                            fontWeight: FontWeight.w800,
                            letterSpacing: 2)),
                    const SizedBox(height: 8),
                    Text(item.name,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                            color: Colors.white,
                            fontSize: _s(context, 40),
                            fontWeight: FontWeight.w800)),
                    const SizedBox(height: 10),
                    if (item.score > 0)
                      Text('★ ${item.score.toStringAsFixed(1)}',
                          style: TextStyle(
                              color: const Color(0xFFFFC107),
                              fontSize: _s(context, 18),
                              fontWeight: FontWeight.w700)),
                    const SizedBox(height: 18),
                    TvTile(
                        autofocus: true,
                        onTap: () => openItem(context, x, item),
                        builder: (c, f) => Container(
                            padding: EdgeInsets.symmetric(
                                horizontal: _s(c, 24), vertical: _s(c, 12)),
                            decoration: BoxDecoration(
                                color: f ? Colors.white : _red,
                                borderRadius: BorderRadius.circular(30)),
                            child: Row(mainAxisSize: MainAxisSize.min, children: [
                              Icon(Icons.play_arrow_rounded,
                                  color: f ? Colors.black : Colors.white),
                              const SizedBox(width: 6),
                              Text('İncele ve izle',
                                  style: TextStyle(
                                      color: f ? Colors.black : Colors.white,
                                      fontSize: _s(c, 17),
                                      fontWeight: FontWeight.w700)),
                            ]))),
                  ])),
              if (item.icon.isNotEmpty)
                SizedBox(
                    width: _s(context, 190),
                    child: AspectRatio(
                        aspectRatio: 2 / 3,
                        child: ClipRRect(
                            borderRadius: BorderRadius.circular(14),
                            child: Image.network(item.icon,
                                fit: BoxFit.cover,
                                cacheWidth: 400,
                                errorBuilder: (_, __, ___) =>
                                    const SizedBox())))),
            ])),
      ]));
}

// ---------------------------------------------------------------- ana ekran

class TvHomePage extends StatelessWidget {
  final TvData d;
  const TvHomePage(this.d, {super.key});

  @override
  Widget build(BuildContext context) => FutureBuilder<List<List<Item>>>(
      future: d.both,
      builder: (c, s) {
        if (s.hasError) {
          return _msg(
              'Yüklenemedi. Bağlantını kontrol edip uygulamayı yeniden aç.');
        }
        if (!s.hasData) return const Center(child: CircularProgressIndicator());
        final m = s.data![0], se = s.data![1];
        final top = Xtream.topOf(m);
        final hero = top.isNotEmpty ? top.first : (m.isNotEmpty ? m.first : null);
        final rows = <MapEntry<String, List<Item>>>[
          MapEntry('Kaldığın yerden devam et', Store.recent()),
          MapEntry('Favori kanallar',
              Store.favorites().where((i) => i.kind == Kind.live).toList()),
          MapEntry('Popüler filmler', top),
          MapEntry('Popüler diziler', Xtream.topOf(se)),
          MapEntry('Yeni eklenen filmler', Xtream.newestOf(m).take(30).toList()),
          MapEntry('Yeni eklenen diziler', Xtream.newestOf(se).take(30).toList()),
        ];
        return ListView(padding: const EdgeInsets.only(bottom: 40), children: [
          if (hero != null) TvHero(hero, d.x),
          for (final r in rows)
            if (r.value.isNotEmpty) TvRow(r.key, r.value, d.x),
        ]);
      });
}

// ---------------------------------------------------------------- canli tv

class TvLive extends StatefulWidget {
  final TvData d;
  const TvLive(this.d, {super.key});
  @override
  State<TvLive> createState() => _TvLiveState();
}

class _TvLiveState extends State<TvLive> {
  List<Category> cats = [
    Category('__fav', 'Favori kanallar'),
    Category('__rec', 'Son izlenenler')
  ];
  Category? cat;
  Future<List<Item>>? chans;
  Item? sel;
  Timer? t;

  @override
  void initState() {
    super.initState();
    cat = cats.first;
    _load();
    widget.d.cats(Kind.live).then((l) {
      if (!mounted) return;
      final hid = Store.hidden(Kind.live);
      final real = l.where((c) => !hid.contains(c.id)).toList();
      setState(() {
        cats = [...cats, ...real];
        final noFav = Store.favorites().every((i) => i.kind != Kind.live);
        if (noFav && real.isNotEmpty) {
          cat = real.first;
          _load();
        }
      });
    }).catchError((_) {});
  }

  @override
  void dispose() {
    t?.cancel();
    super.dispose();
  }

  void _load() {
    final c = cat!;
    if (c.id == '__fav') {
      chans = Future.value(
          Store.favorites().where((i) => i.kind == Kind.live).toList());
    } else if (c.id == '__rec') {
      chans = Future.value(
          Store.recent().where((i) => i.kind == Kind.live).toList());
    } else {
      chans = widget.d.cat(Kind.live, c.id);
    }
  }

  void _pick(Category c, {bool now = false}) {
    if (cat?.id == c.id) return;
    t?.cancel();
    void go() {
      if (!mounted) return;
      setState(() {
        cat = c;
        sel = null;
        _load();
      });
    }

    if (now) {
      go();
    } else {
      t = Timer(const Duration(milliseconds: 350), go);
    }
  }

  Widget _chan(Item it) => Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(children: [
        Expanded(
            child: TvTile(
                scale: 1.03,
                onTap: () => openItem(context, widget.d.x, it),
                onFocus: () => setState(() => sel = it),
                builder: (c, f) => Container(
                    padding: EdgeInsets.all(_s(c, 8)),
                    decoration: BoxDecoration(
                        color: f ? Colors.white : const Color(0x14FFFFFF),
                        borderRadius: BorderRadius.circular(10)),
                    child: Row(children: [
                      SizedBox(
                          width: _s(c, 48),
                          height: _s(c, 48),
                          child: _img(c, it)),
                      const SizedBox(width: 12),
                      Expanded(
                          child: Text(it.name,
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: TextStyle(
                                  color: f ? Colors.black : Colors.white,
                                  fontSize: _s(c, 16)))),
                    ])))),
        const SizedBox(width: 6),
        TvTile(
            scale: 1.15,
            onTap: () async {
              await Store.toggle(it);
              if (!mounted) return;
              setState(() {
                if (cat?.id == '__fav') _load();
              });
            },
            builder: (c, f) => Container(
                padding: EdgeInsets.all(_s(c, 10)),
                decoration: BoxDecoration(
                    color: f ? Colors.white : const Color(0x14FFFFFF),
                    shape: BoxShape.circle),
                child: Icon(
                    Store.isFavorite(it)
                        ? Icons.star_rounded
                        : Icons.star_border_rounded,
                    color: Store.isFavorite(it)
                        ? const Color(0xFFFFC107)
                        : (f ? Colors.black : Colors.white54),
                    size: _s(c, 24)))),
      ]));

  Widget _preview(BuildContext c) {
    final it = sel;
    return Container(
        margin: EdgeInsets.only(bottom: _s(c, 24)),
        padding: EdgeInsets.all(_s(c, 24)),
        decoration: BoxDecoration(
            color: const Color(0x14FFFFFF),
            borderRadius: BorderRadius.circular(16)),
        child: it == null
            ? _msg('Bir kanal seç')
            : Column(mainAxisAlignment: MainAxisAlignment.center, children: [
                SizedBox(
                    width: _s(c, 160), height: _s(c, 160), child: _img(c, it)),
                SizedBox(height: _s(c, 16)),
                Text(it.name,
                    textAlign: TextAlign.center,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                        color: Colors.white,
                        fontSize: _s(c, 24),
                        fontWeight: FontWeight.w700)),
                SizedBox(height: _s(c, 10)),
                Text('OK: tam ekran izle   •   →: favori',
                    style: TextStyle(
                        color: Colors.white54, fontSize: _s(c, 14))),
              ]));
  }

  @override
  Widget build(BuildContext context) => Padding(
      padding: EdgeInsets.fromLTRB(
          _s(context, 24), _s(context, 24), _s(context, 24), 0),
      child: Row(children: [
        SizedBox(
            width: _s(context, 250),
            child: ListView.builder(
                itemCount: cats.length,
                itemBuilder: (c, i) {
                  final k = cats[i];
                  final on = cat?.id == k.id;
                  return Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: TvTile(
                          scale: 1.03,
                          onTap: () => _pick(k, now: true),
                          onFocus: () => _pick(k),
                          builder: (c, f) => Container(
                              padding: EdgeInsets.symmetric(
                                  horizontal: 14, vertical: _s(c, 12)),
                              decoration: BoxDecoration(
                                  color: f
                                      ? Colors.white
                                      : on
                                          ? const Color(0x33E53935)
                                          : const Color(0x14FFFFFF),
                                  borderRadius: BorderRadius.circular(10)),
                              child: Text(k.name,
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                  style: TextStyle(
                                      color: f ? Colors.black : Colors.white,
                                      fontSize: _s(c, 15),
                                      fontWeight: on
                                          ? FontWeight.w700
                                          : FontWeight.w400)))));
                })),
        const SizedBox(width: 16),
        SizedBox(
            width: _s(context, 430),
            child: FutureBuilder<List<Item>>(
                future: chans,
                builder: (c, s) {
                  if (s.hasError) return _msg('Kanallar yüklenemedi.');
                  if (!s.hasData) {
                    return const Center(child: CircularProgressIndicator());
                  }
                  final l = s.data!;
                  if (l.isEmpty) {
                    return _msg(cat?.id == '__fav'
                        ? 'Favori kanal yok. Bir kanalın sağındaki yıldızda OK’a basarak ekle.'
                        : 'Bu listede kanal yok.');
                  }
                  return ListView.builder(
                      itemCount: l.length,
                      itemBuilder: (c, i) => _chan(l[i]));
                })),
        const SizedBox(width: 16),
        Expanded(child: _preview(context)),
      ]));
}

// ---------------------------------------------------------------- film / dizi

class TvGrid extends StatefulWidget {
  final TvData d;
  final Kind kind;
  const TvGrid(this.d, this.kind, {super.key});
  @override
  State<TvGrid> createState() => _TvGridState();
}

class _TvGridState extends State<TvGrid> {
  List<Category> cats = [];
  Category? cat; // null = Tümü

  @override
  void initState() {
    super.initState();
    widget.d.cats(widget.kind).then((l) {
      if (!mounted) return;
      final hid = Store.hidden(widget.kind);
      setState(() => cats = l.where((c) => !hid.contains(c.id)).toList());
    }).catchError((_) {});
  }

  Future<List<Item>> get _items => cat == null
      ? (widget.kind == Kind.movie ? widget.d.movies : widget.d.series)
      : widget.d.cat(widget.kind, cat!.id);

  Widget _chip(String name, Category? k) {
    final on = cat?.id == k?.id;
    return Padding(
        padding: const EdgeInsets.only(right: 10),
        child: TvTile(
            scale: 1.06,
            onTap: () => setState(() => cat = k),
            builder: (c, f) => Container(
                padding: EdgeInsets.symmetric(
                    horizontal: _s(c, 18), vertical: _s(c, 8)),
                decoration: BoxDecoration(
                    color: f
                        ? Colors.white
                        : on
                            ? _red
                            : const Color(0x14FFFFFF),
                    borderRadius: BorderRadius.circular(24)),
                child: Text(name,
                    style: TextStyle(
                        color: f ? Colors.black : Colors.white,
                        fontSize: _s(c, 15),
                        fontWeight: on ? FontWeight.w700 : FontWeight.w400)))));
  }

  @override
  Widget build(BuildContext context) =>
      Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Padding(
            padding: EdgeInsets.fromLTRB(
                _s(context, 40), _s(context, 24), 0, _s(context, 10)),
            child: Text(widget.kind == Kind.movie ? 'Filmler' : 'Diziler',
                style: TextStyle(
                    color: Colors.white,
                    fontSize: _s(context, 28),
                    fontWeight: FontWeight.w800))),
        SizedBox(
            height: _s(context, 56),
            child: ListView(
                scrollDirection: Axis.horizontal,
                padding: EdgeInsets.symmetric(
                    horizontal: _s(context, 40), vertical: 6),
                children: [
                  _chip('Tümü', null),
                  for (final k in cats) _chip(k.name, k),
                ])),
        Expanded(
            child: FutureBuilder<List<Item>>(
                future: _items,
                builder: (c, s) {
                  if (s.hasError) return _msg('Yüklenemedi.');
                  if (!s.hasData) {
                    return const Center(child: CircularProgressIndicator());
                  }
                  final l = s.data!;
                  if (l.isEmpty) return _msg('Bu kategoride içerik yok.');
                  return GridView.builder(
                      padding: EdgeInsets.fromLTRB(_s(c, 40), _s(c, 12),
                          _s(c, 40), 40),
                      gridDelegate: SliverGridDelegateWithMaxCrossAxisExtent(
                          maxCrossAxisExtent: _s(c, 190),
                          mainAxisSpacing: 16,
                          crossAxisSpacing: 16,
                          childAspectRatio: 190 / (190 * 1.5 + 52)),
                      itemCount: l.length,
                      itemBuilder: (c, i) =>
                          TvPoster(l[i], widget.d.x, w: double.infinity));
                })),
      ]);
}

// ---------------------------------------------------------------- arama

class TvSearch extends StatefulWidget {
  final TvData d;
  const TvSearch(this.d, {super.key});
  @override
  State<TvSearch> createState() => _TvSearchState();
}

class _TvSearchState extends State<TvSearch> {
  final c = TextEditingController();
  Timer? t;
  List<Item> res = [];
  bool busy = false;

  @override
  void dispose() {
    t?.cancel();
    c.dispose();
    super.dispose();
  }

  Future<void> _run(String raw) async {
    final q = raw.trim().toLowerCase();
    if (q.length < 2) {
      if (mounted) setState(() => res = []);
      return;
    }
    if (mounted) setState(() => busy = true);
    try {
      final all = await Future.wait<List<Item>>(
          [widget.d.movies, widget.d.series, widget.d.live]);
      final out = <Item>[];
      for (final l in all) {
        for (final i in l) {
          if (i.name.toLowerCase().contains(q)) out.add(i);
          if (out.length >= 60) break;
        }
      }
      if (!mounted || c.text.trim().toLowerCase() != q) return;
      setState(() {
        res = out;
        busy = false;
      });
    } catch (_) {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) =>
      Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Padding(
            padding: EdgeInsets.fromLTRB(_s(context, 40), _s(context, 28),
                _s(context, 40), _s(context, 12)),
            child: TextField(
                controller: c,
                style: TextStyle(fontSize: _s(context, 20)),
                textInputAction: TextInputAction.search,
                onChanged: (v) {
                  t?.cancel();
                  t = Timer(const Duration(milliseconds: 450), () => _run(v));
                },
                onSubmitted: _run,
                decoration: InputDecoration(
                    prefixIcon: const Icon(Icons.search_rounded),
                    hintText: 'Film, dizi veya kanal ara (OK ile klavyeyi aç)',
                    filled: true,
                    fillColor: const Color(0x14FFFFFF),
                    border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(14),
                        borderSide: BorderSide.none),
                    focusedBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(14),
                        borderSide:
                            const BorderSide(color: Colors.white, width: 2))))),
        Expanded(
            child: busy
                ? const Center(child: CircularProgressIndicator())
                : res.isEmpty
                    ? _msg('Aramak için en az 2 harf yaz.')
                    : GridView.builder(
                        padding: EdgeInsets.fromLTRB(_s(context, 40),
                            _s(context, 12), _s(context, 40), 40),
                        gridDelegate: SliverGridDelegateWithMaxCrossAxisExtent(
                            maxCrossAxisExtent: _s(context, 190),
                            mainAxisSpacing: 16,
                            crossAxisSpacing: 16,
                            childAspectRatio: 190 / (190 * 1.5 + 52)),
                        itemCount: res.length,
                        itemBuilder: (ctx, i) => TvPoster(res[i], widget.d.x,
                            w: double.infinity))),
      ]);
}

// ---------------------------------------------------------------- favoriler

class TvFav extends StatelessWidget {
  final Xtream x;
  const TvFav(this.x, {super.key});

  @override
  Widget build(BuildContext context) {
    final fav = Store.favorites();
    final rec = Store.recent();
    if (fav.isEmpty && rec.isEmpty) {
      return _msg(
          'Henüz favori ya da izleme geçmişi yok. Canlı TV’de kanalın sağındaki yıldıza bas.');
    }
    return ListView(padding: const EdgeInsets.only(top: 20, bottom: 40), children: [
      if (fav.isNotEmpty) TvRow('Favoriler', fav, x),
      if (rec.isNotEmpty) TvRow('Son izlenenler', rec, x),
    ]);
  }
}

// ---------------------------------------------------------------- kabuk

class TvHome extends StatefulWidget {
  final Xtream x;
  const TvHome(this.x, {super.key});
  @override
  State<TvHome> createState() => _TvHomeState();
}

class _TvHomeState extends State<TvHome> {
  int tab = 0;
  late final TvData d = TvData(widget.x);
  static const _icons = [
    Icons.home_rounded,
    Icons.live_tv_rounded,
    Icons.movie_rounded,
    Icons.video_library_rounded,
    Icons.search_rounded,
    Icons.star_rounded
  ];
  static const _names = [
    'Ana ekran',
    'Canlı TV',
    'Filmler',
    'Diziler',
    'Ara',
    'Favoriler'
  ];

  Widget _page() {
    switch (tab) {
      case 1:
        return TvLive(d, key: const ValueKey(1));
      case 2:
        return TvGrid(d, Kind.movie, key: const ValueKey(2));
      case 3:
        return TvGrid(d, Kind.series, key: const ValueKey(3));
      case 4:
        return TvSearch(d, key: const ValueKey(4));
      case 5:
        return TvFav(d.x, key: const ValueKey(5));
      default:
        return TvHomePage(d, key: const ValueKey(0));
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
      backgroundColor: _bg,
      body: Row(children: [
        Container(
            width: _s(context, 230),
            color: const Color(0xFF101015),
            padding: EdgeInsets.fromLTRB(16, _s(context, 30), 16, 16),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Padding(
                  padding: const EdgeInsets.only(left: 8, bottom: 26),
                  child: Row(children: [
                    Text('Emre',
                        style: TextStyle(
                            color: Colors.white,
                            fontSize: _s(context, 32),
                            fontWeight: FontWeight.w800)),
                    Text('TV',
                        style: TextStyle(
                            color: _red,
                            fontSize: _s(context, 32),
                            fontWeight: FontWeight.w800)),
                  ])),
              for (var i = 0; i < _names.length; i++)
                Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: TvTile(
                        scale: 1.04,
                        onTap: () => setState(() => tab = i),
                        onFocus: () {
                          if (tab != i) setState(() => tab = i);
                        },
                        builder: (c, f) => Container(
                            padding: EdgeInsets.symmetric(
                                horizontal: 14, vertical: _s(c, 13)),
                            decoration: BoxDecoration(
                                color: f
                                    ? Colors.white
                                    : tab == i
                                        ? const Color(0x33E53935)
                                        : Colors.transparent,
                                borderRadius: BorderRadius.circular(12)),
                            child: Row(children: [
                              Icon(_icons[i],
                                  size: _s(c, 24),
                                  color: f
                                      ? Colors.black
                                      : tab == i
                                          ? _red
                                          : Colors.white70),
                              const SizedBox(width: 12),
                              Text(_names[i],
                                  style: TextStyle(
                                      color: f ? Colors.black : Colors.white,
                                      fontSize: _s(c, 17),
                                      fontWeight: tab == i
                                          ? FontWeight.w700
                                          : FontWeight.w400)),
                            ])))),
            ])),
        Expanded(child: FocusTraversalGroup(child: _page())),
      ]));
}
