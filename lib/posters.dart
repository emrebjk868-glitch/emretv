import 'package:flutter/material.dart';
import 'api.dart';
import 'player.dart';
import 'store.dart';

Future<void> openItem(BuildContext c, Xtream x, Item i) {
  final w = i.kind == Kind.live
      ? PlayerScreen(x.url(i), i)
      : DetailScreen(x, i);
  return Navigator.push(c, MaterialPageRoute(builder: (_) => w));
}

class Poster extends StatelessWidget {
  final Item item;
  final VoidCallback onTap;
  const Poster(this.item, this.onTap, {super.key});
  @override
  Widget build(BuildContext context) {
    const empty = ColoredBox(
        color: Color(0xFF1A1C24), child: Center(child: Icon(Icons.movie)));
    return InkWell(
        onTap: onTap,
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Expanded(
              child: ClipRRect(
                  borderRadius: BorderRadius.circular(12),
                  child: SizedBox.expand(
                      child: item.icon.isEmpty
                          ? empty
                          : Image.network(item.icon,
                              fit: BoxFit.cover,
                              cacheWidth: 360,
                              errorBuilder: (_, __, ___) => empty)))),
          const SizedBox(height: 4),
          Text(item.name,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(fontSize: 12)),
        ]));
  }
}

class PosterGrid extends StatefulWidget {
  final Xtream x;
  final List<Item> items;
  const PosterGrid(this.x, this.items, {super.key});
  @override
  State<PosterGrid> createState() => _GridState();
}

class _GridState extends State<PosterGrid> {
  String q = '';
  @override
  Widget build(BuildContext context) {
    final l =
        widget.items.where((e) => e.name.toLowerCase().contains(q)).toList();
    return Column(children: [
      Padding(
          padding: const EdgeInsets.all(8),
          child: TextField(
              decoration: const InputDecoration(
                  hintText: 'Ara', prefixIcon: Icon(Icons.search)),
              onChanged: (v) => setState(() => q = v.toLowerCase()))),
      Expanded(
          child: GridView.builder(
              padding: const EdgeInsets.all(8),
              gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(
                  maxCrossAxisExtent: 140,
                  childAspectRatio: 0.6,
                  crossAxisSpacing: 8,
                  mainAxisSpacing: 12),
              itemCount: l.length,
              itemBuilder: (_, i) =>
                  Poster(l[i], () => openItem(context, widget.x, l[i])))),
    ]);
  }
}

class NewScreen extends StatefulWidget {
  final Xtream x;
  const NewScreen(this.x, {super.key});
  @override
  State<NewScreen> createState() => _NewState();
}

class _NewState extends State<NewScreen> {
  late Future<List<Item>> movies = widget.x.newest(Kind.movie);
  late Future<List<Item>> series = widget.x.newest(Kind.series);

  void refresh() => setState(() {
        movies = widget.x.newest(Kind.movie);
        series = widget.x.newest(Kind.series);
      });

  Widget strip(List<Item> l) => SizedBox(
      height: 210,
      child: ListView.builder(
          scrollDirection: Axis.horizontal,
          padding: const EdgeInsets.symmetric(horizontal: 8),
          itemCount: l.length,
          itemBuilder: (_, i) => Container(
              width: 128,
              padding: const EdgeInsets.symmetric(horizontal: 4),
              child: Poster(l[i], () async {
                await openItem(context, widget.x, l[i]);
                if (mounted) setState(() {});
              }))));

  Widget title(String t) => Padding(
      padding: const EdgeInsets.fromLTRB(12, 16, 12, 8),
      child: Text(t,
          style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)));

  Widget remote(Future<List<Item>> f) => FutureBuilder<List<Item>>(
      future: f,
      builder: (_, s) {
        if (s.connectionState != ConnectionState.done) {
          return const SizedBox(
              height: 210, child: Center(child: CircularProgressIndicator()));
        }
        if (s.hasError) {
          return const ListTile(title: Text('Yüklenemedi. Güncelle\'ye bas.'));
        }
        return strip(s.data!);
      });

  @override
  Widget build(BuildContext context) {
    final recent = Store.recent();
    return ListView(children: [
      Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12),
          child: FilledButton.icon(
              onPressed: refresh,
              icon: const Icon(Icons.refresh),
              label: const Text('Güncelle'))),
      if (recent.isNotEmpty) ...[title('İzlemeye devam et'), strip(recent)],
      title('Yeni eklenen filmler'),
      remote(movies),
      title('Yeni eklenen / güncellenen diziler'),
      remote(series),
      const SizedBox(height: 16),
    ]);
  }
}

class DetailScreen extends StatefulWidget {
  final Xtream x;
  final Item item;
  const DetailScreen(this.x, this.item, {super.key});
  @override
  State<DetailScreen> createState() => _DetailState();
}

class _DetailState extends State<DetailScreen> {
  bool get episode =>
      widget.item.kind == Kind.series && widget.item.added == -1;
  bool get series => widget.item.kind == Kind.series && !episode;
  late final Future<Map<String, String>> info = episode
      ? Future.value(<String, String>{})
      : widget.x.info(widget.item);
  late final Future<Map<String, List<Item>>> seasons =
      series ? widget.x.episodes(widget.item.id) : Future.value({});

  Future<void> play(Item i, {bool restart = false}) async {
    if (restart) Store.setPosition(i, 0);
    await Navigator.push(context,
        MaterialPageRoute(builder: (_) => PlayerScreen(widget.x.url(i), i)));
    if (mounted) setState(() {});
  }

  String time(int s) =>
      '${s ~/ 3600}:${'${s ~/ 60 % 60}'.padLeft(2, '0')}:${'${s % 60}'.padLeft(2, '0')}';

  @override
  Widget build(BuildContext context) {
    final i = widget.item;
    final pos = Store.position(i);
    final fav = Store.isFavorite(i);
    return Scaffold(
        appBar: AppBar(title: Text(i.name), actions: [
          if (!episode)
            IconButton(
                icon: Icon(fav ? Icons.star : Icons.star_border),
                onPressed: () async {
                  await Store.toggle(i);
                  if (mounted) setState(() {});
                })
        ]),
        body: ListView(padding: const EdgeInsets.all(16), children: [
          if (i.icon.isNotEmpty)
            Center(
                child: ClipRRect(
                    borderRadius: BorderRadius.circular(16),
                    child: Image.network(i.icon,
                        height: 320,
                        errorBuilder: (_, __, ___) => const SizedBox()))),
          const SizedBox(height: 16),
          if (!series) ...[
            FilledButton.icon(
                onPressed: () => play(i),
                icon: const Icon(Icons.play_arrow),
                label: Text(pos > 10 ? 'Devam et (${time(pos)})' : 'İzle')),
            if (pos > 10)
              TextButton(
                  onPressed: () => play(i, restart: true),
                  child: const Text('Baştan başlat')),
          ],
          FutureBuilder<Map<String, String>>(
              future: info,
              builder: (_, s) {
                final m = s.data ?? {};
                Widget row(String label, String key) =>
                    (m[key] ?? '').isEmpty
                        ? const SizedBox()
                        : Padding(
                            padding: const EdgeInsets.only(top: 10),
                            child: Text('$label${m[key]}'));
                return Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      row('⭐ ', 'rating'),
                      row('Tür: ', 'genre'),
                      row('', 'plot'),
                      row('Yönetmen: ', 'director'),
                      row('Oyuncular: ', 'cast'),
                    ]);
              }),
          if (series)
            FutureBuilder<Map<String, List<Item>>>(
                future: seasons,
                builder: (_, s) {
                  if (s.hasError) return const Text('Bölümler yüklenemedi');
                  if (!s.hasData) {
                    return const Center(child: CircularProgressIndicator());
                  }
                  return Column(children: [
                    for (final season in s.data!.entries)
                      ExpansionTile(
                          title: Text('Sezon ${season.key}'),
                          children: [
                            for (final e in season.value)
                              ListTile(
                                  title: Text(e.name),
                                  leading: const Icon(Icons.play_arrow),
                                  subtitle: Store.position(e) > 10
                                      ? Text(
                                          'Kaldığın yer: ${time(Store.position(e))}')
                                      : null,
                                  onTap: () => play(e))
                          ])
                  ]);
                }),
        ]));
  }
}
