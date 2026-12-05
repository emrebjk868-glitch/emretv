import pathlib, re
p = pathlib.Path('android/app/src/main/AndroidManifest.xml')
s = p.read_text()
s = s.replace('<application', '<uses-permission android:name="android.permission.INTERNET"/>\n    <application android:usesCleartextTraffic="true" android:allowBackup="false"', 1)
s = re.sub(r'android:label="[^"]*"', 'android:label="EmreTV"', s, count=1)
p.write_text(s)
