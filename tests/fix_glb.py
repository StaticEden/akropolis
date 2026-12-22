"""Moves stray vertices (decimation blow-ups) onto a neighbour in the same triangle. python3 tests/fix_glb.py file.glb ..."""
import json,struct,sys,numpy as np
for f in sys.argv[1:]:
    raw=bytearray(open(f,'rb').read()); n=struct.unpack('<I',raw[12:16])[0]; j=json.loads(raw[20:20+n]); base=28+n; fixed=0
    def view(i,cols,dt):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=base+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(raw,dt,a['count']*cols,o).reshape(-1,cols)
    for m in j['meshes']:
        for p in m['primitives']:
            P=view(p['attributes']['POSITION'],3,'<f4'); bad=~np.isfinite(P).all(1)|(np.abs(P).max(1)>3.2)
            if not bad.any(): continue
            ia=j['accessors'][p['indices']]; I=view(p['indices'],1,{5123:'<u2',5125:'<u4'}[ia['componentType']]).reshape(-1,3)
            for k in np.where(bad)[0]:
                t=I[(I==k).any(1)].ravel(); good=[x for x in t if not bad[x]]; P[k]=P[good[0]] if good else P[~bad][0]; fixed+=1
            a=j['accessors'][p['attributes']['POSITION']]; a['min']=[float(x) for x in P.min(0)]; a['max']=[float(x) for x in P.max(0)]
    if fixed:
        js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); out=raw[:12]+struct.pack('<I',len(js))+b'JSON'+js+raw[20+n:]; out[8:12]=struct.pack('<I',len(out)); open(f,'wb').write(out)
    print(f,'moved',fixed)
