import 'dart:convert';
import 'package:http/http.dart' as http;

enum Kind { live, movie, series }

class Item {
  final String id, name, icon, ext;
  final Kind kind;
  Item(this.id, this.name, this.icon, this.ext, this.kind);
  Map<String, dynamic> toJson() =>
      {'id': id, 'name': name, 'icon': icon, 'ext': ext, 'kind': kind.index};
  factory Item.fromJson(Map<String, dynamic> j) => Item(
      j['id'], j['name'], j['icon'], j['ext'], Kind.values[j['kind']]);
  String get key => '${kind.name}_$id';
}

class Category {
  final String id, name;
  Category(this.id, this.name);
}

class Xtream {
  final String server, user, pass;
  Xtream(String server, this.user, this.pass) : server = clean(server);

  static String clean(String s) {
    s = s.trim();
    if (!s.startsWith('http')) s = 'http://$s';
    final u = Uri.parse(s);
    return u.origin;
  }

  Future<dynamic> _get([Map<String, String> q = const {}]) async {
    final uri = Uri.parse('$server/player_api.php').replace(
        queryParameters: {'username': user, 'password': pass, ...q});
    final r = await http.get(uri).timeout(const Duration(seconds: 60));
    if (r.statusCode != 200) throw Exception('Sunucu hatası ${r.statusCode}');
    return jsonDecode(utf8.decode(r.bodyBytes, allowMalformed: true));
  }

  Future<void> login() async {
    final d = await _get();
    if (d is! Map || '${d['user_info']?['auth']}' != '1') {
      throw Exception('Kullanıcı adı veya şifre hatalı');
    }
  }

  Future<List<Category>> categories(Kind k) async {
    final a = ['get_live_categories', 'get_vod_categories',
        'get_series_categories'][k.index];
    final d = await _get({'action': a});
    if (d is! List) return [];
    return d
        .map((e) => Category('${e['category_id']}', '${e['category_name']}'))
        .toList();
  }

  Future<List<Item>> items(Kind k, String category) async {
    final a = ['get_live_streams', 'get_vod_streams', 'get_series'][k.index];
    final d = await _get({'action': a, 'category_id': category});
    if (d is! List) return [];
    return d
        .map((e) => Item(
            '${k == Kind.series ? e['series_id'] : e['stream_id']}',
            '${e['name'] ?? ''}',
            '${(k == Kind.series ? e['cover'] : e['stream_icon']) ?? ''}',
            '${e['container_extension'] ?? 'mp4'}',
            k))
        .toList();
  }

  /// Sezon numarası -> bölümler
  Future<Map<String, List<Item>>> episodes(String seriesId) async {
    final d = await _get({'action': 'get_series_info', 'series_id': seriesId});
    final raw = d is Map ? d['episodes'] : null;
    final seasons = <String, dynamic>{};
    if (raw is Map) {
      raw.forEach((k, v) => seasons['$k'] = v);
    } else if (raw is List) {
      for (var i = 0; i < raw.length; i++) {
        seasons['${i + 1}'] = raw[i];
      }
    }
    return seasons.map((s, list) => MapEntry(
        s,
        (list as List)
            .map((e) => Item('${e['id']}', '${e['title'] ?? 'Bölüm'}', '',
                '${e['container_extension'] ?? 'mp4'}', Kind.series))
            .toList()));
  }

  /// series türünde Item burada tek bir bölümdür.
  String url(Item i) {
    final u = Uri.encodeComponent(user), p = Uri.encodeComponent(pass);
    switch (i.kind) {
      case Kind.live:
        return '$server/live/$u/$p/${i.id}.ts';
      case Kind.movie:
        return '$server/movie/$u/$p/${i.id}.${i.ext}';
      case Kind.series:
        return '$server/series/$u/$p/${i.id}.${i.ext}';
    }
  }
}
