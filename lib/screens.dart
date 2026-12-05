import 'package:flutter/material.dart';
import 'api.dart';
import 'discover.dart';
import 'posters.dart';
import 'store.dart';

void go(BuildContext c, Widget w) =>
    Navigator.push(c, MaterialPageRoute(builder: (_) => w));

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});
  @override
  State<LoginScreen> createState() => _LoginState();
}

class _LoginState extends State<LoginScreen> {
  final s = TextEditingController(),
      u = TextEditingController(),
      p = TextEditingController();
  bool busy = false;

  Future<void> submit() async {
    setState(() => busy = true);
    try {
      final x = Xtream(s.text, u.text.trim(), p.text.trim());
      await x.login();
      await Store.save(x);
      if (!mounted) return;
      Navigator.pushReplacement(
          context, MaterialPageRoute(builder: (_) => HomeScreen(x)));
    } catch (e) {
      if (!mounted) return;
      // Hata metninde adres/şifre görünmesin
      final m = '$e'.contains('hatalı') ? 'Kullanıcı adı veya şifre hatalı'
          : 'Bağlanılamadı. Linki ve interneti kontrol et.';
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(m)));
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Widget field(TextEditingController c, String label, [bool hide = false]) =>
      Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: TextField(
              controller: c,
              obscureText: hide,
              autocorrect: false,
              enableSuggestions: false,
              decoration: InputDecoration(
                  labelText: label, border: const OutlineInputBorder())));

  @override
  Widget build(BuildContext context) => Scaffold(
      body: Center(
          child: SingleChildScrollView(
              padding: const EdgeInsets.all(24),
              child: Column(children: [
                const Text('EmreTV',
                    style:
                        TextStyle(fontSize: 36, fontWeight: FontWeight.bold)),
                const SizedBox(height: 24),
                field(s, 'Sunucu linki (http://...:port)'),
                field(u, 'Kullanıcı adı'),
                field(p, 'Şifre', true),
                FilledButton(
                    onPressed: busy ? null : submit,
                    child: Text(busy ? 'Bağlanıyor...' : 'Giriş yap')),
              ]))));
}

class HomeScreen extends StatefulWidget {
  final Xtream x;
  const HomeScreen(this.x, {super.key});
  @override
  State<HomeScreen> createState() => _HomeState();
}

class _HomeState extends State<HomeScreen> {
  int tab = 0;
  Future<void> openSearch(BuildContext c) => Navigator.push(
      c, MaterialPageRoute(builder: (_) => SearchScreen(widget.x)));
  @override
  Widget build(BuildContext context) {
    const titles = ['Yeni Eklenenler', 'Canlı TV', 'Filmler', 'Diziler', 'Favoriler', 'Keşfet'];
    return Scaffold(
      appBar: AppBar(title: Text(titles[tab]), actions: [
        IconButton(
            tooltip: 'Ara',
            icon: const Icon(Icons.search),
            onPressed: () async {
              await openSearch(context);
              if (mounted) setState(() {});
            }),
        IconButton(
            tooltip: 'Çıkış',
            icon: const Icon(Icons.logout),
            onPressed: () async {
              await Store.logout();
              if (!context.mounted) return;
              Navigator.pushReplacement(context,
                  MaterialPageRoute(builder: (_) => const LoginScreen()));
            })
      ]),
      body: tab == 5
          ? const DiscoverScreen()
          : tab == 0
          ? NewScreen(widget.x)
          : tab < 4
              ? CategoryList(widget.x, Kind.values[tab - 1], key: ValueKey(tab))
              : ItemList(widget.x, Store.favorites(),
                  onChanged: () => setState(() {})),
      bottomNavigationBar: NavigationBar(
          selectedIndex: tab,
          onDestinationSelected: (i) => setState(() => tab = i),
          destinations: const [
            NavigationDestination(icon: Icon(Icons.new_releases), label: 'Yeni'),
            NavigationDestination(icon: Icon(Icons.live_tv), label: 'Canlı'),
            NavigationDestination(icon: Icon(Icons.movie), label: 'Film'),
            NavigationDestination(icon: Icon(Icons.video_library), label: 'Dizi'),
            NavigationDestination(icon: Icon(Icons.star), label: 'Favori'),
            NavigationDestination(icon: Icon(Icons.explore), label: 'Keşfet'),
          ]),
    );
  }
}

class Loader<T> extends StatefulWidget {
  final Future<T> Function() load;
  final Widget Function(T) builder;
  const Loader(this.load, this.builder, {super.key});
  @override
  State<Loader<T>> createState() => _LoaderState<T>();
}

class _LoaderState<T> extends State<Loader<T>> {
  late Future<T> f = widget.load();
  @override
  Widget build(BuildContext context) => FutureBuilder<T>(
      future: f,
      builder: (c, s) {
        if (s.connectionState != ConnectionState.done) {
          return const Center(child: CircularProgressIndicator());
        }
        if (s.hasError) {
          return Center(
              child: FilledButton(
                  onPressed: () => setState(() {
                        f = widget.load();
                      }),
                  child: const Text('Yüklenemedi, tekrar dene')));
        }
        return widget.builder(s.data as T);
      });
}

class Searchable<T> extends StatefulWidget {
  final List<T> all;
  final String Function(T) name;
  final Widget Function(T) tile;
  const Searchable(this.all, this.name, this.tile, {super.key});
  @override
  State<Searchable<T>> createState() => _SearchState<T>();
}

class _SearchState<T> extends State<Searchable<T>> {
  String q = '';
  @override
  Widget build(BuildContext context) {
    final l = widget.all
        .where((e) => widget.name(e).toLowerCase().contains(q))
        .toList();
    return Column(children: [
      Padding(
          padding: const EdgeInsets.all(8),
          child: TextField(
              decoration: const InputDecoration(
                  hintText: 'Ara', prefixIcon: Icon(Icons.search)),
              onChanged: (v) => setState(() => q = v.toLowerCase()))),
      Expanded(
          child: ListView.builder(
              itemCount: l.length, itemBuilder: (_, i) => widget.tile(l[i]))),
    ]);
  }
}

class CategoryList extends StatelessWidget {
  final Xtream x;
  final Kind kind;
  const CategoryList(this.x, this.kind, {super.key});
  @override
  Widget build(BuildContext context) => Loader<List<Category>>(
      () => x.categories(kind),
      (l) => Searchable<Category>(
          l,
          (c) => c.name,
          (c) => ListTile(
              title: Text(c.name),
              trailing: const Icon(Icons.chevron_right),
              onTap: () => go(
                  context,
                  Scaffold(
                      appBar: AppBar(title: Text(c.name)),
                      body: Loader<List<Item>>(
                          () => x.items(kind, c.id),
                          (items) => kind == Kind.live
                              ? ItemList(x, items)
                              : PosterGrid(x, items)))))));
}

class ItemList extends StatefulWidget {
  final Xtream x;
  final List<Item> items;
  final VoidCallback? onChanged;
  const ItemList(this.x, this.items, {super.key, this.onChanged});
  @override
  State<ItemList> createState() => _ItemState();
}

class _ItemState extends State<ItemList> {
  Future<void> open(Item i) async {
    await openItem(context, widget.x, i);
    if (!mounted) return;
    setState(() {});
    widget.onChanged?.call();
  }

  @override
  Widget build(BuildContext context) => Searchable<Item>(
      widget.items,
      (i) => i.name,
      (i) => ListTile(
          leading: SizedBox(
              width: 48,
              child: i.icon.isEmpty
                  ? const Icon(Icons.tv)
                  : Image.network(i.icon,
                      cacheWidth: 144,
                      errorBuilder: (_, __, ___) => const Icon(Icons.tv))),
          title: Text(i.name),
          trailing: IconButton(
              icon: Icon(
                  Store.isFavorite(i) ? Icons.star : Icons.star_border),
              onPressed: () async {
                await Store.toggle(i);
                if (!mounted) return;
                setState(() {});
                widget.onChanged?.call();
              }),
          onTap: () => open(i)));
}
