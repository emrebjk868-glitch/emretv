import os,sys,shutil,time
L=os.path.expanduser(sys.argv[1] if len(sys.argv)>1 else '~/emretv/lib')
ts=time.strftime('%Y%m%d_%H%M%S')
def rd(n): return open(os.path.join(L,n),encoding='utf-8').read()
def wr(n,s):
    p=os.path.join(L,n); shutil.copy(p,p+'.yedek_canli_'+ts)
    open(p,'w',encoding='utf-8').write(s)
def sub(s,a,b):
    assert s.count(a)==1,('bulunamadi/cok',a[:70],s.count(a))
    return s.replace(a,b)
p=rd('player.dart')
# 1) SD (MPEG-2) kanal: donanim cozucu yerine yazilim (MTK MPEG2 cozucu takiliyor olabilir)
p=sub(p,"  int _resumeSec = 0;\n  Timer? _liveDog;\n","""  int _resumeSec = 0;
  Timer? _liveDog;
  int _liveTry = 0;

  // SD/MPEG-2 yayinda yazilim cozucu: 768x576 icin islemciye yuk degil
  Future<void> _sdSoft() async {
    for (var i = 0; i < 10 && !closed && mounted; i++) {
      await Future.delayed(const Duration(milliseconds: 1200));
      try {
        final f = '${await (player.platform as dynamic).getProperty('video-format')}'
            .toLowerCase();
        if (f.contains('mpeg2') || f.contains('mpeg1')) {
          await (player.platform as dynamic).setProperty('hwdec', 'no');
          return;
        }
        if (f.isNotEmpty && f != 'null') return;
      } catch (_) {}
    }
  }
""")
# 2) Takilirsa ayni cozucuyle degil, sirayla farkli yolla yeniden dene
p=sub(p,"""        say('Yayın yeniden bağlanıyor...');
        try {
          await player.open(Media(widget.url));
        } catch (_) {}""","""        say('Yayın yeniden bağlanıyor...');
        _liveTry++;
        try {
          await (player.platform as dynamic).setProperty(
              'hwdec', _liveTry >= 2 ? 'no' : 'mediacodec-copy');
        } catch (_) {}
        try {
          await player.open(Media(widget.url));
        } catch (_) {}""")
p=sub(p,"    if (live) _startLiveDog();\n","    if (live) {\n      _startLiveDog();\n      _sdSoft();\n    }\n")
wr('player.dart',p)
print('TAMAM')
