import 'package:flutter/material.dart';
import 'package:media_kit/media_kit.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'api.dart';
import 'screens.dart';
import 'store.dart';
import 'extras.dart';
import 'welcome.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  MediaKit.ensureInitialized();
  UiX.mobile = true;
  Store.prefs = await SharedPreferences.getInstance();
  final x = await Store.account();
  runApp(EmreApp(x));
}

class EmreApp extends StatelessWidget {
  final Xtream? x;
  const EmreApp(this.x, {super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
      title: 'EmreTV',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
          useMaterial3: true,
          brightness: Brightness.dark,
          colorScheme: ColorScheme.fromSeed(
              seedColor: const Color(0xFFD32F2F), brightness: Brightness.dark),
          scaffoldBackgroundColor: Colors.black),
      home: SplashGate(x == null ? const LoginScreen() : WelcomeScreen(x!)));
}
