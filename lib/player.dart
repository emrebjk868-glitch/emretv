import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:media_kit/media_kit.dart';
import 'package:media_kit_video/media_kit_video.dart';
import 'api.dart';
import 'store.dart';

class PlayerScreen extends StatefulWidget {
  final String url;
  final Item item;
  const PlayerScreen(this.url, this.item, {super.key});
  @override
  State<PlayerScreen> createState() => _PlayerState();
}

class _PlayerState extends State<PlayerScreen> {
  final player = Player();
  late final controller = VideoController(player);
  StreamSubscription? sub;
  bool ready = false, closed = false;

  bool get live => widget.item.kind == Kind.live;

  @override
  void initState() {
    super.initState();
    SystemChrome.setEnabledSystemUIMode(SystemUiMode.immersiveSticky);
    SystemChrome.setPreferredOrientations([
      DeviceOrientation.landscapeLeft,
      DeviceOrientation.landscapeRight
    ]);
    start();
  }

  Future<void> start() async {
    final saved = live ? 0 : Store.position(widget.item);
    await player.open(Media(widget.url));
    if (saved > 10) {
      await player.stream.duration
          .firstWhere((d) => d.inSeconds > saved, orElse: () => Duration.zero);
      if (closed) return;
      await player.seek(Duration(seconds: saved));
    }
    if (closed) return;
    ready = true;
    if (!live) {
      sub = player.stream.position.listen((p) {
        if (!ready || p.inSeconds <= 0 || p.inSeconds % 5 != 0) return;
        final total = player.state.duration.inSeconds;
        // Sona yaklaşıldıysa baştan başlasın
        Store.setPosition(widget.item,
            total > 0 && p.inSeconds > total * 0.95 ? 0 : p.inSeconds);
      });
    }
  }

  @override
  void dispose() {
    closed = true;
    sub?.cancel();
    player.dispose();
    SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);
    SystemChrome.setPreferredOrientations([]);
    super.dispose();
  }

  void tracks() {
    final t = player.state.tracks;
    String label(String id, String? title, String? lang) =>
        id == 'no' ? 'Kapalı' : id == 'auto' ? 'Otomatik' : title ?? lang ?? id;
    showModalBottomSheet(
        context: context,
        builder: (c) => ListView(children: [
              const ListTile(title: Text('SES')),
              for (final a in t.audio)
                ListTile(
                    title: Text(label(a.id, a.title, a.language)),
                    onTap: () {
                      player.setAudioTrack(a);
                      Navigator.pop(c);
                    }),
              const ListTile(title: Text('ALTYAZI')),
              for (final s in t.subtitle)
                ListTile(
                    title: Text(label(s.id, s.title, s.language)),
                    onTap: () {
                      player.setSubtitleTrack(s);
                      Navigator.pop(c);
                    }),
            ]));
  }

  @override
  Widget build(BuildContext context) {
    final bar = MaterialVideoControlsThemeData(topButtonBar: [
      MaterialCustomButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(this.context)),
      Expanded(
          child: Text(widget.item.name,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(color: Colors.white))),
      MaterialCustomButton(icon: const Icon(Icons.subtitles), onPressed: tracks),
    ], bottomButtonBar: const [
      MaterialPositionIndicator(),
    ]);
    return Scaffold(
        backgroundColor: Colors.black,
        body: MaterialVideoControlsTheme(
            normal: bar,
            fullscreen: bar,
            child: Video(controller: controller)));
  }
}
