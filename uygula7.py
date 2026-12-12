#!/usr/bin/env python3
# TV: lamba stili "Jeneriği geç", coklu hesap secici (Hesap ekle / sec / sil)
import os, re, shutil, sys
L = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/emretv/lib')
ok = True
def rd(n): return open(os.path.join(L, n), encoding='utf-8').read()
def wr(n, s):
    p = os.path.join(L, n); shutil.copy(p, p + '.yedek_tv7')
    open(p, 'w', encoding='utf-8').write(s)
def rep(s, a, b, m):
    global ok
    if a not in s:
        ok = False; print('HATA:', m); return s
    return s.replace(a, b, 1)

# 1) player: TV'de de lamba butonu
s = rd('player.dart')
s = rep(s, "child: UiX.mobile ? lampBtn(onPressed: () {", "child: lampBtn(onPressed: () {", 'intro lamp')
s, n = re.subn(r"\)\) : FilledButton\.icon\(.*?'Jeneriği geç \(OK\)'\)\)\),", ")))," , s, count=1, flags=re.S)
if n != 1:
    ok = False; print('HATA: intro FilledButton blogu')
wr('player.dart', s)

# 2) tv_login: hesap ekleme modu (bos form, otomatik giris yok)
t = rd('tv_login.dart')
t = rep(t, "class TvLogin extends StatefulWidget {\n  const TvLogin({super.key});",
        "class TvLogin extends StatefulWidget {\n  final bool addMode;\n  const TvLogin({super.key, this.addMode = false});", 'login ctor')
t = rep(t, "  Future<void> _prefill() async {\n",
        "  Future<void> _prefill() async {\n    if (widget.addMode) {\n      WidgetsBinding.instance.addPostFrameCallback((_) {\n        if (mounted) nodes[0].requestFocus();\n      });\n      return;\n    }\n", 'login prefill')
wr('tv_login.dart', t)

# 3) tv_welcome: hesap secici
w = rd('tv_welcome.dart')
w = rep(w, "() => _go(const TvLogin())),", "_accounts),", 'welcome buton')
w = rep(w, "  Widget _tile(BuildContext c, String u) =>", '''  Future<void> _accounts() async {
    while (mounted) {
      final list = await Store.accounts();
      if (!mounted) return;
      final cur = Store.accId(widget.x);
      final r = await showDialog<String>(
          context: context, builder: (_) => _TvAccDialog(list, cur));
      if (!mounted || r == null) return;
      if (r == 'add') {
        Navigator.of(context).push(
            MaterialPageRoute(builder: (_) => const TvLogin(addMode: true)));
        return;
      }
      if (r.startsWith('del:')) {
        final id = r.substring(4);
        final yes = await showDialog<bool>(
            context: context,
            builder: (d) => AlertDialog(
                    title: const Text('Hesabı sil'),
                    content: const Text(
                        'Bu hesap, favorileri ve izlemeye devam bilgisi silinsin mi?'),
                    actions: [
                      TextButton(
                          autofocus: true,
                          onPressed: () => Navigator.pop(d, false),
                          child: const Text('Vazgeç')),
                      TextButton(
                          onPressed: () => Navigator.pop(d, true),
                          child: const Text('Sil')),
                    ]));
        if (yes != true) continue;
        final nx = await Store.removeAccount(id);
        if (!mounted) return;
        if (nx == null) {
          _go(const TvLogin());
          return;
        }
        if (id == cur) {
          _go(TvWelcome(nx));
          return;
        }
        continue;
      }
      if (r == cur) return;
      final a = list.firstWhere((e) => '${e['id']}' == r);
      await Store.switchTo(r);
      if (!mounted) return;
      _go(TvHome(Xtream('${a['s']}', '${a['u']}', '${a['p']}')));
      return;
    }
  }

  Widget _tile(BuildContext c, String u) =>''', 'welcome _accounts')
w += '''

class _TvAccDialog extends StatelessWidget {
  final List<Map<String, dynamic>> list;
  final String cur;
  const _TvAccDialog(this.list, this.cur);

  Widget _row(BuildContext c, String label, IconData icon, bool f,
          {bool danger = false}) =>
      AnimatedContainer(
          duration: const Duration(milliseconds: 140),
          padding: EdgeInsets.symmetric(
              horizontal: _s(c, 18), vertical: _s(c, 12)),
          decoration: BoxDecoration(
              gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: f
                      ? const [Color(0xF03A0A10), Color(0xF0B0121E)]
                      : const [Color(0xE02A0508), Color(0xE06A0912)]),
              borderRadius: BorderRadius.circular(28),
              border: Border.all(
                  color: f
                      ? const Color(0xFFFF5A4D)
                      : danger
                          ? const Color(0x66FF3B30)
                          : Colors.white24,
                  width: f ? 2.5 : 1.5)),
          child: Row(mainAxisSize: MainAxisSize.min, children: [
            Icon(icon, size: _s(c, 20), color: Colors.white),
            SizedBox(width: _s(c, 10)),
            Flexible(
                child: Text(label,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                        color: Colors.white,
                        fontSize: _s(c, 17),
                        fontWeight: FontWeight.w700))),
          ]));

  @override
  Widget build(BuildContext context) => Dialog(
      backgroundColor: const Color(0xFF121214),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
      child: SizedBox(
          width: _s(context, 640),
          child: Padding(
              padding: EdgeInsets.all(_s(context, 24)),
              child: SingleChildScrollView(
                  child: Column(
                      mainAxisSize: MainAxisSize.min,
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                    Text('Hesaplar',
                        style: TextStyle(
                            color: Colors.white,
                            fontSize: _s(context, 26),
                            fontWeight: FontWeight.w800)),
                    SizedBox(height: _s(context, 14)),
                    for (final a in list)
                      Padding(
                          padding: EdgeInsets.only(bottom: _s(context, 10)),
                          child: Row(children: [
                            Expanded(
                                child: TvTile(
                                    autofocus: '${a['id']}' == cur,
                                    scale: 1.03,
                                    onTap: () =>
                                        Navigator.pop(context, '${a['id']}'),
                                    builder: (c, f) => _row(
                                        c,
                                        '${'${a['id']}' == cur ? '● ' : ''}${a['u']}  ·  ${Uri.tryParse('${a['s']}')?.host ?? a['s']}',
                                        Icons.person_rounded,
                                        f))),
                            SizedBox(width: _s(context, 10)),
                            TvTile(
                                scale: 1.05,
                                onTap: () =>
                                    Navigator.pop(context, 'del:${a['id']}'),
                                builder: (c, f) => _row(c, 'Sil',
                                    Icons.delete_outline_rounded, f,
                                    danger: true)),
                          ])),
                    SizedBox(height: _s(context, 6)),
                    Row(children: [
                      TvTile(
                          scale: 1.05,
                          onTap: () => Navigator.pop(context, 'add'),
                          builder: (c, f) =>
                              _row(c, 'Hesap ekle', Icons.add_rounded, f)),
                      SizedBox(width: _s(context, 12)),
                      TvTile(
                          scale: 1.05,
                          onTap: () => Navigator.pop(context),
                          builder: (c, f) =>
                              _row(c, 'Kapat', Icons.close_rounded, f)),
                    ]),
                  ])))));
}
'''
wr('tv_welcome.dart', w)
print('TAMAM' if ok else 'BAZI YAMALAR UYGULANAMADI')
