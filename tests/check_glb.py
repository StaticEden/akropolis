"""Every glb: no stray vertices, no NaN. python3 tests/check_glb.py [limit metres]"""
import json,struct,sys,glob,numpy as np
bad=0
for f in sorted(glob.glob('assets/models/**/*.glb',recursive=True)):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bn=b[28+n:]
    lim=3.2 if '/gear/' in f or '/characters/' in f or '/cosmetics/' in f or '/weapons/' in f or '/pets/' in f else 400
    for m in j.get('meshes',[]):
        for p in m['primitives']:
            for t in [p['attributes']]+p.get('targets',[]):
                if 'POSITION' not in t: continue
                a=j['accessors'][t['POSITION']]
                if 'bufferView' not in a: continue
                v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0)
                P=np.frombuffer(bn,'<f4',a['count']*3,o)
                if not np.isfinite(P).all() or np.abs(P).max()>lim: bad+=1; print('BAD',f,m['name'],float(np.nanmax(np.abs(P))))
print('glb check:', 'OK' if not bad else f'{bad} bad'); sys.exit(bad>0)
