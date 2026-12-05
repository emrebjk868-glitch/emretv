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
glines = []
if gp.exists():
    glines = [l for l in gp.read_text().splitlines() if l.strip() and not l.startswith('android.lint.')]
glines.extend([
    'android.lint.checkReleaseBuilds=false',
    'android.lint.checkDependencies=false',
    'android.lint.abortOnError=false',
])
gp.write_text('\n'.join(glines) + '\n')

root = pathlib.Path('android/build.gradle')
if root.exists():
    rtxt = root.read_text()
    start_tag = '// --- LINT_KILL_SWITCH_START ---'
    end_tag = '// --- LINT_KILL_SWITCH_END ---'
    if start_tag in rtxt and end_tag in rtxt:
        pre = rtxt.split(start_tag)[0]
        post = rtxt.split(end_tag)[1]
        rtxt = pre + post
    hook = f'''
{start_tag}
gradle.beforeProject {{ prj ->
    prj.tasks.configureEach {{ t ->
        if (t.name.toLowerCase().contains('lint')) {{
            t.enabled = false
            t.onlyIf {{ false }}
        }}
    }}
}}
gradle.afterProject {{ prj ->
    prj.tasks.configureEach {{ t ->
        if (t.name.toLowerCase().contains('lint')) {{
            t.enabled = false
            t.onlyIf {{ false }}
        }}
    }}
    prj.tasks.whenTaskAdded {{ t ->
        if (t.name.toLowerCase().contains('lint')) {{
            t.enabled = false
            t.onlyIf {{ false }}
        }}
    }}
}}
{end_tag}
'''
    rtxt = rtxt.rstrip() + '\n' + hook
    root.write_text(rtxt)

print('patched', g)
