import 'dart:math' as math;
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart' show rootBundle;

// Sinematik acilis: kirmizi-altin ok kenar kenar olusur, renkli isik cizgileri
// ekrana yayilir, EMRE TV yazisi belirir, kamera seride dalar, uygulama acilir.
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
  ui.Image? _ok, _yazi;

  Future<ui.Image> _load(String path) async {
    final data = await rootBundle.load(path);
    final codec = await ui.instantiateImageCodec(data.buffer.asUint8List());
    return (await codec.getNextFrame()).image;
  }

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
      try {
        _ok = await _load('assets/splash_ok.png');
        _yazi = await _load('assets/splash_yazi.png');
      } catch (e) {
        debugPrint('splash: $e');
      }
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
                painter: _IntroPainter(_c!.value * total, _ok, _yazi))));
  }
}

class _IntroPainter extends CustomPainter {
  final double ms;
  final ui.Image? ok, yazi;
  _IntroPainter(this.ms, this.ok, this.yazi);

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
    final aH = H * 1.12;
    final aW = aH * (ok == null ? 0.95 : ok!.width / ok!.height);
    final left = cx - aW / 2, top = cy - aH / 2 - H * 0.12;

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

    // kamera okun sol seridine dalar
    final px = left + aW * 0.14, py = top + aH * 0.5;
    canvas.save();
    canvas.translate(px + (cx - px) * _p(4300, 1000, Curves.easeInCubic),
        py + (cy - py) * _p(4300, 1000, Curves.easeInCubic));
    canvas.scale(zoom);
    canvas.translate(-px, -py);

    // ok: sol kenar, ust kenar, alt kenar sirayla olusur
    final glow = (0.25 + 0.75 * _p(1700, 900, Curves.easeOut)) * fade;
    final img = ok;
    if (img != null) {
      final dst = Rect.fromLTWH(left, top, aW, aH);
      final src = Rect.fromLTWH(0, 0, img.width.toDouble(), img.height.toDouble());
      Offset o(double x, double y) => Offset(left + aW * x, top + aH * y);
      final art = Paint()
        ..filterQuality = FilterQuality.high
        ..color = Color.fromRGBO(0, 0, 0, fade);

      void ciz() {
        canvas.drawImageRect(
            img,
            src,
            dst,
            Paint()
              ..colorFilter = ColorFilter.mode(
                  Color.fromRGBO(229, 9, 20, 0.7 * glow), BlendMode.srcIn)
              ..imageFilter = ui.ImageFilter.blur(
                  sigmaX: aH * 0.06, sigmaY: aH * 0.06, tileMode: TileMode.decal));
        canvas.drawImageRect(img, src, dst, art);
      }

      void kenar(List<Offset> alan, Rect acik) {
        if (acik.width <= 0 || acik.height <= 0) return;
        canvas.save();
        canvas.clipPath(Path()..addPolygon(alan, true));
        canvas.clipRect(acik);
        ciz();
        canvas.restore();
      }

      final sol = _p(500, 800, Curves.easeOutCubic);
      final ust = _p(1000, 700, Curves.easeOutCubic);
      final alt = _p(1220, 700, Curves.easeOutCubic);
      if (alt >= 1) {
        ciz();
      } else {
        final c = o(0.41, 0.47);
        final pad = aH * 0.2;
        kenar([c, o(-0.2, -0.2), o(-0.2, 1.2)],
            Rect.fromLTRB(left - pad, top - pad, left + aW, top - pad + (aH + 2 * pad) * sol));
        kenar([c, o(-0.2, -0.2), o(1.2, -0.2), o(1.2, 0.53), o(1.0, 0.53)],
            Rect.fromLTRB(left - pad, top - pad, left - pad + (aW + 2 * pad) * ust, top + aH));
        kenar([c, o(1.0, 0.53), o(1.2, 0.53), o(1.2, 1.2), o(-0.2, 1.2)],
            Rect.fromLTRB(left + aW + pad - (aW + 2 * pad) * alt, top, left + aW + pad, top + aH + pad));
      }
    }

    // altin EMRE TV yazisi
    final tp = _p(2900, 900, Curves.easeOut) * fade;
    final y = yazi;
    if (tp > 0 && y != null) {
      final tw = math.min(H * 2.1, size.width * 0.86);
      final th = tw * y.height / y.width;
      canvas.drawImageRect(
          y,
          Rect.fromLTWH(0, 0, y.width.toDouble(), y.height.toDouble()),
          Rect.fromLTWH(cx - tw / 2, top + aH + H * 0.08 + (1 - tp) * 14, tw, th),
          Paint()
            ..filterQuality = FilterQuality.high
            ..color = Color.fromRGBO(0, 0, 0, tp));
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant _IntroPainter old) => old.ms != ms;
}
