part of 'main_tv.dart';

// "Izlemeye devam et" icin buyuk kartlar (kumanda ile odaklanir)
class TvWideRow extends StatelessWidget {
  final String title;
  final List<Item> items;
  final Xtream x;
  const TvWideRow(this.title, this.items, this.x, {super.key});

  @override
  Widget build(BuildContext context) {
    final cw = _s(context, 300);
    final ch = cw * 9 / 16;
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Padding(
          padding: EdgeInsets.fromLTRB(_s(context, 40), _s(context, 22), 0, 0),
          child: Row(children: [
            Container(width: 4, height: _s(context, 20), color: _red),
            const SizedBox(width: 10),
            Text(title,
                style: TextStyle(
                    color: Colors.white,
                    fontSize: _s(context, 22),
                    fontWeight: FontWeight.w700)),
          ])),
      TvRowCatcher(child: SizedBox(
          height: ch + _s(context, 56),
          child: ListView.builder(
              scrollDirection: Axis.horizontal,
              padding: EdgeInsets.symmetric(
                  horizontal: _s(context, 40), vertical: _s(context, 14)),
              itemCount: items.length,
              itemBuilder: (c, i) {
                final it = items[i];
                final pr = Extras.progress(it);
                return Padding(
                    padding: const EdgeInsets.only(right: 18),
                    child: SizedBox(
                        width: cw,
                        child: TvTile(
                            scale: 1.06,
                            onTap: () async {
                              await openItem(context, x, it);
                              Refresh.tick.value++;
                            },
                            builder: (c2, f) => Column(
                                    crossAxisAlignment:
                                        CrossAxisAlignment.start,
                                    mainAxisSize: MainAxisSize.min,
                                    children: [
                                      SizedBox(
                                          height: ch,
                                          child: ClipRRect(
                                              borderRadius:
                                                  BorderRadius.circular(12),
                                              child: Stack(
                                                  fit: StackFit.expand,
                                                  children: [
                                                    _img(c2, it),
                                                    const DecoratedBox(
                                                        decoration: BoxDecoration(
                                                            gradient: LinearGradient(
                                                                begin: Alignment
                                                                    .topCenter,
                                                                end: Alignment
                                                                    .bottomCenter,
                                                                colors: [
                                                          Color(0x00000000),
                                                          Color(0xCC000000)
                                                        ]))),
                                                    Center(
                                                        child: Icon(
                                                            Icons
                                                                .play_circle_fill_rounded,
                                                            size: _s(c2, 46),
                                                            color: f
                                                                ? Colors.white
                                                                : Colors
                                                                    .white54)),
                                                    if (pr > 0)
                                                      Positioned(
                                                          left: 0,
                                                          right: 0,
                                                          bottom: 0,
                                                          child:
                                                              LinearProgressIndicator(
                                                                  value: pr,
                                                                  minHeight: 5,
                                                                  color: _red,
                                                                  backgroundColor:
                                                                      Colors
                                                                          .white24)),
                                                  ]))),
                                      const SizedBox(height: 6),
                                      Text(it.title,
                                          maxLines: 1,
                                          overflow: TextOverflow.ellipsis,
                                          style: TextStyle(
                                              color: Colors.white,
                                              fontWeight: FontWeight.w600,
                                              fontSize: _s(c2, 14))),
                                    ]))));
              }))),
    ]);
  }
}


// Satir yakalayici: asagi/yukari basinca satirin ilk kartina iner (satir atlamaz)
class TvRowCatcher extends StatefulWidget {
  final Widget child;
  const TvRowCatcher({required this.child, super.key});
  @override
  State<TvRowCatcher> createState() => _TvRowCatcherState();
}

class _TvRowCatcherState extends State<TvRowCatcher> {
  final node = FocusNode(debugLabel: 'tvrow');
  @override
  void dispose() {
    node.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Focus(
      focusNode: node,
      onFocusChange: (v) {
        if (!v) return;
        WidgetsBinding.instance.addPostFrameCallback((_) {
          if (mounted && node.hasPrimaryFocus) node.nextFocus();
        });
      },
      child: widget.child);
}
