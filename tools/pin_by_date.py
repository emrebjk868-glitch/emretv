#!/usr/bin/env python3
"""Zaman makinesi: eski Flutter ile uyumlu olması için tüm paketleri
verilen tarihten önceki en yeni sürüme sabitler (dependency_overrides)."""
import json, re, subprocess, sys, urllib.request, pathlib
from concurrent.futures import ThreadPoolExecutor

CUTOFF = sys.argv[1] if len(sys.argv) > 1 else '2024-12-01'
PUBSPEC = pathlib.Path('pubspec.yaml')
LOCK = pathlib.Path('pubspec.lock')


def vkey(v):
    return tuple(int(x) if x.isdigit() else 0 for x in v.split('+')[0].split('.'))


def parse_lock(text):
    pk, name = {}, None
    for line in text.splitlines():
        m = re.match(r'^  ([A-Za-z0-9_]+):\s*$', line)
        if m:
            name = m.group(1)
            pk[name] = {}
            continue
        if name:
            m = re.match(r'^    (source|version):\s*"?([^"\s]+)"?\s*$', line)
            if m:
                pk[name][m.group(1)] = m.group(2)
    return pk


def direct_floors(text):
    floors, inblock = {}, False
    for line in text.splitlines():
        if re.match(r'^dependencies:\s*$', line):
            inblock = True
            continue
        if inblock:
            if re.match(r'^\S', line):
                inblock = False
                continue
            m = re.match(r'^  ([A-Za-z0-9_]+):\s*(\^?)([0-9][0-9A-Za-z.+-]*)', line)
            if m:
                floors[m.group(1)] = (m.group(2) == '^', m.group(3))
    return floors


def newest_before(name):
    try:
        req = urllib.request.Request(f'https://pub.dev/api/packages/{name}',
                                     headers={'User-Agent': 'pin-by-date'})
        d = json.load(urllib.request.urlopen(req, timeout=30))
    except Exception as e:
        print('atlandı', name, e)
        return None
    best = None
    for v in d.get('versions', []):
        ver = v['version']
        if '-' in ver or v.get('retracted') or v['published'] > CUTOFF:
            continue
        if best is None or vkey(ver) > vkey(best):
            best = ver
    return best


def write_overrides(ov):
    t = re.split(r'(?m)^dependency_overrides:.*$', PUBSPEC.read_text())[0].rstrip() + '\n'
    if ov:
        t += '\ndependency_overrides:\n' + ''.join(
            f'  {k}: {v}\n' for k, v in sorted(ov.items()))
    PUBSPEC.write_text(t)


def pub_get():
    r = subprocess.run(['flutter', 'pub', 'get'], capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1200:])
    return r.returncode == 0


def main():
    floors = direct_floors(PUBSPEC.read_text())
    ov, seen = {}, set()
    for rnd in range(5):
        pk = parse_lock(LOCK.read_text())
        todo = [n for n, i in pk.items()
                if i.get('source') == 'hosted' and n not in ov and n not in seen]
        seen.update(todo)
        with ThreadPoolExecutor(16) as ex:
            res = dict(zip(todo, ex.map(newest_before, todo)))
        new = {}
        for n, best in res.items():
            cur = pk[n]['version']
            if not best or vkey(best) >= vkey(cur):
                continue
            if n in floors:
                caret, fl = floors[n]
                if not caret or vkey(best) < vkey(fl):
                    continue
            new[n] = best
        print(f'tur {rnd}: {len(new)} paket geri alındı:', new)
        if not new:
            break
        ov.update(new)
        write_overrides(ov)
        if not pub_get():
            print('pub get başarısız, bu tur geri alınıyor')
            for n in new:
                ov.pop(n, None)
            write_overrides(ov)
            pub_get()
            break
    print('SON OVERRIDE LİSTESİ:', ov)


main()
