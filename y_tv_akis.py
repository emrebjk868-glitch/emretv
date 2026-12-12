import os,sys,shutil,time
L=os.path.expanduser(sys.argv[1] if len(sys.argv)>1 else '~/emretv/lib')
ts=time.strftime('%Y%m%d_%H%M%S')
def rd(n): return open(os.path.join(L,n),encoding='utf-8').read()
def wr(n,s):
    p=os.path.join(L,n); shutil.copy(p,p+'.yedek_akis_'+ts)
    open(p,'w',encoding='utf-8').write(s)
def sub(s,a,b):
    assert s.count(a)==1,('bulunamadi/cok',a[:70],s.count(a))
    return s.replace(a,b)
# 1) Item.title / Item.score: her cagrida split+RegExp yerine bir kez hesapla
a=rd('api.dart')
a=sub(a,"  String get title {\n    final first = name.split('|').first.trim();\n    return first.length > 3 ? first : name;\n  }",
"  static final Expando<String> _tc = Expando<String>();\n  static final Expando<double> _sc = Expando<double>();\n  static final RegExp _scRe = RegExp(r'^\\d{1,2}([.,]\\d)?$');\n  String get title => _tc[this] ??= _title0();\n  String _title0() {\n    final first = name.split('|').first.trim();\n    return first.length > 3 ? first : name;\n  }")
a=sub(a,"  double get score {","  double get score => _sc[this] ??= _score0();\n\n  double _score0() {")
a=sub(a,"if (RegExp(r'^\\d{1,2}([.,]\\d)?$').hasMatch(t)) {","if (_scRe.hasMatch(t)) {")
wr('api.dart',a)
# 2) Extras.year: RegExp bir kez, sonuc onbellekte
e=rd('extras.dart')
e=sub(e,"  static int year(Item i) {\n    final m = RegExp(r'\\b(19|20)\\d{2}\\b').firstMatch(i.name);\n    return m == null ? 0 : int.parse(m.group(0)!);\n  }",
"  static final RegExp _reYear = RegExp(r'\\b(19|20)\\d{2}\\b');\n  static final Expando<int> _yc = Expando<int>();\n  static int year(Item i) => _yc[i] ??= _year0(i);\n  static int _year0(Item i) {\n    final m = _reYear.firstMatch(i.name);\n    return m == null ? 0 : int.parse(m.group(0)!);\n  }")
wr('extras.dart',e)
# 3) TV ana ekran: siralama/karistirma her cizimde degil, bir kez
m=rd('main_tv.dart')
m=sub(m,"  /// Guncelle: tum listeleri sunucudan yeniden cek\n  void reload() {\n    _live = null;","  List<Item>? _top, _nm, _ns;\n  List<Item> topM(List<Item> l) => _top ??= Xtream.topOf(l);\n  List<Item> newM(List<Item> l) => _nm ??= Xtream.newestOf(l);\n  List<Item> newS(List<Item> l) => _ns ??= Xtream.newestOf(l);\n\n  /// Guncelle: tum listeleri sunucudan yeniden cek\n  void reload() {\n    _top = _nm = _ns = null;\n    _live = null;")
m=sub(m,"final top = Xtream.topOf(movies);","final top = d.topM(movies);")
m=sub(m,"final newMovies = Xtream.newestOf(movies);","final newMovies = d.newM(movies);")
m=sub(m,"final newSeries = Xtream.newestOf(series);","final newSeries = d.newS(series);")
wr('main_tv.dart',m)
print('TAMAM')
