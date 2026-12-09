import 'dart:async';
import 'dart:convert';
import 'package:file_selector/file_selector.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:media_kit/media_kit.dart';
import 'package:media_kit_video/media_kit_video.dart';
import 'api.dart';
import 'store.dart';
import 'extras.dart';
import 'intro.dart';

class PlayerScreen extends StatefulWidget {
  final String url;
  final Item item;
  final List<Item> queue;
  final String Function(Item)? urlOf;
  const PlayerScreen(this.url, this.item,
      {this.queue = const [], this.urlOf, super.key});
  @override
  State<PlayerScreen> createState() => _PlayerState();
}

class _PlayerState extends State<PlayerScreen> {
  static bool _handoff = false;
  double speed = 1.0;
  bool introShow = false;
  Timer? introTimer;
  IntroInfo? introInfo;
  bool introDone = false;
  StreamSubscription? introSub;
  int? nextIn;
  Timer? nextTimer;
  StreamSubscription? doneSub;

  Item? get nextItem {
    final q = widget.queue;
    final i = q.indexWhere((e) => e.key == widget.item.key);
    return (i >= 0 && i + 1 < q.length && widget.urlOf != null)
        ? q[i + 1]
        : null;
  }

  void skipIntro() {
    introDone = true;
    final d = player.state.duration;
    var t = introInfo != null
        ? Duration(milliseconds: introInfo!.endMs)
        : player.state.position +
            Duration(seconds: IntroSvc.fallbackSec(widget.item));
    if (d > Duration.zero && t > d) t = d;
    player.seek(t);
  }

  void speedMenu() => showModalBottomSheet(
      context: context,
      builder: (c) => ListView(shrinkWrap: true, children: [
            ListTile(
                leading: const Icon(Icons.skip_next),
                title: Text(introInfo != null
                    ? 'İntro: otomatik (bulundu)'
                    : 'İntro atlama süresi: ${IntroSvc.fallbackSec(widget.item)} sn'),
                subtitle: const Text('Dokun: süreyi ayarla'),
                onTap: () {
                  Navigator.pop(context);
                  introMenu();
                }),
            const ListTile(title: Text('Oynatma hızı')),
            for (final v in [0.75, 1.0, 1.25, 1.5, 2.0])
              ListTile(
                  title: Text('${v}x'),
                  trailing: v == speed ? const Icon(Icons.check) : null,
                  onTap: () {
                    Navigator.pop(c);
                    player.setRate(v);
                    setState(() => speed = v);
                  }),
          ]));

  void introMenu() {
    var v = IntroSvc.fallbackSec(widget.item);
    showModalBottomSheet(
        context: context,
        builder: (c) => StatefulBuilder(
            builder: (c, set) => Padding(
                padding: const EdgeInsets.all(16),
                child: Column(mainAxisSize: MainAxisSize.min, children: [
                  const Text('İntro atlama süresi (bu dizi için)'),
                  Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                    IconButton(
                        icon: const Icon(Icons.remove_circle_outline),
                        onPressed: () => set(() => v = (v - 5).clamp(5, 300))),
                    Text('$v sn', style: const TextStyle(fontSize: 22)),
                    IconButton(
                        icon: const Icon(Icons.add_circle_outline),
                        onPressed: () => set(() => v = (v + 5).clamp(5, 300))),
                  ]),
                  FilledButton(
                      onPressed: () {
                        IntroSvc.saveSec(widget.item, v);
                        Navigator.pop(c);
                        say('İntro süresi: $v sn');
                      },
                      child: const Text('Kaydet')),
                ]))));
  }

  Future<void> findIntro() async {
    final info = await IntroSvc.lookup(
        widget.item, player.state.duration.inSeconds);
    if (closed || !mounted) return;
    introTimer?.cancel();
    if (info != null) introInfo = info;
    // Bilgi yoksa: ilk 3 dk "Jeneriği geç" (ayarlı süre, varsayılan 85 sn)
    introSub = player.stream.position.listen((p) {
      final s = p.inMilliseconds;
      final show = !introDone &&
          (info != null
              ? s >= info.startMs - 3000 && s < info.endMs - 1000
              : s < 180000);
      if (show != introShow && mounted) setState(() => introShow = show);
    });
  }

  void onDone() {
    if (live || closed || nextTimer != null) return;
    if (nextItem == null) return;
    setState(() => nextIn = 8);
    nextTimer = Timer.periodic(const Duration(seconds: 6), (t) {
      if (!mounted) return;
      final n = (nextIn ?? 1) - 1;
      if (n <= 0) {
        goNext();
      } else {
        setState(() => nextIn = n);
      }
    });
  }

  void cancelNext() {
    nextTimer?.cancel();
    nextTimer = null;
    setState(() => nextIn = null);
  }

  void goNext() {
    final n = nextItem;
    nextTimer?.cancel();
    nextTimer = null;
    if (n == null || !mounted) return;
    Store.setPosition(widget.item, 0);
    _handoff = true;
    Navigator.pushReplacement(
        context,
        MaterialPageRoute(
            builder: (_) => PlayerScreen(widget.urlOf!(n), n,
                queue: widget.queue, urlOf: widget.urlOf)));
  }

  void _resetHudTimer() {
    _hudHideTimer?.cancel();
    if (!_showControls && mounted) {
      setState(() { _showControls = true; _showControls = true; });
    }
    _hudHideTimer = Timer(const Duration(seconds: 8), () {
      if (!mounted) return;
      if (player.state.playing && _showControls) {
        setState(() { _showControls = false; _showControls = false; });
      }
    });
  }

  void _beginSeekRepeat(int stepSec) {
    _resetHudTimer();
    _seekHoldTimer?.cancel();
    _seekHoldTimer = Timer.periodic(const Duration(milliseconds: 680), (_) {
      if (!mounted) return;
      final pos = player.state.position;
      final dur = player.state.duration;
      var next = pos + Duration(seconds: stepSec);
      if (next < Duration.zero) next = Duration.zero;
      if (dur > Duration.zero && next > dur) next = dur;
      player.seek(next);
    });
  }

  void _endSeekRepeat() {
    _seekHoldTimer?.cancel();
    _seekHoldTimer = null;
  }

  Timer? _hudHideTimer;
  Timer? _seekHoldTimer;
  bool _showControls = true;

  String? _tapMsg;
  bool _tapRight = true;
  int _tapAcc = 0, _lastTapMs = 0;
  Offset _lastTapPos = Offset.zero;
  Timer? _tapMsgT;

  // Cift dokunus: sol/sag yarida 10 sn geri/ileri (yalnizca mobil)
  void _tapWatch(PointerDownEvent e) {
    if (live) return;
    final now = DateTime.now().millisecondsSinceEpoch;
    final near = (e.position - _lastTapPos).distance < 80;
    if (now - _lastTapMs < 320 && near) {
      final w = MediaQuery.of(context).size.width;
      final right = e.position.dx > w / 2;
      final dur = player.state.duration;
      var t = player.state.position + Duration(seconds: right ? 10 : -10);
      if (t < Duration.zero) t = Duration.zero;
      if (dur > Duration.zero && t > dur) t = dur;
      player.seek(t);
      if (_tapMsg == null || _tapRight != right) _tapAcc = 0;
      _tapAcc += 10;
      _tapMsgT?.cancel();
      setState(() {
        _tapRight = right;
        _tapMsg = '${right ? '+' : '-'}$_tapAcc sn';
      });
      _tapMsgT = Timer(const Duration(milliseconds: 800), () {
        if (mounted) setState(() => _tapMsg = null);
      });
      _lastTapMs = 0;
    } else {
      _lastTapMs = now;
      _lastTapPos = e.position;
    }
  }

  void _armHudAutoHide() {
    _hudHideTimer?.cancel();
    if (!_showControls) {
      setState(() { _showControls = true; _showControls = true; });
    }
    _hudHideTimer = Timer(const Duration(seconds: 8), () {
      if (!mounted) return;
      if (player.state.playing) {
        setState(() { _showControls = false; _showControls = false; });
      }
    });
  }

  void _startHoldSeek(int secondsStep) {
    _armHudAutoHide();
    _seekHoldTimer?.cancel();
    _seekHoldTimer = Timer.periodic(const Duration(milliseconds: 620), (_) {
      if (!mounted) return;
      final cur = player.state.position;
      final dur = player.state.duration;
      var target = cur + Duration(seconds: secondsStep);
      if (target < Duration.zero) target = Duration.zero;
      if (dur > Duration.zero && target > dur) target = dur;
      player.seek(target);
    });
  }

  void _stopHoldSeek() {
    _seekHoldTimer?.cancel();
    _seekHoldTimer = null;
  }

  final player = Player(
      configuration: PlayerConfiguration(
          bufferSize: UiX.tv ? 128 * 1024 * 1024 : 32 * 1024 * 1024));
  late final controller = VideoController(
    player,
    configuration: const VideoControllerConfiguration(
      enableHardwareAcceleration: true,
    ),
  );
  StreamSubscription? sub, qualitySub;
  Timer? qualityTimer, sleepTimer;
  late final bool Function(KeyEvent) _tvKey = (e) {
    if (e is! KeyDownEvent) return false;
    final k = e.logicalKey, r = LogicalKeyboardKey.arrowRight;
    if (k == LogicalKeyboardKey.select || k == LogicalKeyboardKey.enter) {
      if (nextIn != null) {
        goNext();
        return true;
      }
      if (!live && introShow) {
        skipIntro();
        setState(() => introShow = false);
        return true;
      }
      player.playOrPause();
      return true;
    }
    if (k != r && k != LogicalKeyboardKey.arrowLeft) return false;
    player.seek(player.state.position + Duration(seconds: k == r ? 10 : -10));
    return true;
  };
  String quality = '';
  bool showQuality = false;
  bool ready = false, closed = false;

  static const fits = [BoxFit.contain, BoxFit.cover, BoxFit.fill];
  static const fitNames = ['Sığdır', 'Kapla', 'Uzat'];
  int fit = (Store.prefs.getInt('fit') ?? 1).clamp(0, 2).toInt();

  bool get live => widget.item.kind == Kind.live;

  void say(String m) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(m), duration: const Duration(seconds: 6)));
  }

  void watchQuality() {
    var shown = false;
    qualitySub = player.stream.height.listen((h) {
      if (shown || h == null || h <= 0 || !mounted) return;
      shown = true;
      setState(() {
        quality = h >= 2100 ? '4K' : '${h}p';
        showQuality = true;
      });
      qualityTimer = Timer(const Duration(seconds: 3), () {
        if (mounted) setState(() => showQuality = false);
      });
    });
  }

  Future<void> _tunePlayerQuality() async {
    try {
      final dynamic p = player.platform;
      if (p != null) {
        final props = UiX.tv
            ? const [
                ['hwdec', 'mediacodec,mediacodec-copy'],
                ['profile', 'gpu-hq'],
                ['scale', 'spline36'],
                ['cscale', 'spline36'],
                ['dscale', 'catmull_rom'],
                ['deband', 'yes'],
                ['dither-depth', 'no'],
                ['interpolation', 'no'],
                ['video-sync', 'audio'],
                ['framedrop', 'vo'],
                ['cache', 'yes'],
                ['cache-secs', '40'],
                ['demuxer-max-bytes', '96MiB'],
                ['demuxer-max-back-bytes', '16MiB'],
                ['demuxer-readahead-secs', '30'],
                ['network-timeout', '20'],
                [
                  'stream-lavf-o',
                  'reconnect=1,reconnect_streamed=1,reconnect_delay_max=5'
                ],
              ]
            : live
            ? const [
                ['hwdec', 'mediacodec'],
                ['profile', 'gpu-hq'],
                ['scale', 'spline36'],
                ['cscale', 'spline36'],
                ['dscale', 'catmull_rom'],
                ['deband', 'yes'],
                ['interpolation', 'no'],
                ['video-sync', 'audio'],
                ['cache', 'yes'],
                ['demuxer-max-bytes', '32MiB'],
                ['demuxer-readahead-secs', '5'],
              ]
            : const [
                ['hwdec', 'auto-safe'],
                ['profile', 'gpu-hq'],
                ['scale', 'spline36'],
                ['cscale', 'spline36'],
                ['dscale', 'catmull_rom'],
                ['deband', 'yes'],
                ['video-sync', 'display-resample'],
                ['interpolation', 'no'],
                ['cache', 'yes'],
                ['demuxer-max-bytes', '64MiB'],
                ['demuxer-readahead-secs', '8'],
              ];
        for (final kv in props) {
          try {
            await p.setProperty(kv[0], kv[1]);
          } catch (_) {}
        }
      }
    } catch (_) {}
  }

  void setSleep(int m) {
    sleepTimer?.cancel();
    if (m == 0) {
      say('Uyku zamanlayıcısı kapalı');
      return;
    }
    sleepTimer = Timer(Duration(minutes: m), () {
      if (!mounted) return;
      player.pause();
      Navigator.pop(context);
    });
    say('$m dakika sonra kapanacak');
  }

  void sleepMenu() => showModalBottomSheet(
      context: context,
      builder: (c) => ListView(shrinkWrap: true, children: [
            const ListTile(title: Text('Uyku zamanlayıcısı')),
            for (final m in [15, 30, 60, 90])
              ListTile(
                  title: Text('$m dakika sonra kapat'),
                  onTap: () {
                    Navigator.pop(c);
                    setSleep(m);
                  }),
            ListTile(
                title: const Text('Kapat'),
                onTap: () {
                  Navigator.pop(c);
                  setSleep(0);
                }),
          ]));

  void nextFit() {
    setState(() => fit = (fit + 1) % fits.length);
    Store.prefs.setInt('fit', fit);
    say(fitNames[fit]);
  }

  void persist() {
    final p = player.state.position.inSeconds;
    final total = player.state.duration.inSeconds;
    if (!ready || live || p <= 0) return;
    Extras.setDuration(widget.item, total);
    Store.setPosition(widget.item, total > 0 && p > total * 0.95 ? 0 : p);
  }

  Future<void> loadSubtitle() async {
    final f = await openFile();
    if (f == null || closed) return;
    final bytes = await f.readAsBytes();
    String text;
    try {
      text = utf8.decode(bytes);
    } on FormatException {
      text = latin1
          .decode(bytes)
          .replaceAll('ð', 'ğ')
          .replaceAll('þ', 'ş')
          .replaceAll('ý', 'ı')
          .replaceAll('Ð', 'Ğ')
          .replaceAll('Þ', 'Ş')
          .replaceAll('Ý', 'İ');
    }
    await player.setSubtitleTrack(SubtitleTrack.data(text));
    say('Altyazı yüklendi');
  }

  @override
  void initState() {
    _armHudAutoHide();
    super.initState();
    SystemChrome.setEnabledSystemUIMode(SystemUiMode.immersiveSticky);
    SystemChrome.setPreferredOrientations([
      DeviceOrientation.landscapeLeft,
      DeviceOrientation.landscapeRight
    ]);
    HardwareKeyboard.instance.addHandler(_tvKey);
    watchQuality();
    start();
  }

  Future<void> start() async {
    if (live) Store.setLastLive(widget.item);
    final saved = live ? 0 : Store.position(widget.item);
    await _tunePlayerQuality();
    await player.open(Media(widget.url));
    if (saved > 10) {
      for (var i = 0; i < 100; i++) {
        if (closed) return;
        if (player.state.duration.inSeconds > saved &&
            player.state.position > Duration.zero) break;
        await Future.delayed(const Duration(milliseconds: 300));
      }
      if (closed || player.state.duration.inSeconds <= saved) return;
      await player.seek(Duration(seconds: saved));
      await Future.delayed(const Duration(seconds: 6));
      if (closed) return;
      if (player.state.position.inSeconds < saved - 30) {
        await player.seek(Duration(seconds: saved));
      }
      say('Kaldığın yerden devam ediliyor');
    }
    if (closed) return;
    if (!live) findIntro();
    if (!live && saved <= 10) {
      setState(() => introShow = true);
      introTimer = Timer(const Duration(seconds: 12), () {
        if (mounted) setState(() => introShow = false);
      });
    }
    ready = true;
    if (!live) doneSub = player.stream.completed.listen((c) {
      if (c) onDone();
    });
    if (!live) {
      var last = 0;
      sub = player.stream.position.listen((p) {
        if ((p.inSeconds - last).abs() < 5) return;
        last = p.inSeconds;
        persist();
      });
    }
  }

  @override
  void dispose() {
    _hudHideTimer?.cancel();
    _seekHoldTimer?.cancel();
    persist();
    closed = true;
    sub?.cancel();
    introSub?.cancel();
    qualitySub?.cancel();
    qualityTimer?.cancel();
    HardwareKeyboard.instance.removeHandler(_tvKey);
    sleepTimer?.cancel();
    player.dispose();
    nextTimer?.cancel();
    introTimer?.cancel();
    doneSub?.cancel();
    _tapMsgT?.cancel();
    final h = _handoff;
    _handoff = false;
    if (!h) {
      SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);
      SystemChrome.setPreferredOrientations([]);
    }
    super.dispose();
  }

  void tracks() {
    final t = player.state.tracks;
    String label(String id, String? title, String? lang) =>
        id == 'no' ? 'Kapalı' : id == 'auto' ? 'Otomatik' : title ?? lang ?? id;
    showModalBottomSheet(
        context: context,
        builder: (c) => ListView(children: [
              ListTile(
                  leading: const Icon(Icons.folder_open),
                  title: const Text('Telefondan altyazı dosyası yükle (.srt)'),
                  onTap: () {
                    Navigator.pop(c);
                    loadSubtitle();
                  }),
              if (t.subtitle.length <= 2)
                const ListTile(subtitle: Text('Bu yayında gömülü altyazı yok')),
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
    final bar = MaterialVideoControlsThemeData(
      displaySeekBar: true,
      seekOnDoubleTap: !live && !UiX.mobile,
      volumeGesture: true,
      brightnessGesture: true,
      seekGesture: !live,
      topButtonBar: [
        MaterialCustomButton(
            icon: const Icon(Icons.arrow_back),
            onPressed: () => Navigator.pop(this.context)),
        Expanded(
            child: Text(widget.item.name,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(color: Colors.white))),
        MaterialCustomButton(
            icon: const Icon(Icons.bedtime), onPressed: sleepMenu),
        MaterialCustomButton(
            icon: const Icon(Icons.speed), onPressed: speedMenu),
        MaterialCustomButton(
            icon: const Icon(Icons.aspect_ratio), onPressed: nextFit),
        MaterialCustomButton(
            icon: const Icon(Icons.subtitles), onPressed: tracks),
      ],
      bottomButtonBar: [
        if (live)
          const Text('● CANLI', style: TextStyle(color: Colors.redAccent))
        else
          const MaterialPositionIndicator(),
      ],
    );

    return Scaffold(
      backgroundColor: Colors.black,
      body: MaterialVideoControlsTheme(
        normal: bar,
        fullscreen: bar,
        child: Listener(
            behavior: HitTestBehavior.translucent,
            onPointerDown: (e) {
              _armHudAutoHide();
              if (UiX.mobile) _tapWatch(e);
            },
            child: Stack(
          children: [
            Positioned.fill(
              child: Video(
                key: ValueKey(fit),
                controller: controller,
                fit: fits[fit],
                filterQuality: FilterQuality.medium,
              ),
            ),
            Positioned(
              left: 16,
              top: 64,
              child: IgnorePointer(
                child: AnimatedOpacity(
                  opacity: showQuality ? 1 : 0,
                  duration: const Duration(milliseconds: 300),
                  child: Container(
                    padding:
                        const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                    decoration: BoxDecoration(
                      color: Colors.black54,
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Text(
                      quality,
                      style: const TextStyle(
                        color: Colors.white,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                ),
              ),
            ),
            Positioned.fill(
                child: IgnorePointer(
                    ignoring: !_showControls,
                    child: AnimatedOpacity(
                        opacity: _showControls ? 1 : 0,
                        duration: const Duration(milliseconds: 650),
                        child: Stack(children: [
                          _TvHudOverlay(
                            player: player,
                            live: live,
                            onToggleFit: nextFit,
                            onTracks: tracks,
                            onSleep: sleepMenu,
                            onSpeed: speedMenu,
                            onSkip: skipIntro,
                            speed: speed,
                          ),
                        ])))),
            if (_tapMsg != null)
              Positioned.fill(
                  child: IgnorePointer(
                      child: Align(
                          alignment: _tapRight
                              ? const Alignment(0.7, 0)
                              : const Alignment(-0.7, 0),
                          child: Container(
                              padding: const EdgeInsets.symmetric(
                                  horizontal: 16, vertical: 10),
                              decoration: BoxDecoration(
                                  color: Colors.black54,
                                  borderRadius: BorderRadius.circular(30)),
                              child: Row(
                                  mainAxisSize: MainAxisSize.min,
                                  children: [
                                    Icon(
                                        _tapRight
                                            ? Icons.fast_forward
                                            : Icons.fast_rewind,
                                        color: Colors.white),
                                    const SizedBox(width: 6),
                                    Text(_tapMsg!,
                                        style: const TextStyle(
                                            color: Colors.white,
                                            fontWeight: FontWeight.bold,
                                            fontSize: 16)),
                                  ]))))),
            if (!live && introShow && nextIn == null)
              Positioned(
                  right: 20,
                  bottom: _showControls ? 120 : 28,
                  child: FilledButton.icon(
                      style: FilledButton.styleFrom(
                          backgroundColor: const Color(0xFFFFE4E9),
                          foregroundColor: const Color(0xFF3A0A10)),
                      onPressed: () {
                        skipIntro();
                        setState(() => introShow = false);
                      },
                      icon: const Icon(Icons.skip_next),
                      label: Text(introInfo != null ? 'İntroyu atla (OK)' : 'Jeneriği geç (OK)'))),
            if (nextIn != null)
              Positioned(
                  right: 16,
                  bottom: 110,
                  child: Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                          color: Colors.black87,
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(color: Colors.white24)),
                      child: Row(mainAxisSize: MainAxisSize.min, children: [
                        Text('Sonraki bölüm $nextIn sn  (OK: şimdi geç)'),
                        const SizedBox(width: 10),
                        FilledButton(
                            onPressed: goNext, child: const Text('Şimdi')),
                        TextButton(
                            onPressed: cancelNext, child: const Text('İptal')),
                      ]))),
          ],
        ),
      )),
    );
  }
}

class _TvHudOverlay extends StatelessWidget {
  final Player player;
  final bool live;
  final VoidCallback onToggleFit;
  final VoidCallback onTracks;
  final VoidCallback onSleep, onSpeed, onSkip;
  final double speed;
  const _TvHudOverlay({
    required this.onSpeed,
    required this.onSkip,
    required this.speed,
    required this.player,
    required this.live,
    required this.onToggleFit,
    required this.onTracks,
    required this.onSleep,
  });

  String _fmt(Duration d) {
    final totalSec = d.inSeconds < 0 ? 0 : d.inSeconds;
    final h = totalSec ~/ 3600;
    final m = (totalSec % 3600) ~/ 60;
    final s = totalSec % 60;
    if (h > 0) {
      return '$h:${m.toString().padLeft(2, '0')}:${s.toString().padLeft(2, '0')}';
    }
    return '${m.toString().padLeft(2, '0')}:${s.toString().padLeft(2, '0')}';
  }

  @override
  Widget build(BuildContext context) {
    return Positioned(
      left: 16,
      right: 16,
      bottom: 14,
      child: StreamBuilder<bool>(
        stream: player.stream.playing,
        initialData: player.state.playing,
        builder: (context, playSnap) {
          final playing = playSnap.data ?? player.state.playing;
          return StreamBuilder<Duration>(
            stream: player.stream.position,
            initialData: player.state.position,
            builder: (context, posSnap) {
              final pos = posSnap.data ?? player.state.position;
              return StreamBuilder<Duration>(
                stream: player.stream.duration,
                initialData: player.state.duration,
                builder: (context, durSnap) {
                  final dur = durSnap.data ?? player.state.duration;
                  final maxMs = dur.inMilliseconds > 0
                      ? dur.inMilliseconds.toDouble()
                      : 1.0;
                  final curMs = pos.inMilliseconds
                      .clamp(
                        0,
                        dur.inMilliseconds > 0
                            ? dur.inMilliseconds
                            : pos.inMilliseconds,
                      )
                      .toDouble();
                  return Container(
                    padding: const EdgeInsets.symmetric(
                        horizontal: 14, vertical: 10),
                    decoration: BoxDecoration(
                      color: Colors.black.withOpacity(0.76),
                      borderRadius: BorderRadius.circular(14),
                      border: Border.all(color: Colors.white24),
                    ),
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        if (!live)
                          SliderTheme(
                            data: SliderTheme.of(context).copyWith(
                              trackHeight: 4,
                              activeTrackColor: const Color(0xFFE53935),
                              inactiveTrackColor: Colors.white24,
                              thumbColor: Colors.white,
                              thumbShape: const RoundSliderThumbShape(
                                  enabledThumbRadius: 7),
                            ),
                            child: Slider(
                              value: curMs.clamp(0.0, maxMs),
                              max: maxMs,
                              onChanged: (v) => player
                                  .seek(Duration(milliseconds: v.round())),
                            ),
                          ),
                        Row(
                          children: [
                            IconButton(
                              tooltip: playing ? 'Duraklat' : 'Oynat',
                              iconSize: 30,
                              color: Colors.white,
                              icon: Icon(playing
                                  ? Icons.pause_circle_filled
                                  : Icons.play_circle_filled),
                              onPressed: () => player.playOrPause(),
                            ),
                            const SizedBox(width: 6),
                            if (live)
                              const Text('● CANLI',
                                  style: TextStyle(
                                      color: Colors.redAccent,
                                      fontWeight: FontWeight.bold))
                            else
                              Text(
                                '${_fmt(pos)} / ${_fmt(dur)}',
                                style: const TextStyle(
                                    color: Colors.white,
                                    fontSize: 13,
                                    fontWeight: FontWeight.w600),
                              ),
                            const Spacer(),
                            TextButton(
                                onPressed: onSpeed,
                                child: Text('${speed}x')),
                            IconButton(
                              tooltip: 'Uyku zamanlayıcısı',
                              color: Colors.white70,
                              icon: const Icon(Icons.bedtime),
                              onPressed: onSleep,
                            ),
                            IconButton(
                              tooltip: 'Görüntü oranı',
                              color: Colors.white70,
                              icon: const Icon(Icons.aspect_ratio),
                              onPressed: onToggleFit,
                            ),
                            IconButton(
                              tooltip: 'Ses ve altyazı',
                              color: Colors.white70,
                              icon: const Icon(Icons.subtitles),
                              onPressed: onTracks,
                            ),
                          ],
                        ),
                      ],
                    ),
                  );
                },
              );
            },
          );
        },
      ),
    );
  }
}
