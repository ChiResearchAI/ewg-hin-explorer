"""
Convergence Excess, Stage 1 of the Critical List methodology,
run against East-West Gateway's own published Regional Corridors
priority list (Action Plan pages 65-70).

The question the single ranked list cannot answer: which corridors
carry more convergence of risk factors than their severity rank
predicts? Those are the corridors a severity-ordered list buries.

Method, stated plainly:
  1. Rank all 96 corridors by published weighted KSI per year per mile.
  2. Cut them into 10 equal-count bins. The bin is the control for
     severity, so nothing below compares a high-severity corridor
     against a low-severity one.
  3. Inside each bin, measure the empirical rate at which each of the
     nine other Top 10 percent lists appears. This is observed
     frequency in the Council's own table, not an assumption.
  4. A corridor's EXPECTED appearance count is the sum of its own
     bin's nine rates.
  5. CONVERGENCE EXCESS = observed appearances minus expected.

No crash data is used beyond what the Council published. No
reduction is estimated. Nothing is modelled.
"""
import json

TAGS = ["Pedestrian", "Bicycle", "Underserved", "Speeding", "Fail to Yield",
        "Improper Lane Use", "Alcohol/Drug", "Distraction", "Unbelted"]

data = json.load(open('lists.json'))
corr = [c for c in data['corridors'] if c['county']]
for c in corr:
    c['score'] = float(c['score'])

corr.sort(key=lambda c: c['score'], reverse=True)

N_BINS = 10
n = len(corr)
for i, c in enumerate(corr):
    c['bin'] = min(int(i * N_BINS / n), N_BINS - 1)

# Step 3: empirical appearance rate per bin per list
rates = {}
for b in range(N_BINS):
    members = [c for c in corr if c['bin'] == b]
    rates[b] = {}
    for t in TAGS:
        hits = sum(1 for c in members if t in c['tags'])
        rates[b][t] = hits / len(members) if members else 0.0

# Steps 4 and 5
for c in corr:
    c['observed'] = len(c['tags'])
    c['expected'] = sum(rates[c['bin']][t] for t in TAGS)
    c['excess']   = c['observed'] - c['expected']

print(f'corridors analysed: {n}   bins: {N_BINS}   '
      f'bin sizes: {min(sum(1 for c in corr if c["bin"]==b) for b in range(N_BINS))}'
      f'-{max(sum(1 for c in corr if c["bin"]==b) for b in range(N_BINS))}')
print()
print('Per-bin appearance rates (mean lists per corridor):')
for b in range(N_BINS):
    members = [c for c in corr if c['bin'] == b]
    lo = min(c['score'] for c in members); hi = max(c['score'] for c in members)
    print(f'  bin {b}: score {lo:.2f}-{hi:.2f}  n={len(members):>2}  '
          f'expected lists={sum(rates[b][t] for t in TAGS):.2f}')
print()

ranked = sorted(corr, key=lambda c: c['excess'], reverse=True)
print('TOP 12 BY CONVERGENCE EXCESS')
print(f'{"KSI rank":>8} {"score":>6} {"obs":>4} {"exp":>5} {"excess":>7}  corridor')
for c in ranked[:12]:
    print(f'{c["rank"]:>8} {c["score"]:>6.2f} {c["observed"]:>4} {c["expected"]:>5.2f} '
          f'{c["excess"]:>+7.2f}  {c["name"]} ({c["extents"]}) — {c["county"]}')
print()
print('Corridors ranked 50 or lower on the published list that nonetheless')
print('show positive convergence excess — the list the Council has not seen:')
buried = [c for c in ranked if int(c['rank']) >= 50 and c['excess'] > 0]
for c in buried[:10]:
    print(f'  published rank {c["rank"]:>3}  excess {c["excess"]:>+5.2f}  '
          f'{c["name"]} ({c["extents"]}) — {c["county"]}')

json.dump(ranked, open('critical_real.json','w'), indent=1)
