import 'dart:convert';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'api.dart';
import 'notify.dart';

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
    if (!had) Notifier.baseline(i);
  }

  static Future<void> moveFav(int a, int b) async {
    final l = favorites();
    if (a < 0 || a >= l.length) return;
    final it = l.removeAt(a);
    l.insert(b.clamp(0, l.length).toInt(), it);
    await prefs.setStringList(
        'fav', l.map((f) => jsonEncode(f.toJson())).toList());
  }

  static int position(Item i) => prefs.getInt('pos_${i.key}') ?? 0;
  static int duration(Item i) => prefs.getInt('dur_${i.key}') ?? 0;
  static void setPosition(Item i, int sec, [int dur = 0]) {
    if (dur > 0) prefs.setInt('dur_${i.key}', dur);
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

  static Set<String> hidden(Kind k) =>
      (prefs.getStringList('hid_${k.name}') ?? []).toSet();
  static Future<void> setHidden(Kind k, String id, bool h) async {
    final s = hidden(k);
    h ? s.add(id) : s.remove(id);
    await prefs.setStringList('hid_${k.name}', s.toList());
  }

  static String pin() => prefs.getString('pin') ?? '';
  static Future<void> setPin(String p) =>
      p.isEmpty ? prefs.remove('pin') : prefs.setString('pin', p);

  static Item? lastLive() {
    final s = prefs.getString('lastlive');
    if (s == null) return null;
    try {
      return Item.fromJson(jsonDecode(s));
    } catch (_) {
      return null;
    }
  }

  static Future<void> setLastLive(Item i) =>
      prefs.setString('lastlive', jsonEncode(i.toJson()));
}
