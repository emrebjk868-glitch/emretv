import 'dart:convert';
import 'package:http/http.dart' as http;

class TItem {
  final int id;
  final String title, poster, overview, date;
  final double rating;
  final bool tv;
  TItem(this.id, this.title, this.poster, this.overview, this.date,
      this.rating, this.tv);
  String get year => date.length >= 4 ? date.substring(0, 4) : '';
  String get posterUrl =>
      poster.isEmpty ? '' : 'https://image.tmdb.org/t/p/w342$poster';
}

class Tmdb {
  final String key;
  Tmdb(this.key);

  Future<List<TItem>> _list(String path, bool tv) async {
    final bearer = key.startsWith('eyJ');
    final uri = Uri.https('api.themoviedb.org', '/3/$path', {
      'language': 'tr-TR',
      'region': 'TR',
      if (!bearer) 'api_key': key,
    });
    final r = await http
        .get(uri, headers: bearer ? {'Authorization': 'Bearer $key'} : {})
        .timeout(const Duration(seconds: 15));
    if (r.statusCode == 401) throw Exception('API anahtarı geçersiz');
    if (r.statusCode != 200) throw Exception('TMDB hatası ${r.statusCode}');
    final j = jsonDecode(utf8.decode(r.bodyBytes));
    return (j['results'] as List).map((e) {
      return TItem(
          e['id'] as int,
          ((tv ? e['name'] : e['title']) ?? '').toString(),
          (e['poster_path'] ?? '').toString(),
          (e['overview'] ?? '').toString(),
          ((tv ? e['first_air_date'] : e['release_date']) ?? '').toString(),
          ((e['vote_average'] ?? 0) as num).toDouble(),
          tv);
    }).toList();
  }

  Future<List<TItem>> nowPlaying() => _list('movie/now_playing', false);
  Future<List<TItem>> popularMovies() => _list('movie/popular', false);
  Future<List<TItem>> popularTv() => _list('tv/popular', true);
}
