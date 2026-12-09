import os,sys,shutil,time
L=os.path.expanduser(sys.argv[1] if len(sys.argv)>1 else '~/emretv/lib')
ts=time.strftime('%Y%m%d_%H%M%S')
def rd(n): return open(os.path.join(L,n),encoding='utf-8').read()
def wr(n,s):
    p=os.path.join(L,n); shutil.copy(p,p+'.yedek_odak_'+ts)
    open(p,'w',encoding='utf-8').write(s)
def sub(s,a,b):
    assert s.count(a)==1,('bulunamadi/cok',a[:50])
    return s.replace(a,b)
m=rd('main_tv.dart')
# 1) one cikanlar: YENI 5 film
m=sub(m,"(top.isNotEmpty ? top : newMovies)\n                          .where((m) => m.icon.isNotEmpty)\n                          .take(10)",
"(newMovies.isNotEmpty ? newMovies : top)\n                          .where((m) => m.icon.isNotEmpty)\n                          .take(5)")
# 2) TvRow: satir gezinme
m=sub(m,"      Column(crossAxisAlignment: CrossAxisAlignment.start, children: [\n        Padding(\n            padding: EdgeInsets.fromLTRB(\n                _s(context, 40), _s(context, 22), 0, 0),",
"      TvRowNav(hasHead: onAll != null, builder: (context, head) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [\n        Padding(\n            padding: EdgeInsets.fromLTRB(\n                _s(context, 40), _s(context, 22), 0, 0),")
m=sub(m,"TvTile(\n                    scale: 1.06,\n                    onTap: onAll!,","TvTile(\n                    focusNode: head,\n                    scale: 1.06,\n                    onTap: onAll!,")
m=sub(m,"child: TvPoster(items[i], x))))),\n      ]);","child: TvPoster(items[i], x))))),\n      ]));")
wr('main_tv.dart',m)
w=rd('tv_wide.dart')
w=sub(w,"    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [","    return TvRowNav(builder: (c0, _) => Column(crossAxisAlignment: CrossAxisAlignment.start, children: [")
w=sub(w,"              }))),\n    ]);\n  }\n}","              }))),\n    ]));\n  }\n}")
w+='''

// Satir gezinme: yukari/asagi her zaman komsu satira iner, satir atlamaz
class TvRowNav extends StatefulWidget {
  final bool hasHead;
  final Widget Function(BuildContext, FocusNode?) builder;
  const TvRowNav({this.hasHead = false, required this.builder, super.key});
  @override
  State<TvRowNav> createState() => _TvRowNavState();
}

class _TvRowNavState extends State<TvRowNav> {
  static final List<_TvRowNavState> _all = [];
  final FocusNode node = FocusNode(
      canRequestFocus: false, skipTraversal: true, debugLabel: 'tvrownav');
  final FocusNode head = FocusNode(debugLabel: 'tvrowhead');
  FocusNode? last;

  @override
  void initState() {
    super.initState();
    _all.add(this);
  }

  @override
  void dispose() {
    _all.remove(this);
    node.dispose();
    head.dispose();
    super.dispose();
  }

  bool _ok(FocusNode? n) =>
      n != null && n.parent != null && (n.context?.mounted ?? false);

  FocusNode? _enter() {
    if (_ok(last) && last!.canRequestFocus) return last;
    final c = node.traversalDescendants
        .where((d) => d != head && d.canRequestFocus && !d.skipTraversal && _ok(d))
        .toList();
    if (c.isEmpty) return widget.hasHead && _ok(head) ? head : null;
    c.sort((a, b) => a.rect.left.compareTo(b.rect.left));
    return c.first;
  }

  FocusNode? _neighbor(int dir) {
    final l = _all.where((s) => s.mounted && s.node.context != null).toList()
      ..sort((a, b) => a.node.rect.top.compareTo(b.node.rect.top));
    final i = l.indexOf(this);
    final j = i + dir;
    if (i < 0 || j < 0 || j >= l.length) return null;
    return l[j]._enter();
  }

  KeyEventResult _key(FocusNode _, KeyEvent e) {
    final k = e.logicalKey;
    final up = k == LogicalKeyboardKey.arrowUp;
    if (!up && k != LogicalKeyboardKey.arrowDown) return KeyEventResult.ignored;
    if (e is KeyUpEvent) return KeyEventResult.ignored;
    if (e is KeyRepeatEvent) return KeyEventResult.handled;
    final cur = FocusManager.instance.primaryFocus;
    final onHead = widget.hasHead && cur == head;
    if (!onHead && cur != null) last = cur;
    FocusNode? t;
    if (up) {
      t = (!onHead && widget.hasHead) ? head : _neighbor(-1);
    } else {
      t = onHead ? _enter() : _neighbor(1);
    }
    if (t == null) return KeyEventResult.ignored;
    t.requestFocus();
    final c = t.context;
    if (c != null) {
      Scrollable.ensureVisible(c,
          duration: const Duration(milliseconds: 180),
          curve: Curves.easeOut,
          alignmentPolicy: up
              ? ScrollPositionAlignmentPolicy.keepVisibleAtStart
              : ScrollPositionAlignmentPolicy.keepVisibleAtEnd);
    }
    return KeyEventResult.handled;
  }

  @override
  Widget build(BuildContext context) => Focus(
      focusNode: node,
      onKeyEvent: _key,
      child: widget.builder(context, widget.hasHead ? head : null));
}
'''
wr('tv_wide.dart',w)
print('TAMAM')
