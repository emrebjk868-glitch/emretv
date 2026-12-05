import 'package:flutter/material.dart';
import 'package:media_kit/media_kit.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'api.dart';
import 'screens.dart';
import 'store.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  MediaKit.ensureInitialized();
  Store.prefs = await SharedPreferences.getInstance();
  final account = await Store.account();
  runApp(App(account));
}

class App extends StatelessWidget {
  final Xtream? account;
  const App(this.account, {super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'EmreTV',
        debugShowCheckedModeBanner: false,
        theme: ThemeData(
            useMaterial3: true,
            brightness: Brightness.dark,
            colorSchemeSeed: const Color(0xFF7C4DFF),
            scaffoldBackgroundColor: const Color(0xFF0B0C10),
            appBarTheme: const AppBarTheme(
                backgroundColor: Color(0xFF0B0C10),
                surfaceTintColor: Colors.transparent,
                scrolledUnderElevation: 0)),
        home: account == null ? const LoginScreen() : HomeScreen(account!),
      );
}
