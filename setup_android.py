import pathlib, re
p = pathlib.Path('android/app/src/main/AndroidManifest.xml')
s = p.read_text()
s = s.replace('<application', '<uses-permission android:name="android.permission.INTERNET"/>\n    <application android:usesCleartextTraffic="true" android:allowBackup="false"', 1)
s = re.sub(r'android:label="[^"]*"', 'android:label="EmreTV"', s, count=1)
p.write_text(s)
import shutil
shutil.copytree('icons', 'android/app/src/main/res', dirs_exist_ok=True)
# file_selector derlemesinde Android lint aracı çöküyor; release lint kapatılır
g = pathlib.Path('android/build.gradle.kts')
if not g.exists():
    g = pathlib.Path('android/build.gradle')
g.write_text(g.read_text() + '\nsubprojects {\n    tasks.matching { it.name.startsWith("lintVital") }.configureEach { enabled = false }\n}\n')
