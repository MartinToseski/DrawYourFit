import numpy as np
import sys

try:
    from vector_search import FashionIndexer
except Exception as e:
    print('import vector_search error:', e)
    sys.exit(1)

fi = FashionIndexer()
ok = fi.load_index()
print('load_index returned', ok)
if not getattr(fi, 'index', None):
    print('No index object present')
    sys.exit(0)
idx = fi.index
nt = getattr(idx, 'ntotal', None)
print('ntotal:', nt)
if nt is None:
    print('Index type has no ntotal attribute')
    sys.exit(0)

n = min(5, nt)
vecs = []
for i in range(n):
    try:
        v = idx.reconstruct(i)
        vecs.append(np.array(v))
    except Exception as e:
        print('reconstruct error for', i, e)
        break

print('vectors retrieved:', len(vecs))
for i, v in enumerate(vecs):
    flat = v.flatten()
    print(i, 'first5:', flat[:5].tolist())

if len(vecs) > 1:
    same = all(np.allclose(vecs[0], v) for v in vecs[1:])
    print('all vectors identical:', same)
else:
    print('not enough vectors to compare')
