import re, os, sys, shutil, time
f = os.path.expanduser('~/emretv/lib/player.dart')
s = open(f, encoding='utf-8').read()
rx = re.compile(r"\['hwdec',\s*'mediacodec,mediacodec-copy'\],\s*(?:\['scale',\s*'spline36'\],\s*)+\['cscale',\s*'spline36'\],\s*\['dscale',\s*'catmull_rom'\],\s*\['deband',\s*'yes'\],")
m = rx.findall(s)
n = len(rx.findall(s))
if n != 1:
    print('HATA: TV ayar blogu %d kez bulundu' % n); sys.exit(1)
s = rx.sub("['hwdec', 'mediacodec,mediacodec-copy'],\n                ['profile', 'fast'],\n                ['scale', 'spline36'],\n                ['cscale', 'bilinear'],\n                ['dscale', 'mitchell'],\n                ['deband', 'no'],", s, count=1)
s = s.replace("if (live) v[4] = 'catmull_rom';", "if (live) v[4] = 'bilinear';")
shutil.copy(f, f + '.bak_h' + time.strftime('%H%M%S'))
open(f, 'w', encoding='utf-8').write(s)
print('TAMAM: agir goruntu ayarlari geri alindi')
