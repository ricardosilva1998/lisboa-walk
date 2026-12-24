# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roof heights of all blocks and the tall things in the yards, one laser call per piece, kept in cache/tall_<piece>.npz (2 m grid of ground and surface)."""
import sys; sys.path.insert(0,'.'); sys.path.insert(0,'../../tools')
import numpy as np
from land import outline; from height import height
n=sys.argv[1]; x0,y0,x1,y1=outline(n).bounds; X,Y=np.meshgrid(np.arange(x0,x1,2.),np.arange(y0,y1,2.)); g,s=height(X.ravel(),Y.ravel()); np.savez_compressed(f'cache/tall_{n}.npz',x0=x0,y0=y0,g=g.reshape(X.shape).astype('f4'),s=s.reshape(X.shape).astype('f4')); print(n,X.shape,np.isnan(s).mean())
