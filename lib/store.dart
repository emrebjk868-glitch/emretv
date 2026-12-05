import 'dart:convert';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'api.dart';

class Store {
  static const _secure = FlutterSecureStorage(
      aOptions: AndroidOptions(encryptedSharedPreferences: true));
  static late SharedPreferences prefs;

  static Future<Xtream?> account() async {
    try {
      final s = await _secure.read(key: 'account');
      if (s == null) return null;
      final j = jsonDecode(s);
      return Xtream(j['s'], j['u'], j['p']);
    } catch (_) {
      return null;
    }
  }

  static Future<void> save(Xtream x) => _secure.write(
      key: 'account',
      value: jsonEncode({'s': x.server, 'u': x.user, 'p': x.pass}));

  static Future<String?> tmdbKey() async {
    try {
      return await _secure.read(key: 'tmdb');
    } catch (_) {
      return null;
    }
  }

  static Future<void> saveTmdbKey(String k) =>
      _secure.write(key: 'tmdb', value: k);
  static Future<void> clearTmdbKey() => _secure.delete(key: 'tmdb');

  static Future<void> logout() async {
    await _secure.delete(key: 'account');
    await prefs.clear();
  }

  static List<Item> favorites() => (prefs.getStringList('fav') ?? [])
      .map((s) => Item.fromJson(jsonDecode(s)))
      .toList();

  static bool isFavorite(Item i) => favorites().any((f) => f.key == i.key);

  static Future<void> toggle(Item i) async {
    final l = favorites();
    final had = l.any((f) => f.key == i.key);
    l.removeWhere((f) => f.key == i.key);
    if (!had) l.add(i);
    await prefs.setStringList(
        'fav', l.map((f) => jsonEncode(f.toJson())).toList());
  }

  static int position(Item i) => prefs.getInt('pos_${i.key}') ?? 0;
  static void setPosition(Item i, int sec) {
    prefs.setInt('pos_${i.key}', sec);
    final l = recent()..removeWhere((r) => r.key == i.key);
    if (sec > 0) l.insert(0, i);
    prefs.setStringList(
        'recent', l.take(20).map((r) => jsonEncode(r.toJson())).toList());
  }

  static Future<void> removeRecent(Item i) async {
    final l = recent()..removeWhere((r) => r.key == i.key);
    await prefs.remove('pos_${i.key}');
    await prefs.setStringList(
        'recent', l.map((r) => jsonEncode(r.toJson())).toList());
  }

  static Future<void> clearRecent() async {
    for (final i in recent()) {
      await removeRecent(i);
    }
  }

  static List<Item> recent() => (prefs.getStringList('recent') ?? [])
      .map((s) => Item.fromJson(jsonDecode(s)))
      .toList();
}
