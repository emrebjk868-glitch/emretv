import os,sys,shutil,time
L=os.path.expanduser(sys.argv[1] if len(sys.argv)>1 else '~/emretv/lib')
ts=time.strftime('%Y%m%d_%H%M%S')
def rd(n): return open(os.path.join(L,n),encoding='utf-8').read()
def wr(n,s):
    p=os.path.join(L,n); shutil.copy(p,p+'.yedek_canli2_'+ts)
    open(p,'w',encoding='utf-8').write(s)
def sub(s,a,b):
    assert s.count(a)==1,('bulunamadi/cok',a[:70],s.count(a))
    return s.replace(a,b)
p=rd('player.dart')
# 1) acilistan sonra mpv'ye senkron dokunan cagrilar uygulamayi kilitleyebilir: kaldir
p=sub(p,"      _startLiveDog();\n      _sdSoft();\n","      _startLiveDog();\n")
p=sub(p,"""        try {
          await (player.platform as dynamic).setProperty(
              'hwdec', _liveTry >= 2 ? 'no' : 'mediacodec-copy');
        } catch (_) {}
""","")
# 2) MPEG-2/MPEG-1 icin donanim cozucuyu bastan kapat (yazilim cozer), digerleri donanimda kalir
p=sub(p,"        final props = UiX.tv\n            ? const [\n                ['hwdec', 'mediacodec,mediacodec-copy'],\n","        final props = UiX.tv\n            ? const [\n                ['hwdec', 'mediacodec,mediacodec-copy'],\n                ['hwdec-codecs', 'h264,hevc,vp9,vp8,av1,mpeg4'],\n")
wr('player.dart',p)
print('TAMAM')
