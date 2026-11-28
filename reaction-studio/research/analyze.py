"""Analiză pe ~1000 de clipuri reale de la creatori din nișă: ce lungime, ce subiecte și ce titluri performează."""
import json, glob, statistics as st, re, collections
rows = []
for f in glob.glob('meta_*.json'):
    h = f[5:-5]
    try:
        d = json.load(open(f)) or {}
    except Exception:
        continue
    es = [e for e in (d.get('entries') or []) if e and e.get('view_count') is not None]
    if len(es) < 8:
        continue
    med = st.median([e['view_count'] for e in es]) or 1
    for e in es:
        rows.append(dict(h=h, id=e['id'], url=e.get('url'), dur=e.get('duration') or 0, views=e['view_count'],
                         rel=e['view_count'] / med, title=(e.get('title') or e.get('description') or '').replace('\n', ' ')))
print('videos:', len(rows), 'creators:', len({r['h'] for r in rows}))
for a, b in [(0, 10), (10, 15), (15, 20), (20, 30), (30, 45), (45, 60), (60, 90), (90, 600)]:
    rs = [r['rel'] for r in rows if a <= r['dur'] < b]
    if rs:
        print(f'dur {a:>3}-{b:<3}s n={len(rs):4d} median_rel={st.median(rs):.2f} share_over_2x={sum(1 for x in rs if x > 2) / len(rs):.2f}')
def words(t):
    return set(w.lower().strip('#.,!?…"\'') for w in t.split() if len(w) > 2)
out = [r for r in rows if r['rel'] >= 3]
rest = [r for r in rows if r['rel'] < 1]
co = collections.Counter(w for r in out for w in words(r['title']))
cr = collections.Counter(w for r in rest for w in words(r['title']))
print('outliers (>=3x account median):', len(out), 'of', len(rows))
lift = [(w, c, cr.get(w, 0)) for w, c in co.items() if c >= 3]
lift.sort(key=lambda x: -(x[1] / len(out)) / ((x[2] + 1) / len(rest)))
print('over-represented in outliers:', [w for w, _, _ in lift[:30]])
q = lambda rs, pat: sum(1 for r in rs if re.search(pat, r['title'])) / max(len(rs), 1)
print('laugh emoji: outliers %.2f rest %.2f' % (q(out, '[😂🤣💀😭]'), q(rest, '[😂🤣💀😭]')))
print('question:    outliers %.2f rest %.2f' % (q(out, r'\?'), q(rest, r'\?')))
print('POV/when:    outliers %.2f rest %.2f' % (q(out, r'(?i)\bpov\b|\bwhen\b'), q(rest, r'(?i)\bpov\b|\bwhen\b')))
json.dump(sorted(rows, key=lambda r: -r['rel']), open('videos.json', 'w'), ensure_ascii=False, indent=0)
print('\nTOP outliers:')
for r in sorted(rows, key=lambda r: -r['rel'])[:35]:
    print(f"{r['rel']:6.1f}x {r['views']:>9} {r['dur']:>4}s @{r['h']:<20} {r['title'][:70]}")
