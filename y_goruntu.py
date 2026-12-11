import re, os, sys, shutil, time
f = os.path.expanduser('~/emretv/lib/player.dart')
s = open(f, encoding='utf-8').read()
def pat(old):
    return re.compile(r'\s+'.join(re.escape(t) for t in old.split()))
def rep(old, new):
    global s
    m = list(pat(old).finditer(s))
    if len(m) != 1:
        print('HATA: %d eslesme: %s' % (len(m), old.strip()[:50])); sys.exit(1)
    s = s[:m[0].start()] + new + s[m[0].end():]
rep("['profile', 'fast'],\n ['scale', 'spline36'],", "['scale', 'spline36'],")
rep("['cscale', 'bilinear'],", "['cscale', 'spline36'],")
rep("['dscale', 'mitchell'],\n ['deband', 'no'],", "['dscale', 'catmull_rom'],\n ['deband', 'yes'],")
rep("if (live) v[4] = 'bilinear';", "if (live) v[4] = 'catmull_rom';")
shutil.copy(f, f + '.bak_g' + time.strftime('%H%M%S'))
open(f, 'w', encoding='utf-8').write(s)
print('TAMAM: goruntu yamasi uygulandi')
