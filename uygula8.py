#!/usr/bin/env python3
# 1) hero alt kenari yumusak  2) canli yayin donarsa otomatik yeniden baglan
# 3) kaldigin yerden devam ederken "Jeneriyi gec" cikmasin
import os, re, shutil, sys
L = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/emretv/lib')
ok = True
def rd(n): return open(os.path.join(L, n), encoding='utf-8').read()
def wr(n, s):
    p = os.path.join(L, n); shutil.copy(p, p + '.yedek_tv8')
    open(p, 'w', encoding='utf-8').write(s)
def rep(s, a, b, m):
    global ok
    if a not in s:
        ok = False; print('HATA:', m); return s
    return s.replace(a, b, 1)

# --- hero ---
s = rd('main_tv.dart')
a = """                    DecoratedBox(
                        decoration: BoxDecoration(
                            gradient: LinearGradient(
                                begin: Alignment.topCenter,
                                end: Alignment.bottomCenter,
                                colors: [const Color(0x00000000), _bg],
                                stops: const [0.55, 1.0]))),
                  ]),
              Positioned(
                  left: _s(context, 40),
                  top: _s(context, 56),"""
b = """                  ])),
              Positioned(
                  left: _s(context, 40),
                  top: _s(context, 56),"""
s = rep(s, a, b, 'hero gradyan blogu (uygula5 uygulanmis olmali)')
s, n = re.subn(r"Stack\(fit: StackFit\.expand, children: \[(\s*)AnimatedSwitcher\(\s*duration: const Duration\(milliseconds: 500\),",
    "ShaderMask(\n                  blendMode: BlendMode.dstIn,\n                  shaderCallback: (r) => const LinearGradient(\n                      begin: Alignment.topCenter,\n                      end: Alignment.bottomCenter,\n                      colors: [Colors.white, Colors.white, Color(0x00FFFFFF)],\n                      stops: [0.0, 0.42, 1.0]).createShader(r),\n                  child: Stack(fit: StackFit.expand, children: [\\1AnimatedSwitcher(\n                        duration: const Duration(milliseconds: 300),",
    s, count=1)
if n != 1:
    ok = False; print('HATA: hero Stack/AnimatedSwitcher')
wr('main_tv.dart', s)

# --- player ---
p = rd('player.dart')
p = rep(p, "  Future<void> findIntro() async {",
        "  int _resumeSec = 0;\n  Timer? _liveDog;\n\n  void _startLiveDog() {\n    var lastPos = player.state.position;\n    var still = 0;\n    _liveDog = Timer.periodic(const Duration(seconds: 3), (t) async {\n      if (closed || !mounted) {\n        t.cancel();\n        return;\n      }\n      final st = player.state;\n      if (!st.playing && !st.buffering) {\n        still = 0;\n        lastPos = st.position;\n        return;\n      }\n      if (st.position == lastPos) {\n        still++;\n      } else {\n        still = 0;\n        lastPos = st.position;\n      }\n      if (still >= 4) {\n        still = 0;\n        say('Yayın yeniden bağlanıyor...');\n        try {\n          await player.open(Media(widget.url));\n        } catch (_) {}\n      }\n    });\n  }\n\n  Future<void> findIntro() async {", 'findIntro')
p = rep(p, """      final show = !introDone &&
          (info != null
              ? s >= info.startMs - 3000 && s < info.endMs - 1000
              : s < 180000);""", """      final resuming = _resumeSec > 10 && s < (_resumeSec - 5) * 1000;
      final show = !introDone &&
          !resuming &&
          (info != null
              ? s >= info.startMs - 3000 && s < info.endMs - 1000
              : (_resumeSec > 10 ? false : s < 180000));""", 'intro show')
p = rep(p, "    final saved = live ? 0 : Store.position(widget.item);\n",
        "    final saved = live ? 0 : Store.position(widget.item);\n    _resumeSec = saved;\n", 'saved')
p = rep(p, "    await player.open(Media(widget.url));\n    if (tvStart) {",
        "    if (live) {\n      try {\n        await (player.platform as dynamic).setProperty('stream-lavf-o',\n            'reconnect=1,reconnect_streamed=1,reconnect_on_network_error=1,reconnect_delay_max=5');\n      } catch (_) {}\n    }\n    await player.open(Media(widget.url));\n    if (live) _startLiveDog();\n    if (tvStart) {", 'open')
p = rep(p, "    HardwareKeyboard.instance.removeHandler(_tvKey);\n    sleepTimer?.cancel();",
        "    HardwareKeyboard.instance.removeHandler(_tvKey);\n    _liveDog?.cancel();\n    sleepTimer?.cancel();", 'dispose')
wr('player.dart', p)
print('TAMAM' if ok else 'BAZI YAMALAR UYGULANAMADI')
