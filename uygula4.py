#!/usr/bin/env python3
# TV: "Dogrudan video cikisi" (deneysel) - Philips'in kendi goruntu isleme hattini kullanir
import os, shutil, sys
L = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/emretv/lib')
ok = True
def rd(n): return open(os.path.join(L, n), encoding='utf-8').read()
def wr(n, s):
    p = os.path.join(L, n); shutil.copy(p, p + '.yedek_tv4')
    open(p, 'w', encoding='utf-8').write(s)
def rep(s, a, b, m):
    global ok
    if a not in s:
        ok = False; print('HATA:', m); return s
    return s.replace(a, b, 1)

s = rd('player.dart')
s = rep(s, """  late final controller = VideoController(
    player,
    configuration: const VideoControllerConfiguration(
      enableHardwareAcceleration: true,
    ),
  );""", """  static bool get _emb =>
      UiX.tv && (Store.prefs.getBool('tv_embed') ?? false);
  late final controller = VideoController(
    player,
    configuration: VideoControllerConfiguration(
      enableHardwareAcceleration: true,
      vo: _emb ? 'mediacodec_embed' : null,
      hwdec: _emb ? 'mediacodec' : null,
    ),
  );""", 'controller')
s = rep(s, "  Future<void> _tunePlayerQuality() async {\n",
"""  Future<void> _tunePlayerQuality() async {
    if (_emb) {
      try {
        final dynamic p = player.platform;
        for (final kv in const [
          ['cache', 'yes'],
          ['demuxer-max-bytes', '160MiB'],
          ['demuxer-readahead-secs', '25'],
          ['network-timeout', '20'],
        ]) {
          try {
            await p.setProperty(kv[0], kv[1]);
          } catch (_) {}
        }
      } catch (_) {}
      return;
    }
""", 'tune')
wr('player.dart', s)

t = rd('tv_extra.dart')
t = rep(t, "          _tvBtn(context, 'Çıkış yap', Icons.logout_rounded, _logout,",
"""          _tvBtn(
              context,
              'Doğrudan video çıkışı: ${(Store.prefs.getBool('tv_embed') ?? false) ? 'Açık' : 'Kapalı'} (deneysel)',
              Icons.hd_rounded, () async {
            final v = !(Store.prefs.getBool('tv_embed') ?? false);
            await Store.prefs.setBool('tv_embed', v);
            if (mounted) setState(() {});
            say(v
                ? 'Açıldı. Yeni açtığın videoda geçerli. Bozulursa tekrar kapat.'
                : 'Kapatıldı.');
          }),
          _tvBtn(context, 'Çıkış yap', Icons.logout_rounded, _logout,""", 'settings')
wr('tv_extra.dart', t)
print('TAMAM' if ok else 'BAZI YAMALAR UYGULANAMADI')
