import re, os, sys, shutil, time
f = os.path.expanduser('~/emretv/lib/subs.dart')
s = open(f, encoding='utf-8').read()
if 'noTmdb' in s:
    print('ZATEN UYGULANMIS'); sys.exit(0)
def pat(old):
    return re.compile(r'\s+'.join(re.escape(t) for t in old.split()))
def rep(old, new):
    global s
    m = list(pat(old).finditer(s))
    if len(m) != 1:
        print('HATA: %d eslesme: %s' % (len(m), old.strip()[:60])); sys.exit(1)
    s = s[:m[0].start()] + new + s[m[0].end():]
rep("final tk = await Store.tmdbKey(); if (tk == null) return null;",
    "final tk = await Store.tmdbKey();\n    final noTmdb = tk == null || tk.isEmpty;")
rep("for (var i = 0; i < 3 && r == null; i++) {", "for (var i = 0; !noTmdb && i < 3 && r == null; i++) {")
rep("r = await Tmdb(tk).search(nm);", "r = await Tmdb(tk!).search(nm);")
rep("if (r == null) { dbg = 'TMDB baglanti hatasi';", "if (!noTmdb && r == null) { dbg = 'TMDB baglanti hatasi';")
rep("final c = r.where((e) => e.tv == tv).toList(); if (c.isEmpty) {",
    "final c = noTmdb ? [] : r.where((e) => e.tv == tv).toList(); if (!noTmdb && c.isEmpty) {")
rep("'tmdb_id': '${c.first.id}',", "if (noTmdb) 'film_name': nm else 'tmdb_id': '${c.first.id}',")
rep("tmdb ${c.first.id}", "tmdb ${noTmdb ? '-' : c.first.id}")
shutil.copy(f, f + '.bak_al' + time.strftime('%H%M%S'))
open(f, 'w', encoding='utf-8').write(s)
print('TAMAM: altyazi aramasi TMDB anahtari olmadan da calisir')
