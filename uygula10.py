#!/usr/bin/env python3
# TV: kare hizi eslestirme (24p/25p/50p), ses aktarimi (Dolby/DTS) secenegi, Ekran hizlari bilgisi
import os, shutil, sys
R = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/emretv')
L = os.path.join(R, 'lib')
ok = True
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s):
    shutil.copy(p, p + '.yedek_tv10')
    open(p, 'w', encoding='utf-8').write(s)
def rep(s, a, b, m):
    global ok
    if a not in s:
        ok = False; print('HATA:', m); return s
    return s.replace(a, b, 1)

# 1) Android tarafi: sadece TV build'inde MainActivity
KT = r'''package PKG

import android.annotation.SuppressLint
import android.os.Build
import android.view.Display
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

@SuppressLint("NewApi")
class MainActivity : FlutterActivity() {
    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "emretv/display")
            .setMethodCallHandler { call, result ->
                when (call.method) {
                    "match" -> {
                        val fps = (call.arguments as? Number)?.toDouble() ?: 0.0
                        result.success(matchRate(fps))
                    }
                    "reset" -> {
                        setMode(0)
                        result.success(true)
                    }
                    "info" -> result.success(modesInfo())
                    else -> result.notImplemented()
                }
            }
    }

    @Suppress("DEPRECATION")
    private fun disp(): Display? {
        return if (Build.VERSION.SDK_INT >= 30) display else windowManager.defaultDisplay
    }

    private fun setMode(id: Int) {
        runOnUiThread {
            try {
                val lp = window.attributes
                lp.preferredDisplayModeId = id
                window.attributes = lp
            } catch (e: Exception) {
            }
        }
    }

    private fun matchRate(fps: Double): String {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M || fps < 10.0) return "yok"
        val d = disp() ?: return "yok"
        val cur = d.mode
        var best: Display.Mode? = null
        var bestErr = 1e9
        for (m in d.supportedModes) {
            if (m.physicalWidth != cur.physicalWidth || m.physicalHeight != cur.physicalHeight) continue
            for (k in 1..4) {
                val err = Math.abs(m.refreshRate.toDouble() - fps * k)
                if (err < bestErr - 0.001) {
                    bestErr = err
                    best = m
                }
            }
        }
        val b = best ?: return "yok"
        if (bestErr > 0.25) return "uygun mod yok"
        if (b.modeId != cur.modeId) setMode(b.modeId)
        return String.format(java.util.Locale.US, "%.3f", b.refreshRate)
    }

    private fun modesInfo(): String {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return "desteklenmiyor"
        val d = disp() ?: return "bilgi yok"
        val cur = d.mode
        val l = d.supportedModes
            .filter { it.physicalWidth == cur.physicalWidth && it.physicalHeight == cur.physicalHeight }
            .map { String.format(java.util.Locale.US, "%.2f", it.refreshRate) }
            .distinct()
        return "Su an " + String.format(java.util.Locale.US, "%.2f", cur.refreshRate) + " Hz. Modlar: " + l.joinToString(", ")
    }
}
'''
pa = os.path.join(R, 'tools', 'patch_android.py')
s = rd(pa)
if 'TV_DISPLAY_YAMA' not in s:
    s += "\n\n# TV_DISPLAY_YAMA: kare hizi eslestirme icin TV MainActivity\nTV_KT = r'''" + KT + "'''\nif _os2.environ.get('TV') == '1':\n    for _k in _pl2.Path('android/app/src/main').rglob('MainActivity.*'):\n        if _k.suffix == '.kt':\n            _pk = _re.search(r'package\\s+([\\w.]+)', _k.read_text())\n            if _pk:\n                _k.write_text(TV_KT.replace('PKG', _pk.group(1)))\n                print('TV MainActivity ok', _k)\n"
    wr(pa, s)

# 2) player.dart
p = rd(os.path.join(L, 'player.dart'))
p = rep(p, "  int _resumeSec = 0;\n  Timer? _liveDog;\n",
"""  int _resumeSec = 0;
  Timer? _liveDog;
  static const _dispCh = MethodChannel('emretv/display');

  Future<void> _matchRate() async {
    if (!UiX.tv || live) return;
    if (!(Store.prefs.getBool('tv_afr') ?? true)) return;
    try {
      for (var i = 0; i < 24; i++) {
        if (closed) return;
        final v =
            await (player.platform as dynamic).getProperty('container-fps');
        final fps = double.tryParse('$v') ?? 0;
        if (fps > 10) {
          await _dispCh.invokeMethod('match', fps);
          return;
        }
        await Future.delayed(const Duration(milliseconds: 500));
      }
    } catch (_) {}
  }
""", 'player alanlar')
p = rep(p, "    if (live) _startLiveDog();\n", "    if (live) _startLiveDog();\n    if (!live) _matchRate();\n", 'player match cagrisi')
p = rep(p, "    if (live) {\n      try {\n        await (player.platform as dynamic).setProperty('stream-lavf-o',",
"""    if (UiX.tv && (Store.prefs.getBool('tv_pass') ?? false)) {
      try {
        final dynamic pl = player.platform;
        await pl.setProperty('ao', 'audiotrack,opensles');
        await pl.setProperty('audio-spdif', 'ac3,eac3,dts,dts-hd,truehd');
      } catch (_) {}
    }
    if (live) {
      try {
        await (player.platform as dynamic).setProperty('stream-lavf-o',""", 'player ses')
p = rep(p, "    _liveDog?.cancel();\n",
"    _liveDog?.cancel();\n    if (UiX.tv) {\n      try {\n        _dispCh.invokeMethod('reset').catchError((_) {});\n      } catch (_) {}\n    }\n", 'player dispose')
wr(os.path.join(L, 'player.dart'), p)

# 3) Ayarlar dugmeleri
t = rd(os.path.join(L, 'tv_extra.dart'))
t = rep(t, "          _tvBtn(context, 'Çıkış yap', Icons.logout_rounded, _logout,",
"""          _tvBtn(
              context,
              'Kare hızı eşleştirme: ${(Store.prefs.getBool('tv_afr') ?? true) ? 'Açık' : 'Kapalı'}',
              Icons.speed_rounded, () async {
            final v = !(Store.prefs.getBool('tv_afr') ?? true);
            await Store.prefs.setBool('tv_afr', v);
            if (mounted) setState(() {});
            say(v
                ? 'Açıldı. Film başlarken TV ekran hızını filme uydurur.'
                : 'Kapatıldı.');
          }),
          _tvBtn(
              context,
              'Ses aktarımı (Dolby/DTS): ${(Store.prefs.getBool('tv_pass') ?? false) ? 'Açık' : 'Kapalı'}',
              Icons.surround_sound_rounded, () async {
            final v = !(Store.prefs.getBool('tv_pass') ?? false);
            await Store.prefs.setBool('tv_pass', v);
            if (mounted) setState(() {});
            say(v
                ? 'Açıldı. Ses HDMI ARC/optik ile gidiyorsa çalışır, Bluetooth/AUX ile sessiz kalır. Sessiz kalırsa kapat.'
                : 'Kapatıldı.');
          }),
          _tvBtn(context, 'Ekran hızlarını göster', Icons.monitor_rounded,
              () async {
            try {
              final r = await const MethodChannel('emretv/display')
                  .invokeMethod('info');
              say('$r');
            } catch (_) {
              say('Bilgi alınamadı');
            }
          }),
          _tvBtn(context, 'Çıkış yap', Icons.logout_rounded, _logout,""", 'ayarlar')
wr(os.path.join(L, 'tv_extra.dart'), t)
print('TAMAM' if ok else 'BAZI YAMALAR UYGULANAMADI')
