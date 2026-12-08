import 'package:flutter/material.dart';

// Sinematik acilis: siyah ekran, kirmizi EMRETV yazisi yavasca belirir,
// isik cizgisi yazinin uzerinden gecer, kamera yaziya dalar ve uygulama acilir.
class SplashGate extends StatefulWidget {
  static bool shown = false;
  final Widget child;
  const SplashGate(this.child, {super.key});
  @override
  State<SplashGate> createState() => _SplashGateState();
}

class _SplashGateState extends State<SplashGate>
    with SingleTickerProviderStateMixin {
  static const int _total = 4800;
  static const Color _red = Color(0xFFE50914);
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
    WidgetsBinding.instance.addPostFrameCallback((_) async {
      await Future.delayed(const Duration(milliseconds: 600));
      if (!mounted) return;
      _c!.forward().whenComplete(() {
        if (mounted) setState(() => _gone = true);
      });
    });
  }

  @override
  void dispose() {
    _c?.dispose();
    super.dispose();
  }

  double _p(double ms, int start, int dur, [Curve cv = Curves.linear]) {
    final t = ((ms - start) / dur).clamp(0.0, 1.0).toDouble();
    return cv.transform(t);
  }

  Widget _overlay(BuildContext context) {
    final sz = MediaQuery.of(context).size;
    final fs = (sz.width * 0.16).clamp(48.0, 200.0).toDouble();
    final ms = _c!.value * _total;
    final appear = _p(ms, 300, 1100, Curves.easeOut);
    final drift = 0.86 + 0.14 * _p(ms, 300, 2400, Curves.easeOut);
    final sweep = _p(ms, 1600, 1100, Curves.easeInOut);
    final zoomT = _p(ms, 3500, 900, Curves.easeInCubic);
    final zoom = 1.0 + 9.0 * zoomT;
    final textOp = appear * (1.0 - _p(ms, 4000, 600));
    final bgOp = 1.0 - _p(ms, 4100, 650);
    final glow = 0.25 + 0.5 * _p(ms, 900, 1600, Curves.easeOut);
    return IgnorePointer(
        ignoring: bgOp < 0.5,
        child: Opacity(
            opacity: bgOp,
            child: Container(
                color: Colors.black,
                alignment: Alignment.center,
                child: Opacity(
                    opacity: textOp,
                    child: Transform.scale(
                        scale: drift * zoom,
                        child: ShaderMask(
                            blendMode: BlendMode.srcATop,
                            shaderCallback: (r) => LinearGradient(
                                  begin: Alignment(-1.6 + 3.2 * sweep, 0),
                                  end: Alignment(-0.9 + 3.2 * sweep, 0),
                                  colors: const [
                                    Color(0x00FFFFFF),
                                    Color(0xCCFFFFFF),
                                    Color(0x00FFFFFF)
                                  ],
                                ).createShader(r),
                            child: Text('EMRETV',
                                style: TextStyle(
                                    fontSize: fs,
                                    fontWeight: FontWeight.w900,
                                    letterSpacing: fs * 0.08,
                                    color: _red,
                                    decoration: TextDecoration.none,
                                    shadows: [
                                      Shadow(
                                          color: _red.withOpacity(glow),
                                          blurRadius: fs * 0.5)
                                    ]))))))));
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
