"""
Rigorous reconciliation.

The Council prints length to two decimals, so a printed 2.34 stands for a true
length anywhere in [2.335, 2.345). A row reconciles if SOME admissible length
in that interval produces the published score, once the score's own two-decimal
rounding is allowed for. That is the fair test; a point comparison against the
printed midpoint is not.
"""
import json

def interval_reconciles(fatal, si, printed_len, published):
    if printed_len is None:
        return None
    weighted = 1.5 * fatal + si
    lo_len = printed_len - 0.005
    hi_len = printed_len + 0.005
    score_hi = weighted / 5 / lo_len      # shorter length -> higher rate
    score_lo = weighted / 5 / hi_len
    # the published value is itself rounded to 2 dp
    return (score_lo - 0.005) <= published <= (score_hi + 0.005)

d = json.load(open('lists.json'))

def run(key, label):
    ok = 0; bad = []; nolen = 0
    for r in d[key]:
        if not r['county']: continue
        f = int(r['fatal']); si = int(r['si'])
        L = r['length']; s = float(r['score'])
        if L is None:
            nolen += 1; bad.append((r, None)); continue
        res = interval_reconciles(f, L and si, L, s) if False else interval_reconciles(f, si, L, s)
        if res: ok += 1
        else: bad.append((r, (1.5*f+si)/5/s))
    print(f'{label}: {ok} reconcile, {len(bad)} do not (of which {nolen} have no printed length)')
    for r, implied in bad:
        L = r['length']
        calc = (1.5*int(r['fatal'])+int(r['si']))/5/L if L else None
        print(f"   rank {str(r['rank']):>3}  pub {float(r['score']):.2f}  "
              f"calc {('%.3f'%calc) if calc else '  —  '}  printed L "
              f"{('%.2f'%L) if L else ' — '}  implied L {('%.3f'%implied) if implied else ' — '}"
              f"   {r['name']}")
    return ok, bad

c_ok, c_bad = run('corridors', 'Regional corridors')
print()
i_ok, i_bad = run('interstate', 'Regional interstate corridors')
print()

# intersections: exact integer arithmetic, no division, no tolerance needed
ok = 0; bad = 0
for r in d['intersections']:
    if not r['county']: continue
    if abs((1.5*int(r['fatal']) + int(r['si'])) - float(r['score'])) < 1e-9: ok += 1
    else: bad += 1
print(f'Regional intersections: {ok} reconcile exactly, {bad} do not (exact test, no tolerance)')

total_ok = c_ok + i_ok + ok
total = total_ok + len(c_bad) + len(i_bad) + bad
print(f'\nTOTAL: {total_ok} of {total} scored rows reconcile')
