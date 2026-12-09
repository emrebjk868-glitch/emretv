# Kullanim (proje kokunde): python3 tv_duzelt.py
# Arama odagi, satir odagi ve TV goruntu canliligi. Yedekli; eslesme yoksa o parcayi atlar.
import pathlib, shutil, time
t = time.strftime('%H%M%S')
def yama(f, parcalar):
    p = pathlib.Path(f); s = p.read_text(encoding='utf-8'); n = 0
    for ad, eski, yeni in parcalar:
        if s.count(eski) != 1:
            print('ATLANDI:', ad); continue
        s = s.replace(eski, yeni); n += 1; print('TAMAM:', ad)
    if n:
        shutil.copy(p, f'{p}.yedek_duz_{t}'); p.write_text(s, encoding='utf-8')

yama('lib/main_tv.dart', [
 ('TvTile focusNode alani',
  "  final bool autofocus;\n  final double scale;\n  const TvTile(\n      {super.key,",
  "  final bool autofocus;\n  final double scale;\n  final FocusNode? focusNode;\n  const TvTile(\n      {super.key,\n      this.focusNode,"),
 ('TvTile Focus baglama',
  "Widget build(BuildContext context) => Focus(\n        autofocus: widget.autofocus,",
  "Widget build(BuildContext context) => Focus(\n        focusNode: widget.focusNode,\n        autofocus: widget.autofocus,"),
 ('TvPoster focusNode alani',
  "  final double? w;\n  const TvPoster(this.item, this.x, {this.w, super.key});",
  "  final double? w;\n  final FocusNode? focusNode;\n  const TvPoster(this.item, this.x, {this.w, this.focusNode, super.key});"),
 ('TvPoster TvTile baglama',
  "      child: TvTile(\n          onTap: () async {\n            await openItem(context, x, item);",
  "      child: TvTile(\n          focusNode: focusNode,\n          onTap: () async {\n            await openItem(context, x, item);"),
 ('Satir cacheExtent',
  "            child: ListView.builder(\n                scrollDirection: Axis.horizontal,\n                padding: EdgeInsets.symmetric(\n                    horizontal: _s(context, 40), vertical: _s(context, 14)),\n                itemCount: items.length,\n                itemBuilder: (c, i) => Padding(",
  "            child: ListView.builder(\n                cacheExtent: _s(context, 600),\n                scrollDirection: Axis.horizontal,\n                padding: EdgeInsets.symmetric(\n                    horizontal: _s(context, 40), vertical: _s(context, 14)),\n                itemCount: items.length,\n                itemBuilder: (c, i) => Padding("),
 ('Arama: first/field/_submit',
  "  bool busy = false;\n\n  @override\n  void dispose() {\n    t?.cancel();\n    c.dispose();",
  "  bool busy = false;\n  final first = FocusNode(debugLabel: 'tv-search-first');\n  late final field = FocusNode(onKeyEvent: (n, e) {\n    if (e is! KeyDownEvent || e.logicalKey != LogicalKeyboardKey.arrowDown) {\n      return KeyEventResult.ignored;\n    }\n    if (!busy && res.isNotEmpty && first.parent != null) {\n      first.requestFocus();\n    } else {\n      n.focusInDirection(TraversalDirection.down);\n    }\n    return KeyEventResult.handled;\n  });\n\n  Future<void> _submit(String v) async {\n    t?.cancel();\n    await _run(v);\n    if (!mounted) return;\n    WidgetsBinding.instance.addPostFrameCallback((_) {\n      if (mounted && res.isNotEmpty && first.parent != null) {\n        first.requestFocus();\n      }\n    });\n    WidgetsBinding.instance.scheduleFrame();\n  }\n\n  @override\n  void dispose() {\n    first.dispose();\n    field.dispose();\n    t?.cancel();\n    c.dispose();"),
 ('Arama: TextField focusNode',
  "            child: TextField(\n                controller: c,\n                style: TextStyle(fontSize: _s(context, 20)),",
  "            child: TextField(\n                focusNode: field,\n                controller: c,\n                style: TextStyle(fontSize: _s(context, 20)),"),
 ('Arama: onSubmitted',
  "                onSubmitted: _run,",
  "                onEditingComplete: () =>\n                    SystemChannels.textInput.invokeMethod('TextInput.hide'),\n                onSubmitted: _submit,"),
 ('Arama: ilk sonuc',
  "                        itemBuilder: (ctx, i) => TvPoster(res[i], widget.d.x,\n                            w: double.infinity))),",
  "                        itemBuilder: (ctx, i) => TvPoster(res[i], widget.d.x,\n                            focusNode: i == 0 ? first : null,\n                            w: double.infinity))),"),
])

yama('lib/tv_wide.dart', [
 ('Satir yakalayici artik odak almaz',
  "  Widget build(BuildContext context) => Focus(\n      focusNode: node,\n      onFocusChange: (v) {\n        if (!v) return;\n        WidgetsBinding.instance.addPostFrameCallback((_) {\n          if (mounted && node.hasPrimaryFocus) node.nextFocus();\n        });\n      },\n      child: widget.child);",
  "  Widget build(BuildContext context) => Focus(\n      canRequestFocus: false,\n      skipTraversal: true,\n      child: widget.child);"),
 ('Genis satir cacheExtent',
  "          child: ListView.builder(\n              scrollDirection: Axis.horizontal,\n              padding: EdgeInsets.symmetric(\n                  horizontal: _s(context, 40), vertical: _s(context, 14)),\n              itemCount: items.length,\n              itemBuilder: (c, i) {\n                final it = items[i];",
  "          child: ListView.builder(\n              cacheExtent: _s(context, 700),\n              scrollDirection: Axis.horizontal,\n              padding: EdgeInsets.symmetric(\n                  horizontal: _s(context, 40), vertical: _s(context, 14)),\n              itemCount: items.length,\n              itemBuilder: (c, i) {\n                final it = items[i];"),
])

yama('lib/player.dart', [
 ('TV canlilik ve keskinlik',
  "                ['profile', 'fast'],\n                ['deband', 'no'],",
  "                ['profile', 'fast'],\n                ['scale', 'spline36'],\n                ['saturation', '12'],\n                ['contrast', '6'],\n                ['deband', 'no'],"),
])
