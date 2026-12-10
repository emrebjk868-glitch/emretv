import os,sys,shutil,time
L=os.path.expanduser(sys.argv[1] if len(sys.argv)>1 else '~/emretv/lib')
ts=time.strftime('%Y%m%d_%H%M%S')
def rd(n): return open(os.path.join(L,n),encoding='utf-8').read()
def wr(n,s):
    p=os.path.join(L,n); shutil.copy(p,p+'.yedek_gorsel_'+ts)
    open(p,'w',encoding='utf-8').write(s)
def sub(s,a,b):
    assert s.count(a)==1,('bulunamadi/cok',a[:70],s.count(a))
    return s.replace(a,b)
m=rd('main_tv.dart')
# 1) poster netligi: TMDB w500/w780 + ekran yogunluguna gore decode
m=sub(m,"Widget _img(BuildContext c, Item i) {","Widget _img(BuildContext c, Item i, [double w = 150]) {")
m=sub(m,"""  return Image.network(i.icon,
      fit: BoxFit.cover,
      cacheWidth: 400,
      gaplessPlayback: true,""","""  final cw = (_s(c, w) * MediaQuery.of(c).devicePixelRatio * 1.2)
      .round()
      .clamp(260, 960);
  return Image.network(hiRes(i.icon, cw > 480 ? 'w780' : 'w500'),
      fit: BoxFit.cover,
      cacheWidth: cw,
      filterQuality: FilterQuality.medium,
      gaplessPlayback: true,""")
# 2) hero: 5 sn, tam boy afis, alta dogru dogal yayilma
m=sub(m,"Timer.periodic(const Duration(seconds: 7)","Timer.periodic(const Duration(seconds: 5)")
m=sub(m,"hiRes(back, 'w1280')","hiRes(back, 'original')")
m=sub(m,"        cacheWidth: 1280,\n        filterQuality: FilterQuality.medium,\n        errorBuilder: (_, __, ___) => poster());","        cacheWidth: 1920,\n        filterQuality: FilterQuality.medium,\n        errorBuilder: (_, __, ___) => poster());")
a=m.index("              AnimatedSwitcher(\n                  duration: const Duration(milliseconds: 500),")
b=m.index("              Positioned(\n                  left: _s(context, 40),\n                  top: _s(context, 56),")
new='''              ShaderMask(
                  blendMode: BlendMode.dstIn,
                  shaderCallback: (r) => const LinearGradient(
                      begin: Alignment.topCenter,
                      end: Alignment.bottomCenter,
                      colors: [Colors.white, Colors.white, Color(0x00FFFFFF)],
                      stops: [0.0, 0.55, 1.0]).createShader(r),
                  child: Stack(fit: StackFit.expand, children: [
                    AnimatedSwitcher(
                        duration: const Duration(milliseconds: 500),
                        child: KeyedSubtree(
                            key: ValueKey(item.key),
                            child: _background(item, h))),
                    const DecoratedBox(
                        decoration: BoxDecoration(
                            gradient: LinearGradient(colors: [
                      Color(0xE60E0506),
                      Color(0x990E0506),
                      Color(0x000E0506)
                    ], stops: [
                      0,
                      0.38,
                      0.75
                    ]))),
                  ])),
'''
m=m[:a]+new+m[b:]
wr('main_tv.dart',m)
w=rd('tv_wide.dart')
# 3) genis kartlarda yuksek cozunurluk
w=sub(w,"_img(c2, it),","_img(c2, it, 300),")
# 4) her karta ozel carpi
w=sub(w,"                    child: SizedBox(\n                        width: cw,\n                        child: TvTile(\n                            scale: 1.06,","                    child: SizedBox(\n                        width: cw,\n                        child: _WideCard(it, (cn) => TvTile(\n                            focusNode: cn,\n                            scale: 1.06,")
w=sub(w,"                                    ]))));\n              }))),","                                    ])))));\n              }))),")
w=sub(w,"                            onLong: () async {\n                              await Store.removeRecent(it);\n                              Refresh.tick.value++;\n                            },\n","")
w=sub(w,"                            onTap: () async {\n                              await openItem(context, x, it);","                            onTap: () async {\n                              await openItem(context, x, it);")
w=sub(w,"if (!onHead && cur != null) last = cur;","if (!onHead && cur != null && cur.debugLabel != 'tvx') last = cur;")
w=sub(w,"            Text('Tek tek silmek için OK\\'a basılı tut',\n                style: TextStyle(color: Colors.white38, fontSize: _s(context, 12))),\n","            Text('Karta basıp yukarı: ✕ ile tek tek sil',\n                style: TextStyle(color: Colors.white38, fontSize: _s(context, 12))),\n")
w+='''

// Kart + kendi capraz (sadece o filmi siler). Karttayken yukari = carpi, asagi = kart
class _WideCard extends StatefulWidget {
  final Item it;
  final Widget Function(FocusNode) card;
  const _WideCard(this.it, this.card);
  @override
  State<_WideCard> createState() => _WideCardState();
}

class _WideCardState extends State<_WideCard> {
  final FocusNode cn = FocusNode(debugLabel: 'tvcard');
  final FocusNode xn = FocusNode(debugLabel: 'tvx');

  @override
  void dispose() {
    cn.dispose();
    xn.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) =>
      Stack(clipBehavior: Clip.none, children: [
        Focus(
            canRequestFocus: false,
            skipTraversal: true,
            onKeyEvent: (n, e) {
              if (e is KeyDownEvent &&
                  e.logicalKey == LogicalKeyboardKey.arrowUp &&
                  cn.hasFocus) {
                xn.requestFocus();
                return KeyEventResult.handled;
              }
              return KeyEventResult.ignored;
            },
            child: widget.card(cn)),
        Positioned(
            top: 6,
            right: 6,
            child: Focus(
                canRequestFocus: false,
                skipTraversal: true,
                onKeyEvent: (n, e) {
                  if (e is KeyDownEvent &&
                      e.logicalKey == LogicalKeyboardKey.arrowDown &&
                      xn.hasFocus) {
                    cn.requestFocus();
                    return KeyEventResult.handled;
                  }
                  return KeyEventResult.ignored;
                },
                child: TvTile(
                    focusNode: xn,
                    scale: 1.2,
                    onTap: () async {
                      await Store.removeRecent(widget.it);
                      Refresh.tick.value++;
                    },
                    builder: (c, f) => Container(
                        width: _s(c, 30),
                        height: _s(c, 30),
                        decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            color: f ? _red : const Color(0xAA000000),
                            border: Border.all(
                                color: f ? Colors.white : Colors.white38)),
                        child: Icon(Icons.close_rounded,
                            size: _s(c, 18), color: Colors.white))))),
      ]);
}
'''
wr('tv_wide.dart',w)
# 5) oynatici: TV'de daha keskin olcekleme
p=rd('player.dart')
p=sub(p,"                ['profile', 'fast'],\n                ['deband', 'no'],","                ['profile', 'fast'],\n                ['scale', 'spline36'],\n                ['cscale', 'bilinear'],\n                ['deband', 'no'],")
wr('player.dart',p)
print('TAMAM')
