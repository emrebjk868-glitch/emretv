import re, os, sys, shutil, time
f = os.path.expanduser('~/emretv/lib/player.dart')
s = open(f, encoding='utf-8').read()
def pat(old):
    return re.compile(r'\s+'.join(re.escape(t) for t in old.split()))
def rep(old, new):
    global s
    m = list(pat(old).finditer(s))
    if len(m) != 1:
        print('HATA: %d eslesme: %s' % (len(m), old.strip()[:50])); sys.exit(1)
    s = s[:m[0].start()] + new + s[m[0].end():]
rep("import 'dart:convert';", "import 'dart:convert';\nimport 'dart:io' show File, Directory;")
rep("""await p.setProperty(keys[i], v[i]);
      } catch (_) {}
    }""", """await p.setProperty(keys[i], v[i]);
      } catch (_) {}
    }
    try {
      await p.setProperty('glsl-shaders',
          (pic ?? tvPicGet()) == 3 ? await _tvShaderPath() : '');
    } catch (_) {}""")
s += '''

// "Canli + keskin" modu icin hafif keskinlestirme golgelendiricisi (mpv)
const _tvSharpGlsl = """//!HOOK LUMA
//!BIND HOOKED
//!DESC tv keskin
vec4 hook() {
    vec4 c = HOOKED_texOff(vec2(0.0, 0.0));
    float n = HOOKED_texOff(vec2(0.0, -1.0)).x + HOOKED_texOff(vec2(0.0, 1.0)).x
            + HOOKED_texOff(vec2(-1.0, 0.0)).x + HOOKED_texOff(vec2(1.0, 0.0)).x;
    c.x = clamp(c.x + 0.6 * (c.x - 0.25 * n), 0.0, 1.0);
    return c;
}
""";

Future<String> _tvShaderPath() async {
  final p = '${Directory.systemTemp.path}/tv_keskin.glsl';
  final f = File(p);
  if (!await f.exists()) await f.writeAsString(_tvSharpGlsl);
  return p;
}
'''
shutil.copy(f, f + '.bak_k' + time.strftime('%H%M%S'))
open(f, 'w', encoding='utf-8').write(s)
print('TAMAM: keskin yamasi uygulandi')
