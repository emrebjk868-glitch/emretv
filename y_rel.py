p='.github/workflows/build_tv.yml'
t=open(p).read()
L=t.split('\n')
i=next(k for k,l in enumerate(L) if 'upload-artifact' in l)
s=i
while not L[s].lstrip().startswith('- '): s-=1
d=' '*(len(L[s])-len(L[s].lstrip()))
n=[d+'- name: Release',d+'  env:',d+'    GH_TOKEN: ${{ github.token }}',d+'  run: |',d+'    gh release delete tv-latest -y --cleanup-tag || true',d+'    gh release create tv-latest build/app/outputs/flutter-apk/app-release.apk --title tv-latest --notes tv']
L[s:s]=n
j=next(k for k,l in enumerate(L) if 'upload-artifact' in l)
L.insert(j+1,d+'  continue-on-error: true')
t='\n'.join(L)
if 'permissions:' not in t:
    t=t.replace('\njobs:','\npermissions:\n  contents: write\n\njobs:',1)
open(p,'w').write(t)
