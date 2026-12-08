p='pubspec.yaml'; s=open(p).read()
if 'splash_ok' not in s:
    import re
    m=re.search(r'^([ \t]*)- assets/logo\.png[^\n]*$',s,re.M)
    if not m: raise SystemExit('pubspec: logo satiri bulunamadi')
    i=m.group(1)
    s=s[:m.end()]+f'\n{i}- assets/splash_ok.png\n{i}- assets/splash_yazi.png'+s[m.end():]
    open(p,'w').write(s)
print('TAMAM')
