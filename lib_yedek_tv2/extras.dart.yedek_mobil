import 'package:flutter/material.dart';
import 'api.dart';
import 'store.dart';

class Refresh {
  static final tick = ValueNotifier<int>(0);
}

class Extras {
  static List<String> badges(Item i) {
    final n = i.name.toLowerCase();
    return [
      if (RegExp(r'\b(4k|uhd|2160p?)\b').hasMatch(n)) '4K',
      if (RegExp(r'\b(hdr|hdr10|dolby ?vision)\b').hasMatch(n)) 'HDR',
      if (RegExp(r'dublaj|\btr ?dub').hasMatch(n)) 'DUBLAJ',
    ];
  }

  static int year(Item i) {
    final m = RegExp(r'\b(19|20)\d{2}\b').firstMatch(i.name);
    return m == null ? 0 : int.parse(m.group(0)!);
  }

  static void setDuration(Item i, int sec) {
    if (sec > 0) Store.prefs.setInt('dur_${i.key}', sec);
  }

  static double progress(Item i) {
    final d = Store.prefs.getInt('dur_${i.key}') ?? 0;
    final p = Store.position(i);
    if (d <= 0 || p <= 10) return 0;
    return (p / d).clamp(0.0, 1.0).toDouble();
  }

  static Widget overlay(Item i) {
    final b = badges(i);
    final pr = progress(i);
    return Stack(children: [
      if (b.isNotEmpty)
        Positioned(
            bottom: pr > 0 ? 8 : 6,
            left: 6,
            child: Row(children: [
              for (final t in b)
                Container(
                    margin: const EdgeInsets.only(right: 3),
                    padding:
                        const EdgeInsets.symmetric(horizontal: 4, vertical: 1),
                    decoration: BoxDecoration(
                        color: Colors.black87,
                        borderRadius: BorderRadius.circular(4)),
                    child: Text(t,
                        style: const TextStyle(
                            fontSize: 9, fontWeight: FontWeight.w800)))
            ])),
      if (pr > 0)
        Positioned(
            left: 0,
            right: 0,
            bottom: 0,
            child: LinearProgressIndicator(
                value: pr,
                minHeight: 4,
                backgroundColor: Colors.black54,
                color: const Color(0xFFE53935))),
    ]);
  }

  static List<String> queries() => Store.prefs.getStringList('recent_q') ?? [];
  static void addQuery(String q) {
    q = q.trim();
    if (q.length < 2) return;
    final l = queries()..remove(q);
    l.insert(0, q);
    Store.prefs.setStringList('recent_q', l.take(10).toList());
  }

  static Widget recentBox(void Function(String) pick, VoidCallback cleared) {
    final l = queries();
    if (l.isEmpty) return const Center(child: Text('En az 2 harf yaz'));
    return ListView(padding: const EdgeInsets.all(12), children: [
      Row(children: [
        const Expanded(
            child: Text('Son aramalar',
                style: TextStyle(fontWeight: FontWeight.w700))),
        TextButton(
            onPressed: () {
              Store.prefs.remove('recent_q');
              cleared();
            },
            child: const Text('Temizle'))
      ]),
      Wrap(spacing: 8, children: [
        for (final s in l)
          ActionChip(avatar: const Icon(Icons.history, size: 16), label: Text(s), onPressed: () => pick(s))
      ])
    ]);
  }
}

class SplashGate extends StatefulWidget {
  final Widget child;
  const SplashGate(this.child, {super.key});
  @override
  State<SplashGate> createState() => _SplashState();
}

class _SplashState extends State<SplashGate> {
  bool done = false, gone = false;
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      Future.delayed(const Duration(milliseconds: 2300), () {
        if (mounted) setState(() => done = true);
      });
      Future.delayed(const Duration(milliseconds: 2900), () {
        if (mounted) setState(() => gone = true);
      });
    });
  }

  @override
  Widget build(BuildContext context) => Stack(children: [
        widget.child,
        if (!gone)
          Positioned.fill(
              child: IgnorePointer(
                  ignoring: done,
                  child: AnimatedOpacity(
                      opacity: done ? 0 : 1,
                      duration: const Duration(milliseconds: 550),
                      child: Container(
                          decoration: const BoxDecoration(
                              gradient: LinearGradient(
                                  begin: Alignment.topCenter,
                                  end: Alignment.bottomCenter,
                                  colors: [
                                Color(0xFF6A0D14),
                                Color(0xFF1A0507),
                                Colors.black
                              ])),
                          child: Center(
                              child: TweenAnimationBuilder<double>(
                                  tween: Tween(begin: 0.0, end: 1.0),
                                  duration: const Duration(milliseconds: 1500),
                                  curve: Curves.easeOutBack,
                                  builder: (_, v, c) => Opacity(
                                      opacity: v.clamp(0.0, 1.0).toDouble(),
                                      child: Transform.scale(
                                          scale: 0.6 + 0.4 * v, child: c)),
                                  child: Column(
                                      mainAxisSize: MainAxisSize.min,
                                      children: [
                                        Image.asset('assets/logo.png',
                                            width: 170,
                                            errorBuilder: (_, __, ___) =>
                                                const SizedBox()),
                                        const SizedBox(height: 18),
                                        const Text('EmreTV',
                                            style: TextStyle(
                                                fontSize: 30,
                                                fontWeight: FontWeight.w900,
                                                letterSpacing: 3,
                                                color: Colors.white,
                                                decoration:
                                                    TextDecoration.none)),
                                      ])))))))
      ]);
}
