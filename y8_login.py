p = "lib/tv_login.dart"
c = open(p).read()
old = """  Future<void> _prefill() async {
    final acc = await Store.account();
    if (!mounted || acc == null) return;
    if (s.text.isEmpty) s.text = acc.server;
    if (u.text.isEmpty) u.text = acc.user;
    if (p.text.isEmpty) p.text = acc.pass;
  }"""
new = """  Future<void> _prefill() async {
    final acc = await Store.account();
    if (!mounted) return;
    if (s.text.isEmpty) s.text = (acc?.server.isNotEmpty == true) ? acc!.server : 'http://uyducutr.xyz:8080';
    if (u.text.isEmpty) u.text = (acc?.user.isNotEmpty == true) ? acc!.user : 'zumramihran';
    if (p.text.isEmpty) p.text = (acc?.pass.isNotEmpty == true) ? acc!.pass : 'vTTEGgNGCu';
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted && !busy) submit();
    });
  }"""
if old in c:
  c = c.replace(old, new, 1)
open(p, "w").write(c)
print("Y8_LOGIN_OK")
