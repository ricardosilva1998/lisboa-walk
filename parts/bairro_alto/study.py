# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our box and laser grid for the borrowed ground scripts (parts/alfama/simple.py, parts/mouraria/floors.py import this name)."""
import pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
X0, X1, Y0, Y1, STEP = -760, -310, -260, 220, .5
def scan(kind='ground'): return np.load(HERE / 'cache/scan.npz')[kind]
def at(a, x, y):      # bilinear
    i, j = np.clip((np.asarray(y, float) - Y0)/STEP, 0, a.shape[0] - 1.001), np.clip((np.asarray(x, float) - X0)/STEP, 0, a.shape[1] - 1.001); k, l = i.astype(int), j.astype(int); u, v = i - k, j - l
    return a[k, l]*(1-u)*(1-v) + a[k+1, l]*u*(1-v) + a[k, l+1]*(1-u)*v + a[k+1, l+1]*u*v
