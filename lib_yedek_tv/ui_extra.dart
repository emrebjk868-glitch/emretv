import 'package:flutter/material.dart';

// Acilis animasyonu: logo yaylanir, E M R E T V harfleri tek tek buyukten
// kucuge iner, "PREMIUM IPTV" silik belirir, sonra katman soner.
// Mobil ve TV ayni sinifi kullanir (olcek ekran boyutundan hesaplanir).
class SplashGate extends StatefulWidget {
  static bool shown = false;
  final Widget child;
  const SplashGate(this.child, {super.key});
  @override
  State<SplashGate> createState() => _SplashGateState();
}

class _SplashGateState extends State<SplashGate>
    with SingleTickerProviderStateMixin {
  static const int _total = 3200;
  static const Color _bg = Color(0xFF0D0809);
  static const Color _red = Color(0xFFE83A40);
  AnimationController? _c;
  bool _gone = false;

  @override
  void initState() {
    super.initState();
    if (SplashGate.shown) {
      _gone = true;
      return;
    }
    SplashGate.shown = true;
    _c = AnimationController(
        vsync: this, duration: const Duration(milliseconds: _total));
    _c!.forward().whenComplete(() {
      if (mounted) setState(() => _gone = true);
    });
  }

  @override
  void dispose() {
    _c?.dispose();
    super.dispose();
  }

  // ms zamaninda baslayan, dur ms suren ilerleme (0..1)
  double _p(double ms, int start, int dur, [Curve cv = Curves.linear]) {
    final t = ((ms - start) / dur).clamp(0.0, 1.0).toDouble();
    return cv.transform(t);
  }

  Widget _letter(String ch, Color col, double size, double ms, int start) {
    final v = _p(ms, start, 550);
    final e = Curves.easeOutBack.transform(v);
    final op = Curves.easeOut.transform((v / 0.5).clamp(0.0, 1.0).toDouble());
    return Opacity(
        opacity: op,
        child: Transform.translate(
            offset: Offset(0, -size * 0.6 * (1 - e)),
            child: Transform.scale(
                scale: 2.6 - 1.6 * e,
                child: Padding(
                    padding: const EdgeInsets.only(right: 6),
                    child: Text(ch,
                        style: TextStyle(
                            fontSize: size,
                            fontWeight: FontWeight.w800,
                            color: col,
                            decoration: TextDecoration.none))))));
  }

  Widget _overlay(BuildContext context) {
    final sz = MediaQuery.of(context).size;
    final logo = (sz.shortestSide * 0.34).clamp(110.0, 260.0).toDouble();
    final fs = (sz.width * 0.11).clamp(34.0, 80.0).toDouble();
    final ms = _c!.value * _total;
    final lv = _p(ms, 0, 700, Curves.elasticOut);
    final lop = _p(ms, 0, 300, Curves.easeOut);
    final pre = _p(ms, 2100, 500, Curves.easeIn);
    final fade = 1.0 - _p(ms, 2800, 400);
    return IgnorePointer(
        ignoring: fade < 0.5,
        child: Opacity(
            opacity: fade,
            child: Container(
                color: _bg,
                alignment: Alignment.center,
                child: Column(mainAxisSize: MainAxisSize.min, children: [
                  Opacity(
                      opacity: lop,
                      child: Transform.scale(
                          scale: 0.6 + 0.4 * lv,
                          child: Image.asset('assets/logo.png',
                              width: logo,
                              errorBuilder: (_, __, ___) =>
                                  SizedBox(width: logo, height: logo)))),
                  SizedBox(height: fs * 0.5),
                  Row(mainAxisSize: MainAxisSize.min, children: [
                    _letter('E', Colors.white, fs, ms, 800),
                    _letter('M', Colors.white, fs, ms, 930),
                    _letter('R', Colors.white, fs, ms, 1060),
                    _letter('E', Colors.white, fs, ms, 1190),
                    SizedBox(width: fs * 0.3),
                    _letter('T', _red, fs, ms, 1450),
                    _letter('V', _red, fs, ms, 1650),
                  ]),
                  SizedBox(height: fs * 0.3),
                  Opacity(
                      opacity: pre * 0.55,
                      child: Text('PREMIUM IPTV',
                          style: TextStyle(
                              fontSize: fs * 0.3,
                              letterSpacing: fs * 0.12,
                              color: Colors.white,
                              fontWeight: FontWeight.w500,
                              decoration: TextDecoration.none))),
                ]))));
  }

  @override
  Widget build(BuildContext context) => Stack(children: [
        widget.child,
        if (!_gone)
          Positioned.fill(
              child: AnimatedBuilder(
                  animation: _c!,
                  builder: (ctx, _) => _overlay(ctx))),
      ]);
}
