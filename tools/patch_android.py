import re, pathlib
a = pathlib.Path('android/app')
# Manifest
m = a / 'src/main/AndroidManifest.xml'
s = m.read_text()
perms = ''.join(f'    <uses-permission android:name="android.permission.{p}"/>\n' for p in
    ['INTERNET', 'POST_NOTIFICATIONS', 'RECEIVE_BOOT_COMPLETED', 'WAKE_LOCK'])
s = s.replace('<application', perms + '    <application', 1)
s = re.sub(r'android:label="[^"]*"', 'android:label="EmreTV"', s, 1)
s = s.replace('<application', '<application android:usesCleartextTraffic="true"', 1)
s = s.replace('<activity', '<activity android:windowLayoutInDisplayCutoutMode="shortEdges"', 1)
m.write_text(s)
# Gradle
g = a / 'build.gradle'
kts = False
if not g.exists():
    g = a / 'build.gradle.kts'; kts = True
s = g.read_text()
if kts:
    s = re.sub(r'(?m)^[ \t]*minSdk(Version)?\b.*$', '        minSdk = 24', s, 1)
    s = s.replace('compileOptions {', 'compileOptions {\n        isCoreLibraryDesugaringEnabled = true', 1)
    s += '\ndependencies {\n    coreLibraryDesugaring("com.android.tools:desugar_jdk_libs:2.0.4")\n}\n'
else:
    s = re.sub(r'(?m)^[ \t]*minSdk(Version)?\b.*$', '        minSdkVersion 24', s, 1)
    s = s.replace('compileOptions {', 'compileOptions {\n        coreLibraryDesugaringEnabled true', 1)
    s += "\ndependencies {\n    coreLibraryDesugaring 'com.android.tools:desugar_jdk_libs:2.0.4'\n}\n"
g.write_text(s)

pg = a / "proguard-rules.pro"
pg_rules = """-dontwarn com.google.errorprone.annotations.**
-dontwarn javax.annotation.**
"""
if pg.exists():
    cur = pg.read_text()
    for line in pg_rules.strip().splitlines():
        if line not in cur:
            cur += "\n" + line + "\n"
    pg.write_text(cur)
else:
    pg.write_text(pg_rules)

if "proguard-rules.pro" not in s:
    if "proguard-android-optimize.txt" in s:
        s = s.replace(
            'getDefaultProguardFile("proguard-android-optimize.txt")',
            'getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro"',
        ).replace(
            "getDefaultProguardFile('proguard-android-optimize.txt')",
            "getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'",
        )
    else:
        extra = '\nandroid { buildTypes { release { proguardFiles getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro" } } }\n'
        s += extra
    g.write_text(s)

print('patched', g)
import glob
for f in glob.glob('android/app/src/main/res/values*/styles.xml'):
    t=pathlib.Path(f);x=t.read_text()
    x=re.sub(r'(<style name="(?:Launch|Normal)Theme"[^>]*>)',r'\1<item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>',x)
    t.write_text(x)
import shutil
k=pathlib.Path('tools/debug.keystore')
if k.exists():
    d=pathlib.Path.home()/'.android';d.mkdir(exist_ok=True);shutil.copy(k,d/'debug.keystore')
pp=pathlib.Path('pubspec.yaml');t=pp.read_text()
pp.write_text(re.sub(r'(?m)^version:.*$','version: 6.3.0+1113',t))
import os
if os.environ.get('TV')=='1':
    m=a/'src/main/AndroidManifest.xml';s=m.read_text()
    f='<uses-feature android:name="android.hardware.touchscreen" android:required="false"/><uses-feature android:name="android.software.leanback" android:required="false"/>'
    s=s.replace('<application',f+'<application android:banner="@drawable/tv_banner"',1)
    c='android.intent.category.LAUNCHER"/>'
    s=s.replace(c,c+'<category android:name="android.intent.category.LEANBACK_LAUNCHER"/>',1)
    m.write_text(s)
    g2=g.read_text()
    r='applicationId = "com.emre.emretv.tv"' if kts else 'applicationId "com.emre.emretv.tv"'
    g2=re.sub(r'applicationId\s*=?\s*"[^"]*"',r,g2,1)
    g.write_text(g2)
    print('TV id:',g)

# SABIT_IMZA: release imzasini tools/debug.keystore'a sabitle
import pathlib as _pl
for _n, _kts in (('build.gradle', 0), ('build.gradle.kts', 1)):
    _p = _pl.Path('android/app') / _n
    if _p.exists():
        _s = _p.read_text()
        if 'tools/debug.keystore' not in _s:
            _b = ('signingConfigs { getByName("debug") { storeFile = file("../../tools/debug.keystore"); storePassword = "android"; keyAlias = "androiddebugkey"; keyPassword = "android" } }\n    ' if _kts else
                  "signingConfigs { debug { storeFile file('../../tools/debug.keystore'); storePassword 'android'; keyAlias 'androiddebugkey'; keyPassword 'android' } }\n    ")
            _s = _s.replace('buildTypes', _b + 'buildTypes', 1)
            _p.write_text(_s)
            print('SABIT_IMZA ok', _n)
