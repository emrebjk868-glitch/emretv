import 'package:flutter/material.dart';
import 'store.dart';
import 'tmdb.dart';

class DiscoverScreen extends StatefulWidget {
  const DiscoverScreen({super.key});
  @override
  State<DiscoverScreen> createState() => _DiscoverState();
}

class _DiscoverState extends State<DiscoverScreen> {
  String? key;
  bool ready = false;
  final ctrl = TextEditingController();
  late Future<List<List<TItem>>> data;

  @override
  void initState() {
    super.initState();
    init();
  }

  Future<void> init() async {
    key = await Store.tmdbKey();
    if (key != null) load();
    if (mounted) setState(() => ready = true);
  }

  void load() {
    final t = Tmdb(key!);
    data = Future.wait([t.nowPlaying(), t.popularMovies(), t.popularTv()]);
  }

  Future<void> save() async {
    final k = ctrl.text.trim();
    if (k.isEmpty) return;
    await Store.saveTmdbKey(k);
    ctrl.clear();
    key = k;
    load();
    if (mounted) setState(() {});
  }

  Future<void> reset() async {
    await Store.clearTmdbKey();
    key = null;
    if (mounted) setState(() {});
  }

  void detail(TItem t) => showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      builder: (_) => Padding(
          padding: const EdgeInsets.all(16),
          child: SingleChildScrollView(
              child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                Text(t.title,
                    style: const TextStyle(
                        fontSize: 20, fontWeight: FontWeight.bold)),
                const SizedBox(height: 4),
                Text(
                    [
                      if (t.year.isNotEmpty) t.year,
                      if (t.rating > 0) '★ ${t.rating.toStringAsFixed(1)}',
                      t.tv ? 'Dizi' : 'Film'
                    ].join(' • '),
                    style: const TextStyle(color: Colors.white60)),
                const SizedBox(height: 12),
                Text(t.overview.isEmpty ? 'Özet yok.' : t.overview),
              ]))));

  Widget card(TItem t) {
    const empty = ColoredBox(
        color: Color(0xFF1A1C24), child: Center(child: Icon(Icons.movie)));
    return InkWell(
        onTap: () => detail(t),
        child: SizedBox(
            width: 110,
            child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(
                      child: ClipRRect(
                          borderRadius: BorderRadius.circular(12),
                          child: SizedBox.expand(
                              child: t.posterUrl.isEmpty
                                  ? empty
                                  : Image.network(t.posterUrl,
                                      fit: BoxFit.cover,
                                      cacheWidth: 300,
                                      errorBuilder: (_, __, ___) => empty)))),
                  const SizedBox(height: 4),
                  Text(t.title,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(
                          fontSize: 12, fontWeight: FontWeight.w600)),
                  Text(
                      [
                        if (t.year.isNotEmpty) t.year,
                        if (t.rating > 0) '★ ${t.rating.toStringAsFixed(1)}'
                      ].join(' • '),
                      style: const TextStyle(
                          fontSize: 11, color: Colors.white54)),
                ])));
  }

  Widget row(String title, List<TItem> l) =>
      Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            child: Text(title,
                style: const TextStyle(
                    fontSize: 16, fontWeight: FontWeight.bold))),
        SizedBox(
            height: 220,
            child: ListView.separated(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 16),
                itemCount: l.length,
                separatorBuilder: (_, __) => const SizedBox(width: 10),
                itemBuilder: (_, i) => card(l[i]))),
      ]);

  @override
  Widget build(BuildContext context) {
    if (!ready) return const Center(child: CircularProgressIndicator());
    if (key == null) {
      return Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                const Text(
                    'Keşfet için TMDB API anahtarını gir (themoviedb.org > Ayarlar > API).',
                    textAlign: TextAlign.center),
                const SizedBox(height: 16),
                TextField(
                    controller: ctrl,
                    obscureText: true,
                    decoration: const InputDecoration(
                        border: OutlineInputBorder(),
                        labelText: 'TMDB API anahtarı')),
                const SizedBox(height: 12),
                FilledButton(onPressed: save, child: const Text('Kaydet')),
              ]));
    }
    return FutureBuilder<List<List<TItem>>>(
        future: data,
        builder: (_, s) {
          if (s.connectionState != ConnectionState.done) {
            return const Center(child: CircularProgressIndicator());
          }
          if (s.hasError) {
            return Center(
                child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                  Text('${s.error}'.replaceFirst('Exception: ', '')),
                  const SizedBox(height: 12),
                  FilledButton(
                      onPressed: () => setState(load),
                      child: const Text('Tekrar dene')),
                  TextButton(
                      onPressed: reset, child: const Text('Anahtarı sil')),
                ]));
          }
          final d = s.data!;
          return ListView(children: [
            row('Vizyondakiler', d[0]),
            row('Popüler Filmler', d[1]),
            row('Popüler Diziler', d[2]),
            Align(
                alignment: Alignment.centerRight,
                child: TextButton(
                    onPressed: reset,
                    child: const Text('API anahtarını değiştir'))),
          ]);
        });
  }
}
