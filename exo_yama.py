import re, os, sys, shutil, time
R = os.path.expanduser('~/emretv/')
st = time.strftime('%H%M%S')
def pat(old):
    return re.compile(r'\s+'.join(re.escape(t) for t in old.split()))
def edit(name, ops):
    f = R + ('lib/' + name if '/' not in name else name)
    s = open(f, encoding='utf-8').read()
    orig = s
    for kind, old, new, cnt in ops:
        if new in s:
            continue
        if kind == 'lit':
            c = s.count(old)
            if c != cnt:
                print('HATA %s: %d eslesme (beklenen %d): %s' % (name, c, cnt, old[:70])); sys.exit(1)
            s = s.replace(old, new)
        else:
            m = list(pat(old).finditer(s))
            if len(m) != cnt:
                print('HATA %s: %d eslesme (beklenen %d): %s' % (name, len(m), cnt, old[:70])); sys.exit(1)
            for x in reversed(m):
                s = s[:x.start()] + new + s[x.end():]
    if s != orig:
        shutil.copy(f, f + '.yedek_exo' + st)
        open(f, 'w', encoding='utf-8').write(s)
        print('ok', name)
    else:
        print('degismedi', name)

# --- main_tv.dart: import
edit('main_tv.dart', [('lit', "import 'player.dart';\n", "import 'player.dart';\nimport 'exo.dart';\n", 1)])

# --- player.dart
edit('player.dart', [
 ('lit', "import 'subs.dart';\n", "import 'subs.dart';\nimport 'exo.dart';\n", 1),
 ('pat', "final player = Player( configuration: PlayerConfiguration( bufferSize: UiX.tv ? 64 * 1024 * 1024 : 32 * 1024 * 1024));",
  "late final dynamic player = (UiX.tv && exoOn())\n      ? ExoPlayer(live: live)\n      : Player(\n          configuration: PlayerConfiguration(\n              bufferSize: UiX.tv ? 64 * 1024 * 1024 : 32 * 1024 * 1024));", 1),
 ('pat', "bool get _emb => UiX.tv && (live ? (Store.prefs.getBool('tv_embed_live') ?? true) : (Store.prefs.getBool('tv_embed') ?? true));",
  "bool get _emb =>\n      player is ExoPlayer ||\n      (UiX.tv &&\n          (live\n              ? (Store.prefs.getBool('tv_embed_live') ?? true)\n              : (Store.prefs.getBool('tv_embed') ?? true)));", 1),
 ('lit', "final Player player;", "final dynamic player;", 2),
 ('lit', "Future<void> tvApplyPic(Player pl,", "Future<void> tvApplyPic(dynamic pl,", 1),
 ('lit', "Future<void> tvTuneLive(Player pl)", "Future<void> tvTuneLive(dynamic pl)", 1),
 ('lit', "final Set<Player> _tvPl = {};", "final Set<dynamic> _tvPl = {};", 1),
 ('lit', "final Set<Player> _tvWas = {};", "final Set<dynamic> _tvWas = {};", 1),
 ('lit', "void tvReg(Player p)", "void tvReg(dynamic p)", 1),
 ('lit', "void tvUnreg(Player p)", "void tvUnreg(dynamic p)", 1),
 ('pat', "if (!live) Positioned.fill( child: TitleLogoLoading(",
  "if (!live && player is Player) Positioned.fill( child: TitleLogoLoading(", 1),
])
# Video widget (regex, dotall)
f = R + 'lib/player.dart'
s = open(f, encoding='utf-8').read()
rx = re.compile(r"child:\s*Video\(\s*key:\s*ValueKey\(fit\),(.*?)controls:\s*\(UiX\.tv \|\| _inPip\)\s*\?\s*NoVideoControls\s*:\s*AdaptiveVideoControls,\s*\),", re.S)
if 'player is! Player' in s:
    print('degismedi player.dart (Video)')
else:
    m = rx.findall(s)
    if len(m) != 1:
        print('HATA player.dart Video: %d eslesme' % len(m)); sys.exit(1)
    def sub(mo):
        return ("child: player is! Player\n"
                "                  ? ExoView(\n"
                "                      key: ValueKey(fit),\n"
                "                      player: player,\n"
                "                      fit: fits[fit],\n"
                "                      subStyle: SubStyle.cfg(UiX.tv).style)\n"
                "                  : Video(\n"
                "                key: ValueKey(fit)," + mo.group(1) +
                "controls: (UiX.tv || _inPip) ? NoVideoControls : AdaptiveVideoControls,\n"
                "              ),")
    s2 = rx.sub(sub, s, count=1)
    shutil.copy(f, f + '.yedek_exo' + st)
    open(f, 'w', encoding='utf-8').write(s2)
    print('ok player.dart (Video)')

# --- tv_live.dart
edit('tv_live.dart', [
 ('lit', "  Player? _pl;", "  dynamic _pl;", 1),
 ('pat', "Player get player { if (_pl == null) { _pl = Player( configuration: PlayerConfiguration(bufferSize: 64 * 1024 * 1024)); tvReg(_pl!); } return _pl!; }",
  "dynamic get player {\n    if (_pl == null) {\n      _pl = exoOn()\n          ? ExoPlayer(live: true)\n          : Player(\n              configuration: PlayerConfiguration(bufferSize: 64 * 1024 * 1024));\n      tvReg(_pl);\n    }\n    return _pl;\n  }", 1),
 ('pat', "child: Video( controller: controller, controls: NoVideoControls)",
  "child: player is! Player\n                                    ? ExoView(player: player)\n                                    : Video(\n                                        controller: controller,\n                                        controls: NoVideoControls)", 1),
 ('pat', "child: Video( controller: widget.o.controller, controls: NoVideoControls, fit: BoxFit.contain)",
  "child: widget.o.player is! Player\n                      ? ExoView(player: widget.o.player, fit: BoxFit.contain)\n                      : Video(\n                          controller: widget.o.controller,\n                          controls: NoVideoControls,\n                          fit: BoxFit.contain)", 1),
])

# --- patch_android.py: TV icin Media3 + Kotlin
f = R + 'tools/patch_android.py'
s = open(f, encoding='utf-8').read()
if 'EXO_YAMA' in s:
    print('degismedi patch_android.py')
else:
    anchor = "    print('TV id:',g)\n"
    if s.count(anchor) != 1:
        print('HATA patch_android.py: TV id satiri bulunamadi'); sys.exit(1)
    blk = anchor + '''    # EXO_YAMA: TV icin yerel ExoPlayer (Media3) eklentisi
    ex = pathlib.Path('tools/exo')
    if ex.exists():
        gs = g.read_text()
        v = '1.4.1'
        if kts:
            gs += '\\ndependencies {\\n    implementation("androidx.media3:media3-exoplayer:%s")\\n    implementation("androidx.media3:media3-exoplayer-hls:%s")\\n}\\n' % (v, v)
        else:
            gs += "\\ndependencies {\\n    implementation 'androidx.media3:media3-exoplayer:%s'\\n    implementation 'androidx.media3:media3-exoplayer-hls:%s'\\n}\\n" % (v, v)
        g.write_text(gs)
        for k in a.rglob('MainActivity.*'):
            if k.suffix == '.kt':
                pk = re.search(r'package\\s+([\\w.]+)', k.read_text())
                if pk:
                    (k.parent / 'ExoPlugin.kt').write_text((ex / 'ExoPlugin.kt').read_text().replace('PKG', pk.group(1)))
                    k.write_text((ex / 'MainActivityTv.kt').read_text().replace('PKG', pk.group(1)))
                    print('EXO plugin ok', k)
'''
    s = s.replace(anchor, blk)
    shutil.copy(f, f + '.yedek_exo' + st)
    open(f, 'w', encoding='utf-8').write(s)
    print('ok patch_android.py')
print('BITTI')
