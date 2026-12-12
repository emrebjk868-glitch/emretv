import re, os, sys, shutil, time
R = os.path.expanduser('~/emretv')
d = os.path.join(R, 'lib', 'main_tv.dart')
y = os.path.join(R, '.github', 'workflows', 'build_tv.yml')
s = open(d, encoding='utf-8').read()
w = open(y, encoding='utf-8').read()
if 'SUBDL_KEY' in s or 'SUBDL_KEY' in w:
    print('ZATEN UYGULANMIS'); sys.exit(0)
a = re.compile(r"Store\.prefs\s*=\s*await\s*SharedPreferences\.getInstance\(\);")
if len(a.findall(s)) != 1:
    print('HATA: main_tv.dart icinde Store.prefs satiri %d kez' % len(a.findall(s))); sys.exit(1)
b = re.compile(r"^(\s*-\s*run:\s*flutter build apk --release -t lib/main_tv\.dart)[ \t]*$", re.M)
if len(b.findall(w)) != 1:
    print('HATA: workflow derleme satiri %d kez' % len(b.findall(w))); sys.exit(1)
seed = """Store.prefs = await SharedPreferences.getInstance();
  {
    const sk = String.fromEnvironment('SUBDL_KEY');
    const gk = String.fromEnvironment('GROQ_KEY');
    if (sk.isNotEmpty && (Store.prefs.getString('subdl_key') ?? '').isEmpty) {
      await Store.prefs.setString('subdl_key', sk);
    }
    if (gk.isNotEmpty && (Store.prefs.getString('groq_key') ?? '').isEmpty) {
      await Store.prefs.setString('groq_key', gk);
    }
  }"""
s2 = a.sub(lambda m: seed, s, count=1)
w2 = b.sub(lambda m: m.group(1) + " --dart-define=SUBDL_KEY=${{ secrets.SUBDL_KEY }} --dart-define=GROQ_KEY=${{ secrets.GROQ_KEY }}", w, count=1)
t = time.strftime('%H%M%S')
shutil.copy(d, d + '.bak_a' + t); shutil.copy(y, y + '.bak_a' + t)
open(d, 'w', encoding='utf-8').write(s2); open(y, 'w', encoding='utf-8').write(w2)
print('TAMAM: anahtarlar TV derlemesine baglandi')
