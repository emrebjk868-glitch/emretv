import re, os, sys, shutil, time
H = os.path.expanduser('~/emretv/lib/')
def patch(name, pairs):
    f = H + name
    s = open(f, encoding='utf-8').read()
    n = 0
    for old, new in pairs:
        c = s.count(old)
        if c == 1:
            s = s.replace(old, new); n += 1
        elif c == 0 and s.count(new) == 1:
            pass
        else:
            print('HATA %s: %d eslesme: %s' % (name, c, old)); sys.exit(1)
    if n:
        shutil.copy(f, f + '.yedek_emb' + time.strftime('%H%M%S'))
        open(f, 'w', encoding='utf-8').write(s)
    return n
a = patch('player.dart', [
    ("getBool('tv_embed_live') ?? false", "getBool('tv_embed_live') ?? true"),
    ("getBool('tv_embed') ?? false", "getBool('tv_embed') ?? true")])
b = patch('tv_live.dart', [
    ("getBool('tv_embed_live') ?? false", "getBool('tv_embed_live') ?? true")])
print('TAMAM: TV varsayilan oynatici = mediacodec_embed' if a + b else 'ZATEN UYGULANMIS')
