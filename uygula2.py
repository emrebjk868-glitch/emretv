#!/usr/bin/env python3
# TV: mobildeki gibi "Tekrar hos geldin / Kaldigin yerden devam et" ekrani
import os, shutil, sys
L = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/emretv/lib')

W = r'''part of 'main_tv.dart';

class TvWelcome extends StatefulWidget {
  final Xtream x;
  const TvWelcome(this.x, {super.key});
  @override
  State<TvWelcome> createState() => _TvWelcomeState();
}

class _TvWelcomeState extends State<TvWelcome>
    with SingleTickerProviderStateMixin {
  late final AnimationController _c =
      AnimationController(vsync: this, duration: const Duration(seconds: 40))
        ..repeat(reverse: true);
  List<String> _urls = [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final r = await Future.wait(
          [widget.x.newest(Kind.movie), widget.x.newest(Kind.series)]);
      final u = <String>[];
      for (var k = 0; k < 12; k++) {
        for (final l in r) {
          if (k < l.length && l[k].icon.isNotEmpty) u.add(l[k].icon);
        }
      }
      if (mounted) setState(() => _urls = u.take(16).toList());
    } catch (_) {}
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  void _go(Widget w) {
    Navigator.of(context).pushReplacement(PageRouteBuilder(
        transitionDuration: const Duration(milliseconds: 450),
        pageBuilder: (_, __, ___) => w,
        transitionsBuilder: (_, a, __, c) =>
            FadeTransition(opacity: a, child: c)));
  }

  Widget _tile(BuildContext c, String u) => Container(
      width: _s(c, 140),
      height: _s(c, 204),
      margin: const EdgeInsets.only(bottom: 10),
      clipBehavior: Clip.antiAlias,
      decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(10),
          color: const Color(0xFF1A1014)),
      child: Image.network(u,
          fit: BoxFit.cover,
          cacheWidth: 280,
          errorBuilder: (_, __, ___) => const SizedBox()));

  Widget _wall(BuildContext c) {
    final n = _urls.length;
    if (n == 0) return const SizedBox();
    return AnimatedBuilder(
        animation: _c,
        builder: (_, __) => Transform.rotate(
            angle: -0.14,
            child: OverflowBox(
                minWidth: 0,
                minHeight: 0,
                maxWidth: double.infinity,
                maxHeight: double.infinity,
                child: Row(mainAxisSize: MainAxisSize.min, children: [
                  for (var k = 0; k < 10; k++)
                    Transform.translate(
                        offset: Offset(
                            0,
                            (k.isEven ? -1 : 1) *
                                (_c.value - 0.5) *
                                _s(c, 180)),
                        child: Padding(
                            padding: const EdgeInsets.symmetric(horizontal: 6),
                            child: Column(mainAxisSize: MainAxisSize.min, children: [
                              for (var r = 0; r < 5; r++)
                                _tile(c, _urls[(k * 3 + r * 5) % n]),
                            ]))),
                ]))));
  }

  Widget _btn(String label, IconData icon, bool main, VoidCallback onTap,
          {bool auto = false}) =>
      TvTile(
          autofocus: auto,
          scale: 1.06,
          onTap: onTap,
          builder: (c, f) => AnimatedContainer(
              duration: const Duration(milliseconds: 160),
              width: _s(c, 320),
              padding: EdgeInsets.symmetric(vertical: _s(c, 13)),
              decoration: BoxDecoration(
                  gradient: LinearGradient(
                      begin: Alignment.topCenter,
                      end: Alignment.bottomCenter,
                      colors: f
                          ? const [Color(0xF03A0A10), Color(0xF0B0121E)]
                          : main
                              ? const [Color(0xE02A0508), Color(0xE06A0912)]
                              : const [Color(0xCC0B0B0E), Color(0xCC14141A)]),
                  borderRadius: BorderRadius.circular(40),
                  border: Border.all(
                      color: f
                          ? const Color(0xFFFF5A4D)
                          : main
                              ? const Color(0xAAFF3B30)
                              : Colors.white24,
                      width: f ? 2.5 : 1.5),
                  boxShadow: [
                    BoxShadow(
                        color: Color(f ? 0xCCE50914 : main ? 0x55E50914 : 0x00000000),
                        blurRadius: f ? 28 : 14,
                        offset: const Offset(0, 6))
                  ]),
              child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                Icon(icon, size: _s(c, 22), color: Colors.white),
                SizedBox(width: _s(c, 10)),
                Text(label,
                    style: TextStyle(
                        color: Colors.white,
                        fontSize: _s(c, 18),
                        fontWeight: FontWeight.w700)),
              ])));

  @override
  Widget build(BuildContext context) => Scaffold(
          body: Stack(fit: StackFit.expand, children: [
        const ColoredBox(color: Color(0xFF050204)),
        Positioned.fill(child: _wall(context)),
        const Positioned.fill(
            child: DecoratedBox(
                decoration: BoxDecoration(
                    gradient: LinearGradient(
                        begin: Alignment.centerLeft,
                        end: Alignment.centerRight,
                        colors: [
              Color(0xF2050204),
              Color(0xCC050204),
              Color(0x33050204)
            ])))),
        Positioned(
            left: _s(context, 60),
            top: _s(context, 36),
            child: Row(children: [
              Image.asset('assets/logo.png',
                  height: _s(context, 44),
                  errorBuilder: (_, __, ___) => const SizedBox()),
              SizedBox(width: _s(context, 10)),
              Text.rich(TextSpan(children: [
                TextSpan(
                    text: 'Emre',
                    style: TextStyle(
                        color: Colors.white,
                        fontSize: _s(context, 28),
                        fontWeight: FontWeight.w700)),
                TextSpan(
                    text: 'TV',
                    style: TextStyle(
                        color: const Color(0xFFFF3B30),
                        fontSize: _s(context, 28),
                        fontWeight: FontWeight.w700)),
              ])),
            ])),
        Positioned(
            left: _s(context, 60),
            bottom: _s(context, 70),
            child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text('Tekrar hoş geldin',
                      style: TextStyle(
                          color: Colors.white60, fontSize: _s(context, 18))),
                  SizedBox(height: _s(context, 6)),
                  Text('Kaldığın yerden\ndevam et',
                      style: TextStyle(
                          color: Colors.white,
                          height: 1.1,
                          fontSize: _s(context, 44),
                          fontWeight: FontWeight.w700)),
                  SizedBox(height: _s(context, 26)),
                  _btn('Devam et', Icons.play_arrow_rounded, true,
                      () => _go(TvHome(widget.x)),
                      auto: true),
                  SizedBox(height: _s(context, 14)),
                  _btn('Hesabı değiştir', Icons.manage_accounts_outlined, false,
                      () => _go(const TvLogin())),
                ])),
      ]));
}
'''

p = os.path.join(L, 'tv_welcome.dart')
open(p, 'w', encoding='utf-8').write(W)

m = os.path.join(L, 'main_tv.dart')
s = open(m, encoding='utf-8').read()
shutil.copy(m, m + '.yedek_tvwel')
ok = True
if "part 'tv_welcome.dart';" not in s:
    a = "part 'tv_wide.dart';"
    if a in s:
        s = s.replace(a, a + "\npart 'tv_welcome.dart';", 1)
    else:
        ok = False; print('HATA: part satiri yok')
a = "widget.x == null ? const TvLogin() : TvHome(widget.x!)"
if a in s:
    s = s.replace(a, "widget.x == null ? const TvLogin() : TvWelcome(widget.x!)", 1)
else:
    ok = False; print('HATA: home satiri yok')
open(m, 'w', encoding='utf-8').write(s)
print('TAMAM' if ok else 'BAZI YAMALAR UYGULANAMADI')
