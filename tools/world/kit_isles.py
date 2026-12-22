"""Turns out/<map>/isles.npz into assets/models/world/<map>/isles.glb. blender -b --python kit_isles.py -- skylands"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit_lib as K, numpy as np, bpy
m=sys.argv[sys.argv.index('--')+1]; K.reset(); d=np.load(f'{K.OUT}/{m}/isles.npz'); objs=[]
for n in sorted({k[:-2] for k in d.files}):
    V,N,F=d[n+'_V'],d[n+'_N'],d[n+'_F']; b=K.B(1); b.raw(np.stack([V[:,0],-V[:,2],V[:,1]],1),np.stack([N[:,0],-N[:,2],N[:,1]],1),[tuple(f) for f in F.tolist()],(1,1,1),slot='Terrain'); objs.append(b.mesh(n,ao=False))
K.DST+='/'+m; K.export('isles',objs); print('isles',len(objs))
