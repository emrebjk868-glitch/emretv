#!/usr/bin/env python3
# EmreTV TV: gorsel kalite, hero, izlemeye devam et (kart basina sil), satir gecisi
# Kullanim: cd ~/emretv && python3 y_tv_kalite.py
# Eslesmeyen bir yer olursa HICBIR dosyaya dokunmaz, hangi adim tutmadi yazar.
import re, sys, pathlib, shutil, time

L = pathlib.Path('lib')
errs, files, done = [], {}, []


def load(n):
    if n not in files:
        files[n] = (L / n).read_text(encoding='utf-8')
    return files[n]


def ws(p):
    return r'\s*'.join(re.escape(t) for t in p.split())


def sub1(n, old, new, what):
    s = load(n)
    m = list(re.finditer(ws(old), s))
    if len(m) != 1:
        errs.append(f'{n}: {len(m)} eslesme -> {what}')
        return
    files[n] = s[:m[0].start()] + new + s[m[0].end():]
    done.append(what)


for need in ('main_tv.dart', 'tv_wide.dart', 'player.dart', 'api.dart'):
    if not (L / need).exists():
        sys.exit(f'lib/{need} yok. ~/emretv icinde calistir.')

M, W, P, A = 'main_tv.dart', 'tv_wide.dart', 'player.dart', 'api.dart'

if 'TvRowNav(builder: (c0, _) => SizedBox' in load(M) or '_WideImg' in load(W):
    sys.exit('Bu yama zaten uygulanmis.')

# ---- api.dart: TMDB resim boyutu yardimcisi
if 'String hiRes(' not in load(A):
    sub1(A, 'class Category {', r"""/// TMDB resim adresini istenen boyuta cevirir; diger adreslere dokunmaz.
String hiRes(String url, [String size = 'w500']) => url.replaceFirstMapped(
    RegExp(r'(image\.tmdb\.org/t/p/)[^/]+/'), (m) => '${m[1]}$size/');

class Category {""", 'api hiRes')

# ---- poster / afis netligi
sub1(M, 'Widget _img(BuildContext c, Item i, [double w = 150]) {',
     'Widget _img(BuildContext c, Item i, {bool wide = false}) {', '_img imzasi')
if False: sub1(M, """return Image.network(i.icon,
      fit: BoxFit.cover,
      cacheWidth: 320,
      gaplessPlayback: true,""", """return Image.network(hiRes(i.icon, wide ? 'w780' : 'w500'),
      fit: BoxFit.cover,
      cacheWidth: wide ? 780 : 500,
      filterQuality: FilterQuality.medium,
      gaplessPlayback: true,""", 'poster boyutu')
sub1(M, 'maximumSizeBytes = 160 << 20', 'maximumSizeBytes = 220 << 20', 'resim onbellegi')

# ---- hero: kisa donus, kenar cizgisi yok, satir gecisi
if False: sub1(M, 'Timer.periodic(const Duration(seconds: 7), (_) {\n      if (mounted && !_focused) _step(1);',
     'Timer.periodic(const Duration(seconds: 5), (_) {\n      if (mounted) _step(1);', 'hero donus suresi')
sub1(M, """return Focus(
        canRequestFocus: false,
        skipTraversal: true,
        onFocusChange: (v) => _focused = v,
        child: SizedBox(""", 'return TvRowNav(builder: (c0, _) => SizedBox(', 'hero satir gecisi')
sub1(M, """child: KeyedSubtree(
                      key: ValueKey(item.key),
                      child: _background(item, h))),""", """child: KeyedSubtree(
                      key: ValueKey(item.key),
                      child: ShaderMask(
                          blendMode: BlendMode.dstIn,
                          shaderCallback: (r) => const LinearGradient(
                                  begin: Alignment.topCenter,
                                  end: Alignment.bottomCenter,
                                  colors: [
                                Color(0xFF000000),
                                Color(0xFF000000),
                                Color(0x00000000)
                              ],
                                  stops: [0, 0.55, 1])
                              .createShader(r),
                          child: _background(item, h)))),""", 'hero alt solma')
if False: sub1(M, """const DecoratedBox(
                  decoration: BoxDecoration(
                      gradient: LinearGradient(
                          begin: Alignment.topCenter,
                          end: Alignment.bottomCenter,
                          colors: [
                            Color(0x000E0506),
                            Color(0x590E0506),
                            Color(0xC70E0506),
                            _bg
                          ],
                          stops: [0.5, 0.7, 0.88, 1]))),""", '', 'hero alt cizgi kaldir')
sub1(M, """colors: [
                Color(0xE60E0506),
                Color(0x990E0506),
                Color(0x000E0506)
              ], stops: [""", """colors: [
                Color(0xE6000000),
                Color(0x99000000),
                Color(0x00000000)
              ], stops: [""", 'hero sol karartma')
sub1(M, """Positioned(
                  right: _s(context, 32),
                  top: _s(context, 22),
                  child: _button('Güncelle', Icons.refresh_rounded, false,
                      widget.onReload)),""", '', 'hero guncelle butonu kaldir')
sub1(M, """onAll: () => _tvAll(c, d, Kind.series, 0)),
              ],""", """onAll: () => _tvAll(c, d, Kind.series, 0)),
                Padding(
                    padding: EdgeInsets.fromLTRB(
                        _s(context, 40), _s(context, 24), 0, 0),
                    child: Row(children: [
                      _tvBtn(context, 'Güncelle', Icons.refresh_rounded,
                          _reload),
                    ])),
              ],""", 'guncelle sayfa sonuna')

# ---- oynatici: video kalitesi
sub1(P, "fit: fits[fit],\n                controls:",
     "fit: fits[fit],\n                filterQuality: FilterQuality.medium,\n                controls:", 'Video filterQuality')
sub1(P, """['cscale', 'bilinear'],
                ['deband', 'no'],
                ['video-sync', 'audio'],
                ['interpolation', 'no'],
                ['cache', 'yes'],
                ['demuxer-max-bytes', '96MiB'],""", """['scale', 'spline36'],
                ['cscale', 'bilinear'],
                ['dscale', 'mitchell'],
                ['deband', 'no'],
                ['video-sync', 'audio'],
                ['interpolation', 'no'],
                ['cache', 'yes'],
                ['demuxer-max-bytes', '96MiB'],""", 'TV film olcekleme')
sub1(P, 'if (UiX.tv) await tvApplyPic(player, pic);', """if (UiX.tv) {
      if (live) {
        try {
          await (player.platform as dynamic).setProperty('profile', 'fast');
        } catch (_) {}
      }
      await tvApplyPic(player, pic, live);
    }""", 'canli hafif profil')
sub1(P, 'tvApplyPic(player, pic);', 'tvApplyPic(player, pic, live);', 'nextPic')
sub1(P, 'Future<void> tvApplyPic(Player pl, [int? pic]) async {',
     'Future<void> tvApplyPic(Player pl, [int? pic, bool live = false]) async {', 'tvApplyPic imzasi')
sub1(P, 'final v = _tvPicVals[pic ?? tvPicGet()];',
     "final v = List<String>.of(_tvPicVals[pic ?? tvPicGet()]);\n    if (live) v[4] = 'bilinear';", 'tvApplyPic canli')
sub1(P, "['20', '9', '-1', '0', 'bilinear'],", "['20', '9', '-1', '0', 'spline36'],", 'mod 1 keskin')
sub1(P, "['32', '15', '-3', '0', 'bilinear'],", "['32', '15', '-3', '0', 'spline36'],", 'mod 2 keskin')
sub1(P, "const tvPicNames = ['Doğal',", "const tvPicNames = ['Doğal (hafif)',", 'mod adi')
sub1(P, 'await tvApplyPic(pl);', 'await tvApplyPic(pl, null, true);', 'canli onizleme')

# ---- izlemeye devam et: kart basina sil (X), arka plan gorseli
w = load(W)
a = w.find('class TvWideRow extends StatelessWidget {')
b = w.find('// Satir yakalayici')
if a < 0 or b < 0:
    errs.append('tv_wide.dart: TvWideRow blogu bulunamadi')
else:
    new_wide = r"""final Map<String, String> _tvBackdropCache = {};

/// Film/dizi icin genis arka plan gorseli (bulunamazsa bos)
Future<String> tvBackdrop(Xtream x, Item item) async {
  final c = _tvBackdropCache[item.key];
  if (c != null) return c;
  var back = '';
  final ok = item.kind == Kind.movie ||
      (item.kind == Kind.series && item.added != -1);
  if (ok) {
    try {
      final m = await x.info(item);
      back = RegExp(r'https?://[^,\]\s"]+')
              .firstMatch(m['backdrop_path'] ?? '')
              ?.group(0) ??
          '';
    } catch (_) {}
    if (back.isEmpty && item.kind == Kind.movie) {
      try {
        final k = await Store.tmdbKey();
        if (k != null) back = await Tmdb(k).backdropByTitle(item.title);
      } catch (_) {}
    }
  }
  back = back.isEmpty ? '' : hiRes(back, 'w780');
  _tvBackdropCache[item.key] = back;
  return back;
}

class _WideImg extends StatefulWidget {
  final Item item;
  final Xtream x;
  const _WideImg(this.item, this.x);
  @override
  State<_WideImg> createState() => _WideImgState();
}

class _WideImgState extends State<_WideImg> {
  String? _url;

  @override
  void initState() {
    super.initState();
    final c = _tvBackdropCache[widget.item.key];
    if (c != null) {
      _url = c;
    } else {
      tvBackdrop(widget.x, widget.item).then((u) {
        if (mounted) setState(() => _url = u);
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final u = _url;
    if (u == null || u.isEmpty) return _img(context, widget.item, wide: true);
    return Image.network(u,
        fit: BoxFit.cover,
        cacheWidth: 780,
        filterQuality: FilterQuality.medium,
        gaplessPlayback: true,
        errorBuilder: (_, __, ___) => _img(context, widget.item, wide: true));
  }
}

// "Izlemeye devam et": buyuk kartlar; her kartin altinda kendi X (sil) dugmesi var
class TvWideRow extends StatefulWidget {
  final String title;
  final List<Item> items;
  final Xtream x;
  const TvWideRow(this.title, this.items, this.x, {super.key});
  @override
  State<TvWideRow> createState() => _TvWideRowState();
}

class _TvWideRowState extends State<TvWideRow> {
  final Map<String, FocusNode> _card = {}, _del = {};

  FocusNode _c(Item i) =>
      _card.putIfAbsent(i.key, () => FocusNode(debugLabel: 'wide-c-${i.key}'));
  FocusNode _d(Item i) =>
      _del.putIfAbsent(i.key, () => FocusNode(debugLabel: 'wide-d-${i.key}'));

  @override
  void dispose() {
    for (final n in _card.values) {
      n.dispose();
    }
    for (final n in _del.values) {
      n.dispose();
    }
    super.dispose();
  }

  Future<void> _remove(int i) async {
    final items = widget.items;
    if (i < 0 || i >= items.length) return;
    final nextKey =
        items.length > 1 ? items[i + 1 < items.length ? i + 1 : i - 1].key : null;
    await Store.removeRecent(items[i]);
    Refresh.tick.value++;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final n = nextKey == null ? null : _card[nextKey];
      if (mounted && n != null && n.parent != null) n.requestFocus();
    });
  }

  @override
  Widget build(BuildContext context) {
    final cw = _s(context, 300);
    final ch = cw * 9 / 16;
    final items = widget.items;
    return TvRowNav(
        hasHead: true,
        builder: (c0, head) => Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Padding(
                      padding: EdgeInsets.fromLTRB(
                          _s(context, 40), _s(context, 22), 0, 0),
                      child: Row(children: [
                        Container(width: 4, height: _s(context, 20), color: _red),
                        const SizedBox(width: 10),
                        Text(widget.title,
                            style: TextStyle(
                                color: Colors.white,
                                fontSize: _s(context, 22),
                                fontWeight: FontWeight.w700)),
                        const SizedBox(width: 18),
                        TvTile(
                            focusNode: head,
                            scale: 1.06,
                            onTap: () async {
                              await Store.clearRecent();
                              Refresh.tick.value++;
                            },
                            builder: (c, f) => Container(
                                padding: EdgeInsets.symmetric(
                                    horizontal: _s(c, 14), vertical: _s(c, 5)),
                                decoration: BoxDecoration(
                                    color: f ? _red : const Color(0xFF1E1E28),
                                    borderRadius: BorderRadius.circular(20),
                                    border: Border.all(
                                        color: f ? _red : Colors.white24)),
                                child: Text('Tümünü sil',
                                    style: TextStyle(
                                        color: Colors.white,
                                        fontSize: _s(c, 14),
                                        fontWeight: FontWeight.w700)))),
                        const SizedBox(width: 14),
                        Text('Tek tek silmek için karta basıp aşağı git: ✕',
                            style: TextStyle(
                                color: Colors.white38,
                                fontSize: _s(context, 12))),
                      ])),
                  TvRowCatcher(
                      child: SizedBox(
                          height: ch + _s(context, 72),
                          child: ListView.builder(
                              cacheExtent: _s(context, 700),
                              scrollDirection: Axis.horizontal,
                              padding: EdgeInsets.symmetric(
                                  horizontal: _s(context, 40),
                                  vertical: _s(context, 14)),
                              itemCount: items.length,
                              itemBuilder: (c, i) {
                                final it = items[i];
                                final pr = Extras.progress(it);
                                final cardNode = _c(it);
                                final delNode = _d(it);
                                return Padding(
                                    padding: const EdgeInsets.only(right: 18),
                                    child: SizedBox(
                                        width: cw,
                                        child: Focus(
                                            canRequestFocus: false,
                                            skipTraversal: true,
                                            onKeyEvent: (n, e) {
                                              if (e is! KeyDownEvent) {
                                                return KeyEventResult.ignored;
                                              }
                                              if (e.logicalKey ==
                                                      LogicalKeyboardKey
                                                          .arrowDown &&
                                                  cardNode.hasPrimaryFocus &&
                                                  delNode.parent != null) {
                                                delNode.requestFocus();
                                                return KeyEventResult.handled;
                                              }
                                              if (e.logicalKey ==
                                                      LogicalKeyboardKey
                                                          .arrowUp &&
                                                  delNode.hasPrimaryFocus) {
                                                cardNode.requestFocus();
                                                return KeyEventResult.handled;
                                              }
                                              return KeyEventResult.ignored;
                                            },
                                            child: Column(
                                                crossAxisAlignment:
                                                    CrossAxisAlignment.start,
                                                mainAxisSize: MainAxisSize.min,
                                                children: [
                                                  TvTile(
                                                      focusNode: cardNode,
                                                      scale: 1.06,
                                                      onLong: () => _remove(i),
                                                      onTap: () async {
                                                        await openItem(
                                                            context, widget.x, it);
                                                        Refresh.tick.value++;
                                                      },
                                                      builder: (c2, f) =>
                                                          SizedBox(
                                                              height: ch,
                                                              child: ClipRRect(
                                                                  borderRadius:
                                                                      BorderRadius
                                                                          .circular(
                                                                              12),
                                                                  child: Stack(
                                                                      fit: StackFit
                                                                          .expand,
                                                                      children: [
                                                                        _WideImg(
                                                                            it,
                                                                            widget
                                                                                .x),
                                                                        const DecoratedBox(
                                                                            decoration: BoxDecoration(
                                                                                gradient: LinearGradient(
                                                                                    begin: Alignment.topCenter,
                                                                                    end: Alignment.bottomCenter,
                                                                                    colors: [
                                                                              Color(0x00000000),
                                                                              Color(0xCC000000)
                                                                            ]))),
                                                                        Center(
                                                                            child: Icon(
                                                                                Icons.play_circle_fill_rounded,
                                                                                size: _s(c2, 46),
                                                                                color: f ? _red : Colors.white54)),
                                                                        if (pr > 0)
                                                                          Positioned(
                                                                              left: 0,
                                                                              right: 0,
                                                                              bottom: 0,
                                                                              child: LinearProgressIndicator(
                                                                                  value: pr,
                                                                                  minHeight: 5,
                                                                                  color: _red,
                                                                                  backgroundColor: Colors.white24)),
                                                                      ])))),
                                                  const SizedBox(height: 6),
                                                  Row(children: [
                                                    Expanded(
                                                        child: Text(it.title,
                                                            maxLines: 1,
                                                            overflow: TextOverflow
                                                                .ellipsis,
                                                            style: TextStyle(
                                                                color: Colors
                                                                    .white,
                                                                fontWeight:
                                                                    FontWeight
                                                                        .w600,
                                                                fontSize: _s(
                                                                    context,
                                                                    14)))),
                                                    const SizedBox(width: 8),
                                                    TvTile(
                                                        focusNode: delNode,
                                                        scale: 1.15,
                                                        onTap: () => _remove(i),
                                                        builder: (c3, f) =>
                                                            Container(
                                                                width: _s(c3, 28),
                                                                height:
                                                                    _s(c3, 28),
                                                                decoration: BoxDecoration(
                                                                    shape: BoxShape
                                                                        .circle,
                                                                    color: f
                                                                        ? _red
                                                                        : const Color(
                                                                            0x33FFFFFF)),
                                                                child: Icon(
                                                                    Icons
                                                                        .close_rounded,
                                                                    size: _s(
                                                                        c3, 18),
                                                                    color: Colors
                                                                        .white))),
                                                  ]),
                                                ]))));
                              }))),
                ]));
  }
}


"""
    files[W] = w[:a] + new_wide + w[b:]
    done.append('izlemeye devam et X')

if errs:
    print('YAMA UYGULANMADI, hicbir dosya degismedi. Tutmayan adimlar:')
    for e in errs:
        print(' -', e)
    sys.exit(1)

bk = pathlib.Path.home() / 'yedek_kalite' / time.strftime('%Y%m%d_%H%M%S')
bk.mkdir(parents=True, exist_ok=True)
for n, s in files.items():
    shutil.copy(L / n, bk / n)
    (L / n).write_text(s, encoding='utf-8')
for d in done:
    print('TAMAM:', d)
print('BITTI. Yedek:', bk)
