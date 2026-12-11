import re, os, sys, shutil, time
L = os.path.expanduser('~/emretv/lib')
files = {}
for n in ('main_tv.dart', 'player.dart'):
    files[n] = open(os.path.join(L, n), encoding='utf-8').read()
def pat(old):
    return re.compile(r'\s+'.join(re.escape(t) for t in old.split()))
def rep(n, old, new):
    s = files[n]
    m = list(pat(old).finditer(s))
    if len(m) != 1:
        print('HATA: %s icinde %d eslesme: %s' % (n, len(m), old.strip()[:60]))
        sys.exit(1)
    files[n] = s[:m[0].start()] + new + s[m[0].end():]
M = 'main_tv.dart'
P = 'player.dart'
# P1 sidebar debounce
rep(M, """onTap: () => setState(() => tab = i),
          onFocus: () {
            if (tab != i) setState(() => tab = i);
          },""", """onTap: () {
            _tabT?.cancel();
            setState(() => tab = i);
          },
          onFocus: () => _focusTab(i),""")
rep(M, """int tab = 0;
  final ValueNotifier<bool> _open""", """int tab = 0;
  Timer? _tabT;
  void _focusTab(int i) {
    _tabT?.cancel();
    if (tab == i) return;
    _tabT = Timer(const Duration(milliseconds: 220), () {
      if (mounted && tab != i) setState(() => tab = i);
    });
  }
  final ValueNotifier<bool> _open""")
rep(M, """Refresh.tick.removeListener(_rf);
    super.dispose();""", """Refresh.tick.removeListener(_rf);
    _tabT?.cancel();
    super.dispose();""")
# P2 search
rep(M, "final q = raw.trim().toLowerCase();", "final q = _tvNorm(raw);")
rep(M, """for (final l in all) {
        for (final i in l) {
          if (i.name.toLowerCase().contains(q)) out.add(i);
          if (out.length >= 60) break;
        }
      }""", """for (final l in all) {
        final low = _tvLow[l] ??= [for (final i in l) _tvNorm(i.name)];
        for (var k = 0; k < l.length; k++) {
          if (low[k].contains(q)) out.add(l[k]);
          if (out.length >= 60) break;
        }
      }""")
rep(M, "c.text.trim().toLowerCase() != q", "_tvNorm(c.text) != q")
# P5 hero timer
rep(M, "if (mounted && !_focused) _step(1);", "if (mounted && !_focused && _visible()) _step(1);")
rep(M, "void _step(int d) {", """bool _visible() {
    if (!TickerMode.of(context)) return false;
    final ro = context.findRenderObject();
    if (ro is! RenderBox || !ro.attached || !ro.hasSize) return false;
    return ro.localToGlobal(Offset.zero).dy + ro.size.height > 0;
  }

  void _step(int d) {""")
# P6 precache
rep(M, """y);
      if (!mounted) return;
      setState(() {});""", """y);
      if (!mounted) return;
      if (back.isNotEmpty) {
        precacheImage(
            ResizeImage(NetworkImage(hiRes(back, 'original')), width: 1920),
            context,
            onError: (_, __) {});
      }
      setState(() {});""")
# P7 skeleton
rep(M, "return const SizedBox(height: 260, child: Center(child: CircularProgressIndicator()));", "return const _TvSkeleton();")
# P4 poster
rep(M, "if (i.icon.isEmpty) return ph();\n  if (i.kind == Kind.live) {", "if (i.icon.isEmpty && i.kind == Kind.live) return ph();\n  if (i.kind == Kind.live) {")
rep(M, """return Image.network(hiRes(i.icon, cw > 480 ? 'w780' : 'w500'),
      fit: BoxFit.cover,
      cacheWidth: cw,
      filterQuality: FilterQuality.medium,
      gaplessPlayback: true,
      loadingBuilder: (c, ch, p) => p == null ? ch : const ShimmerBox(),
      errorBuilder: (_, __, ___) => ph());
}""", """return _TvPosterImg(i, cw, ph);
}

final Expando<List<String>> _tvLow = Expando<List<String>>();

String _tvNorm(String s) {
  final b = StringBuffer();
  for (final r in s.runes) {
    if (r >= 97 && r <= 122 || r >= 48 && r <= 57) {
      b.writeCharCode(r);
    } else if (r >= 65 && r <= 90) {
      b.writeCharCode(r + 32);
    } else {
      switch (r) {
        case 0x130: case 0x131: case 0xEE: case 0xCE: b.write('i'); break;
        case 0x11E: case 0x11F: b.write('g'); break;
        case 0xDC: case 0xFC: b.write('u'); break;
        case 0x15E: case 0x15F: b.write('s'); break;
        case 0xD6: case 0xF6: b.write('o'); break;
        case 0xC7: case 0xE7: b.write('c'); break;
        default: break;
      }
    }
  }
  return b.toString();
}

final Map<String, Future<String>> _tvPosterCache = {};

Future<String> _tvPosterFor(String title) {
  return _tvPosterCache.putIfAbsent(title, () async {
    try {
      final k = await Store.tmdbKey();
      if (k == null || k.isEmpty) return '';
      final year = RegExp(r'\\((\\d{4})\\)').firstMatch(title)?.group(1);
      var q = title.replaceAll(RegExp(r'\\(.*?\\)|\\[.*?\\]'), ' ');
      q = q.replaceAll(RegExp(r'^\\s*[A-Za-z]{2,3}\\s*[:\\-]\\s+'), '');
      q = q.replaceAll(RegExp(r'\\s+'), ' ').trim();
      if (q.length < 2) return '';
      final r = (await Tmdb(k).search(q))
          .where((t) => t.posterUrl.isNotEmpty)
          .toList();
      if (r.isEmpty) return '';
      if (year != null) {
        for (final t in r) {
          if (t.year == year) return t.posterUrl;
        }
      }
      return r.first.posterUrl;
    } catch (_) {
      return '';
    }
  });
}

class _TvPosterImg extends StatefulWidget {
  final Item item;
  final int cw;
  final Widget Function() ph;
  const _TvPosterImg(this.item, this.cw, this.ph);
  @override
  State<_TvPosterImg> createState() => _TvPosterImgState();
}

class _TvPosterImgState extends State<_TvPosterImg> {
  int _try = 0;
  String _alt = '';
  bool _looked = false;

  String get _src => _alt.isNotEmpty ? _alt : widget.item.icon;

  @override
  void initState() {
    super.initState();
    if (widget.item.icon.isEmpty) _lookup();
  }

  void _lookup() {
    if (_looked) return;
    _looked = true;
    _tvPosterFor(widget.item.title).then((u) {
      if (mounted && u.isNotEmpty) setState(() => _alt = u);
    });
  }

  void _fail() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      if (_alt.isEmpty && _try < 1 && widget.item.icon.isNotEmpty) {
        setState(() => _try++);
      } else {
        _lookup();
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final src = _src;
    if (src.isEmpty) return widget.ph();
    return Image.network(hiRes(src, widget.cw > 480 ? 'w780' : 'w500'),
        key: ValueKey('$src#$_try'),
        fit: BoxFit.cover,
        cacheWidth: widget.cw,
        filterQuality: FilterQuality.medium,
        gaplessPlayback: true,
        loadingBuilder: (c, ch, p) => p == null ? ch : const ShimmerBox(),
        errorBuilder: (_, __, ___) {
          _fail();
          return widget.ph();
        });
  }
}

class _TvSkeleton extends StatelessWidget {
  const _TvSkeleton();
  Widget _box(double w, double h) => SizedBox(
      width: w,
      height: h,
      child: ClipRRect(
          borderRadius: BorderRadius.circular(10), child: const ShimmerBox()));
  @override
  Widget build(BuildContext context) {
    return Padding(
        padding: const EdgeInsets.fromLTRB(24, 8, 24, 0),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          _box(double.infinity, 300),
          for (var r = 0; r < 2; r++) ...[
            const SizedBox(height: 22),
            Row(children: [
              for (var k = 0; k < 6; k++) ...[
                _box(130, 190),
                const SizedBox(width: 14),
              ]
            ]),
          ],
        ]));
  }
}""")
# player
rep(P, "nextTimer = Timer.periodic(const Duration(seconds: 6), (t) {", "nextTimer = Timer.periodic(Duration(seconds: UiX.tv ? 1 : 6), (t) {")
rep(P, "title: const Text('+85 sn atla')", "title: Text('+${IntroSvc.fallbackSec(widget.item, widget.seriesTitle)} sn atla')")
rep(P, """['scale', 'spline36'],
                ['scale', 'spline36'],""", "['scale', 'spline36'],")
rep(P, """await player.open(Media(widget.url));
    if (saved > 10) {""", """var tvStart = false;
    if (UiX.tv && saved > 10) {
      try {
        await (player.platform as dynamic).setProperty('start', '$saved');
        tvStart = true;
      } catch (_) {}
    }
    await player.open(Media(widget.url));
    if (tvStart) {
      say('Kaldığın yerden devam ediliyor');
      Future.delayed(const Duration(seconds: 8), () async {
        if (closed || !mounted) return;
        if (player.state.position.inSeconds < saved - 30) {
          await player.seek(Duration(seconds: saved));
        }
      });
    }
    if (saved > 10 && !tvStart) {""")
for n in files:
    shutil.copy(os.path.join(L, n), os.path.join(L, n + '.bak_' + time.strftime('%H%M%S')))
    open(os.path.join(L, n), 'w', encoding='utf-8').write(files[n])
print('TAMAM: tum yamalar uygulandi')
