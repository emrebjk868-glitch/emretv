part of 'main_tv.dart';

// TV giris ekrani: klavyedeki tik tusu sonraki alana gecer
class TvLogin extends StatefulWidget {
  const TvLogin({super.key});
  @override
  State<TvLogin> createState() => _TvLoginState();
}

class _TvLoginState extends State<TvLogin> {
  final s = TextEditingController(),
      u = TextEditingController(),
      p = TextEditingController();
  bool busy = false;

  @override
  void dispose() {
    s.dispose();
    u.dispose();
    p.dispose();
    super.dispose();
  }

  Future<void> submit() async {
    if (busy) return;
    setState(() => busy = true);
    try {
      final x = Xtream(s.text, u.text.trim(), p.text.trim());
      await x.login();
      await Store.save(x);
      if (!mounted) return;
      Navigator.pushAndRemoveUntil(
          context, MaterialPageRoute(builder: (_) => TvHome(x)), (r) => false);
    } catch (e) {
      if (!mounted) return;
      final m = '$e'.contains('hatalı')
          ? 'Kullanıcı adı veya şifre hatalı'
          : 'Bağlanılamadı. Linki ve interneti kontrol et.';
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(m)));
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Widget field(TextEditingController c, String label,
          {bool hide = false, bool last = false}) =>
      Padding(
          padding: EdgeInsets.only(bottom: _s(context, 16)),
          child: TextField(
              controller: c,
              obscureText: hide,
              autocorrect: false,
              enableSuggestions: false,
              textInputAction:
                  last ? TextInputAction.done : TextInputAction.next,
              onSubmitted: (_) {
                if (last) submit();
              },
              style: TextStyle(fontSize: _s(context, 22)),
              decoration: InputDecoration(
                  labelText: label, border: const OutlineInputBorder())));

  @override
  Widget build(BuildContext context) => Scaffold(
      body: Center(
          child: SizedBox(
              width: _s(context, 640),
              child: SingleChildScrollView(
                  child: Column(mainAxisSize: MainAxisSize.min, children: [
                Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                  Text('Emre',
                      style: TextStyle(
                          color: Colors.white,
                          fontSize: _s(context, 44),
                          fontWeight: FontWeight.w800)),
                  Text('TV',
                      style: TextStyle(
                          color: _red,
                          fontSize: _s(context, 44),
                          fontWeight: FontWeight.w800)),
                ]),
                SizedBox(height: _s(context, 28)),
                field(s, 'Sunucu linki (http://...:port)'),
                field(u, 'Kullanıcı adı'),
                field(p, 'Şifre', hide: true, last: true),
                SizedBox(height: _s(context, 8)),
                TvTile(
                    onTap: submit,
                    builder: (c, f) => Container(
                        width: double.infinity,
                        alignment: Alignment.center,
                        padding: EdgeInsets.symmetric(vertical: _s(c, 14)),
                        decoration: BoxDecoration(
                            color: f ? Colors.white : _red,
                            borderRadius: BorderRadius.circular(12)),
                        child: Text(busy ? 'Bağlanıyor...' : 'Giriş yap',
                            style: TextStyle(
                                color: f ? Colors.black : Colors.white,
                                fontSize: _s(c, 20),
                                fontWeight: FontWeight.w700)))),
              ])))));
}
