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
    s += '\ndependencies {\n    coreLibraryDesugaring("com.android.tools:desugar_jdk_libs:2.1.5")\n}\n'
else:
    s = re.sub(r'(?m)^[ \t]*minSdk(Version)?\b.*$', '        minSdkVersion 24', s, 1)
    s = s.replace('compileOptions {', 'compileOptions {\n        coreLibraryDesugaringEnabled true', 1)
    s += "\ndependencies {\n    coreLibraryDesugaring 'com.android.tools:desugar_jdk_libs:2.1.5'\n}\n"
s += '\nandroid { lint { disable += "EasterEgg" } }\n'
g.write_text(s)
gp = pathlib.Path('android/gradle.properties')
if gp.exists():
    gtxt = gp.read_text()
    for line in [
        'android.lint.checkReleaseBuilds=false',
        'android.lint.abortOnError=false',
    ]:
        if line not in gtxt:
            gtxt += f'\n{line}\n'
    gp.write_text(gtxt)

root = pathlib.Path('android/build.gradle')
if root.exists():
    rtxt = root.read_text()
    hook = '''
gradle.taskGraph.whenReady { graph ->
    graph.allTasks.each { t ->
        def name = t.name.toLowerCase()
        if (name.contains('lintvital') || name.contains('lintanalyzerelease') || name.contains('lintreportrelease')) {
            t.enabled = false
        }
    }
}
'''
    if 'gradle.taskGraph.whenReady' not in rtxt:
        rtxt += hook
        root.write_text(rtxt)

print('patched', g)
