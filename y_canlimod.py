import re, os, sys, shutil, time
f = os.path.expanduser('~/emretv/lib/tv_live.dart')
s = open(f, encoding='utf-8').read()
def pat(old):
    return re.compile(r'\s+'.join(re.escape(t) for t in old.split()))
def rep(old, new):
    global s
    m = list(pat(old).finditer(s))
    if len(m) != 1:
        print('HATA: %d eslesme: %s' % (len(m), old.strip()[:50])); sys.exit(1)
    s = s[:m[0].start()] + new + s[m[0].end():]
rep("StreamSubscription? hs;\n\n  @override\n  void initState() {\n    super.initState();\n    SystemChrome.setEnabledSystemUIMode(SystemUiMode.immersiveSticky);",
"""StreamSubscription? hs;
  int _pic = tvPicGet();

  void _cyc(int d) {
    _pic = (_pic + d + tvPicNames.length) % tvPicNames.length;
    Store.prefs.setInt('tv_pic', _pic);
    tvApplyPic(widget.o.player, _pic, true);
    _flash();
  }

  @override
  void initState() {
    super.initState();
    SystemChrome.setEnabledSystemUIMode(SystemUiMode.immersiveSticky);""")
rep("if (k == LogicalKeyboardKey.select || k == LogicalKeyboardKey.enter) {\n      _flash();",
"""if (k == LogicalKeyboardKey.arrowRight) {
      _cyc(1);
      return KeyEventResult.handled;
    }
    if (k == LogicalKeyboardKey.arrowLeft) {
      _cyc(-1);
      return KeyEventResult.handled;
    }
    if (k == LogicalKeyboardKey.select || k == LogicalKeyboardKey.enter) {
      _flash();""")
rep("child: Text('▲▼ kanal değiştir   •   Geri: listeye dön',",
    "child: Text('◀▶ görüntü: ${tvPicNames[_pic]}   •   ▲▼ kanal değiştir   •   Geri: listeye dön',")
shutil.copy(f, f + '.bak_m' + time.strftime('%H%M%S'))
open(f, 'w', encoding='utf-8').write(s)
print('TAMAM: canli mod yamasi uygulandi')
