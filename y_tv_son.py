import os, sys, shutil, time

# EmreTV TV son yama: canli kanal arkada calmasin, goruntu modu menusu,
# hero alt kenari, satir gezinmede gizli sayfa korumasi.
# Sadece TV (UiX.tv) kodunu etkiler. Eslesme yoksa o adimi atlar.
# Kullanim: python3 y_tv_son.py [lib_klasoru]   (once y_tv_odak.py, sonra y_tv_hiz.py calismis olmali)

L = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/emretv/lib')
ts = time.strftime('%Y%m%d_%H%M%S')
atlanan = []


def rd(n):
    return open(os.path.join(L, n), encoding='utf-8').read()


def wr(n, s):
    p = os.path.join(L, n)
    shutil.copy(p, p + '.yedek_son_' + ts)
    open(p, 'w', encoding='utf-8').write(s)


def sub(s, a, b, ad):
    c = s.count(a)
    if c != 1:
        atlanan.append((ad, c))
        print('ATLANDI:', ad, '(eslesme', c, ')')
        return s
    print('TAMAM:', ad)
    return s.replace(a, b)


# ---------------------------------------------------------------- player.dart
p = rd('player.dart')

# TV: ayrintili modlar menuden secilir; spline36 / saturation / contrast sabit satirlari kalkar
p = sub(p,
        "                ['scale', 'spline36'],\n                ['saturation', '12'],\n                ['contrast', '6'],\n                ['deband', 'no'],",
        "                ['deband', 'no'],",
        'TV sabit goruntu satirlari kaldirildi')

p = sub(p,
        "          } catch (_) {}\n        }\n      }\n    } catch (_) {}\n  }\n\n  void setSleep(int m) {",
        "          } catch (_) {}\n        }\n      }\n    } catch (_) {}\n    if (UiX.tv) await tvApplyPic(player, pic);\n  }\n\n  void setSleep(int m) {",
        'Acilista goruntu modu uygula')

p = sub(p,
        "  int fit = (Store.prefs.getInt('fit') ?? 1).clamp(0, 2).toInt();\n",
        "  int fit = (Store.prefs.getInt('fit') ?? 1).clamp(0, 2).toInt();\n"
        "  int pic = tvPicGet();\n"
        "\n"
        "  void nextPic() {\n"
        "    setState(() => pic = (pic + 1) % tvPicNames.length);\n"
        "    Store.prefs.setInt('tv_pic', pic);\n"
        "    tvApplyPic(player, pic);\n"
        "  }\n",
        'Goruntu modu alani ve nextPic')

p = sub(p,
        "  void _tvOptions() {\n    showModalBottomSheet(",
        "  void _tvOptions({bool focusPic = false}) {\n    showModalBottomSheet(",
        '_tvOptions parametresi')

p = sub(p,
        "ListTile(autofocus: true, leading: const Icon(Icons.speed)",
        "ListTile(autofocus: !focusPic, leading: const Icon(Icons.speed)",
        'Hiz satiri odagi')

p = sub(p,
        "                  onTap: () { Navigator.pop(c); nextFit(); }),\n",
        "                  onTap: () { Navigator.pop(c); nextFit(); }),\n"
        "              ListTile(autofocus: focusPic, leading: const Icon(Icons.palette),\n"
        "                  title: Text('Renk canlılığı: ${tvPicNames[pic]}'),\n"
        "                  onTap: () {\n"
        "                    Navigator.pop(c);\n"
        "                    nextPic();\n"
        "                    Future.delayed(const Duration(milliseconds: 200), () {\n"
        "                      if (mounted) _tvOptions(focusPic: true);\n"
        "                    });\n"
        "                  }),\n",
        'Menude Renk canliligi satiri')

p = sub(p,
        "    HardwareKeyboard.instance.addHandler(_tvKey);",
        "    HardwareKeyboard.instance.addHandler(_tvKey);\n    tvReg(player);",
        'Oynatici kaydi')

p = sub(p,
        "    sleepTimer?.cancel();\n    player.dispose();",
        "    sleepTimer?.cancel();\n    tvUnreg(player);\n    player.dispose();",
        'Oynatici kaydi silme')

if 'tvApplyPic(Player' not in p:
    p += '''

// ---------------------------------------------------------------------------
// TV: goruntu modu, canli oynatici ayari, uygulama arka plana gidince durdurma
const tvPicNames = ['Doğal', 'Canlı', 'Çok canlı', 'Canlı + keskin'];
// doygunluk, kontrast, parlaklik, gama, olcekleyici
const _tvPicVals = [
  ['6', '3', '0', '0', 'bilinear'],
  ['20', '9', '-1', '0', 'bilinear'],
  ['32', '15', '-3', '0', 'bilinear'],
  ['20', '9', '-1', '0', 'spline36'],
];

int tvPicGet() => (Store.prefs.getInt('tv_pic') ?? 2).clamp(0, 3).toInt();

Future<void> tvApplyPic(Player pl, [int? pic]) async {
  if (!UiX.tv) return;
  try {
    final dynamic p = pl.platform;
    if (p == null) return;
    final v = _tvPicVals[pic ?? tvPicGet()];
    const keys = ['saturation', 'contrast', 'brightness', 'gamma', 'scale'];
    for (var i = 0; i < keys.length; i++) {
      try {
        await p.setProperty(keys[i], v[i]);
      } catch (_) {}
    }
  } catch (_) {}
}

// Canli TV onizleme/tam ekran oynaticisi icin TV ayari
Future<void> tvTuneLive(Player pl) async {
  try {
    final dynamic p = pl.platform;
    if (p != null) {
      for (final kv in const [
        ['hwdec', 'mediacodec,mediacodec-copy'],
        ['profile', 'fast'],
        ['deband', 'no'],
        ['video-sync', 'audio'],
        ['interpolation', 'no'],
        ['cache', 'yes'],
        ['demuxer-max-bytes', '48MiB'],
        ['demuxer-readahead-secs', '10'],
        ['network-timeout', '20'],
      ]) {
        try {
          await p.setProperty(kv[0], kv[1]);
        } catch (_) {}
      }
    }
  } catch (_) {}
  await tvApplyPic(pl);
}

final Set<Player> _tvPl = {};
final Set<Player> _tvWas = {};
AppLifecycleListener? _tvLife;

void tvReg(Player p) {
  if (!UiX.tv) return;
  _tvPl.add(p);
  _tvLife ??= AppLifecycleListener(onStateChange: (s) {
    if (s == AppLifecycleState.hidden || s == AppLifecycleState.paused) {
      _tvWas.clear();
      for (final x in _tvPl) {
        if (x.state.playing) _tvWas.add(x);
        x.pause();
      }
    } else if (s == AppLifecycleState.resumed) {
      for (final x in _tvWas) {
        if (_tvPl.contains(x)) x.play();
      }
      _tvWas.clear();
    }
  });
}

void tvUnreg(Player p) {
  _tvPl.remove(p);
  _tvWas.remove(p);
}
'''
    print('TAMAM: player.dart yardimci fonksiyonlar eklendi')

wr('player.dart', p)

# ---------------------------------------------------------------- tv_live.dart
t = rd('tv_live.dart')

t = sub(t,
        "class TvLive extends StatefulWidget {\n  final TvData d;",
        "class TvLive extends StatefulWidget {\n  // Canli sekme disinda onizleme arkada calmasin\n  static final ValueNotifier<bool> active = ValueNotifier<bool>(true);\n  final TvData d;",
        'TvLive.active')

t = sub(t,
        "  Player get player => _pl ??= Player();\n",
        "  bool _tuned = false;\n"
        "  Player get player {\n"
        "    if (_pl == null) {\n"
        "      _pl = Player(\n"
        "          configuration: PlayerConfiguration(bufferSize: 64 * 1024 * 1024));\n"
        "      tvReg(_pl!);\n"
        "    }\n"
        "    return _pl!;\n"
        "  }\n",
        'Canli oynatici ayari ve kaydi')

t = sub(t,
        "    super.initState();\n    cat = cats.first;",
        "    super.initState();\n    TvLive.active.addListener(_act);\n    cat = cats.first;",
        'active dinleyici')

t = sub(t,
        "    _pl?.dispose();\n    super.dispose();",
        "    TvLive.active.removeListener(_act);\n    if (_pl != null) tvUnreg(_pl!);\n    _pl?.dispose();\n    super.dispose();",
        'dispose temizligi')

t = sub(t,
        "  // Secili kanali kucuk ekranda oynat\n  void _play(Item it) {\n    playing = it;\n    player.open(Media(widget.d.x.url(it)));\n  }",
        "  // Baska sekmeye gecilince kanal durur, donunce devam eder\n"
        "  void _act() {\n"
        "    if (TvLive.active.value) {\n"
        "      _pl?.play();\n"
        "    } else {\n"
        "      pt?.cancel();\n"
        "      _pl?.pause();\n"
        "    }\n"
        "  }\n"
        "\n"
        "  // Secili kanali kucuk ekranda oynat\n"
        "  Future<void> _play(Item it) async {\n"
        "    playing = it;\n"
        "    final p = player;\n"
        "    if (!_tuned) {\n"
        "      _tuned = true;\n"
        "      await tvTuneLive(p);\n"
        "    }\n"
        "    if (!mounted) return;\n"
        "    p.open(Media(widget.d.x.url(it)));\n"
        "  }",
        '_play ve _act')

wr('tv_live.dart', t)

# ---------------------------------------------------------------- main_tv.dart
m = rd('main_tv.dart')

m = sub(m,
        "  Widget _pages() {\n    if (!_keep.contains(tab)) return _page();",
        "  Widget _pages() {\n    TvLive.active.value = tab == 2;\n    if (!_keep.contains(tab)) return _page();",
        'Sekme degisince canli durdur')

# Hero: alt kenar cizgisi gorunmesin (tutarli renk, yumusak gecis)
m = sub(m,
        "                Color(0xCC0B0B0F),\n                Color(0x000B0B0F)\n              ], stops: [",
        "                Color(0xCC0E0506),\n                Color(0x000E0506)\n              ], stops: [",
        'Hero sol gecis rengi')

m = sub(m,
        "                          colors: [Color(0x000B0B0F), _bg],\n                          stops: [0.7, 1]))),",
        "                          colors: [\n"
        "                            Color(0x000E0506),\n"
        "                            Color(0x590E0506),\n"
        "                            Color(0xC70E0506),\n"
        "                            _bg\n"
        "                          ],\n"
        "                          stops: [0.5, 0.7, 0.88, 1]))),",
        'Hero alt kenar yumusatma')

wr('main_tv.dart', m)

# ---------------------------------------------------------------- tv_wide.dart
w = rd('tv_wide.dart')

w = sub(w,
        "    final l = _all.where((s) => s.mounted && s.node.context != null).toList()",
        "    final l = _all\n        .where((s) =>\n            s.mounted &&\n            s.node.context != null &&\n            s.node.traversalDescendants.isNotEmpty)\n        .toList()",
        'Gizli sayfa satirlarini yok say')

wr('tv_wide.dart', w)

print('BITTI. Atlanan adim:', len(atlanan))
