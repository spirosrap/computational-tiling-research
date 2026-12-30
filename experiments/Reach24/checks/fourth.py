"""Propagate and geometrically refute compatible fourth-layer prefixes."""
from obstruction import *
from functools import cache
@lru_cache(maxsize=600000)
def relative(a,b):return compose(inverse(a),b)
@lru_cache(maxsize=400000)
def action(g,h):return compose(g,h)
def norm(P):
 a,b,_=map(min,zip(*P));return frozenset((x-a,y-b,k)for x,y,k in P)
