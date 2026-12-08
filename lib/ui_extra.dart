import 'dart:math' as math;
import 'package:flutter/material.dart';

// Sinematik acilis: kirmizi "E" serit serit olusur, renkli isik cizgileri
// ekrana yayilir, EMRETV yazisi belirir, kamera harfe dalar, uygulama acilir.
// Uygulama, animasyon bitene kadar hic cizilmez (takilma/atlama olmaz).
class SplashGate extends StatefulWidget {
  static bool shown = false;
  final Widget child;
  const SplashGate(this.child, {super.key});
  @override
  State<SplashGate> createState() => _SplashGateState();
}

class _SplashGateState extends State<SplashGate>
    with SingleTickerProviderStateMixin {
  static const int total = 5400;
  AnimationController? _c;
  bool _done = false;

  @override
  void initState() {
    super.initState();
    if (SplashGate.shown) {
      _done = true;
      return;
    }
    SplashGate.shown = true;
    _c = AnimationController(
        vsync: this, animationBehavior: AnimationBehavior.preserve, duration: const Duration(milliseconds: total));
    WidgetsBinding.instance.addPostFrameCallback((_) async {
      await Future.delayed(const Duration(milliseconds: 400));
      if (!mounted) return;
      _c!.forward().whenComplete(() {
        if (mounted) setState(() => _done = true);
      });
    });
  }

  @override
  void dispose() {
    _c?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (_done) {
      return TweenAnimationBuilder<double>(
          tween: Tween(begin: 0.0, end: 1.0),
          duration: const Duration(milliseconds: 450),
          builder: (c, v, ch) => Opacity(opacity: v, child: ch),
          child: widget.child);
    }
    return Container(
        color: Colors.black,
        child: AnimatedBuilder(
            animation: _c!,
            builder: (c, _) => CustomPaint(
                size: Size.infinite,
                painter: _IntroPainter(_c!.value * total))));
  }
}

class _IntroPainter extends CustomPainter {
  final double ms;
  _IntroPainter(this.ms);

  static const _rayCols = [
    Color(0xFFE50914),
    Color(0xFFFF6A00),
    Color(0xFFFFB300),
    Color(0xFFE91E63),
    Color(0xFF8E24AA),
    Color(0xFF3949AB),
    Color(0xFF00ACC1),
  ];

  double _p(int start, int dur, [Curve cv = Curves.linear]) =>
      cv.transform(((ms - start) / dur).clamp(0.0, 1.0).toDouble());

  @override
  void paint(Canvas canvas, Size size) {
    final cx = size.width / 2, cy = size.height / 2;
    final H = math.min(size.height * 0.52, size.width * 0.3);
    final W = H * 0.78;
    final T = H * 0.21;
    final left = cx - W / 2, top = cy - H / 2 - H * 0.06;

    final zoom = 1.0 + 16.0 * _p(4300, 1000, Curves.easeInCubic);
    final fade = 1.0 - _p(4700, 650);
    final rays = _p(2300, 1900, Curves.easeOut);

    // arka isik halesi
    final halo = (0.15 + 0.5 * _p(1500, 1500, Curves.easeOut)) * fade;
    canvas.drawCircle(
        Offset(cx, cy),
        H * 1.4,
        Paint()
          ..shader = RadialGradient(colors: [
            Color.fromRGBO(229, 9, 20, halo * 0.55),
            const Color(0x00000000)
          ]).createShader(Rect.fromCircle(center: Offset(cx, cy), radius: H * 1.4)));

    // renkli isik cizgileri
    if (rays > 0) {
      final a = math.sin(math.pi * _p(2300, 2300)).clamp(0.0, 1.0) * fade;
      const n = 30;
      for (var i = 0; i < n; i++) {
        final k = (i / (n - 1)) * 2 - 1; // -1..1
        final seed = ((i * 7919) % 13) / 13.0;
        final x = cx + k * size.width * 0.55 * rays;
        final w = 3.0 + seed * 9.0;
        final h = size.height * (0.5 + 0.5 * seed) * (0.4 + 0.6 * rays);
        final col = _rayCols[i % _rayCols.length];
        final r = Rect.fromLTWH(x - w / 2, cy - h / 2, w, h);
        canvas.drawRect(
            r,
            Paint()
              ..blendMode = BlendMode.plus
              ..shader = LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    col.withOpacity(0),
                    col.withOpacity(0.85 * a * (1 - k.abs() * 0.5)),
                    col.withOpacity(0)
                  ]).createShader(r));
      }
    }

    canvas.save();
    canvas.translate(cx, cy);
    canvas.scale(zoom);
    canvas.translate(-cx, -cy);

    // E harfi: omurga ve 3 kol, serit serit
    final spine = _p(500, 800, Curves.easeOutCubic);
    final armW = [W, W * 0.86, W];
    final armY = [top, top + (H - T) / 2, top + H - T];
    final glow = (0.25 + 0.75 * _p(1700, 900, Curves.easeOut)) * fade;

    void bar(Rect r, double depth) {
      if (r.width <= 0 || r.height <= 0) return;
      // yumusak parlama
      canvas.drawRect(
          r.inflate(T * 0.35),
          Paint()
            ..color = Color.fromRGBO(229, 9, 20, 0.35 * glow)
            ..maskFilter = MaskFilter.blur(BlurStyle.normal, T * 0.5));
      canvas.drawRect(
          r,
          Paint()
            ..shader = LinearGradient(
                begin: Alignment.centerLeft,
                end: Alignment.centerRight,
                colors: [
                  Color.lerp(const Color(0xFF7A0710), const Color(0xFFB20710), depth)!
                      .withOpacity(fade),
                  const Color(0xFFE50914).withOpacity(fade),
                  const Color(0xFFFF3D3D).withOpacity(fade)
                ],
                stops: const [0, 0.55, 1]).createShader(r));
      // ust kenar isiltisi
      canvas.drawRect(
          Rect.fromLTWH(r.left, r.top, r.width, math.max(2, T * 0.08)),
          Paint()..color = Color.fromRGBO(255, 255, 255, 0.28 * fade));
    }

    bar(Rect.fromLTWH(left, top, T, H * spine), 0);
    for (var i = 0; i < 3; i++) {
      final p = _p(1000 + i * 220, 700, Curves.easeOutCubic);
      bar(Rect.fromLTWH(left + T * 0.98, armY[i], (armW[i] - T * 0.98) * p, T), 0.5 + i * 0.2);
    }

    // EMRETV yazisi
    final tp = _p(2900, 900, Curves.easeOut) * fade;
    if (tp > 0) {
      final fs = H * 0.2;
      final tx = TextPainter(
          text: TextSpan(
              text: 'EMRETV',
              style: TextStyle(
                  color: Colors.white.withOpacity(tp),
                  fontSize: fs,
                  fontWeight: FontWeight.w800,
                  letterSpacing: fs * 0.35,
                  shadows: [
                    Shadow(color: const Color(0xFFE50914).withOpacity(tp), blurRadius: fs * 0.7)
                  ])),
          textDirection: TextDirection.ltr)
        ..layout();
      tx.paint(canvas, Offset(cx - tx.width / 2 + fs * 0.17, top + H + H * 0.14 + (1 - tp) * 14));
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant _IntroPainter old) => old.ms != ms;
}
