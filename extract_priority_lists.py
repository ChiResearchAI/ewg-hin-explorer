import pypdf, re, json

reader = pypdf.PdfReader('/root/ewg/pdf/Gateway-to-Safer-Roadways-June2024.pdf')

COUNTIES = ["City of St. Louis", "St. Louis County", "St. Charles",
            "St. Clair", "Madison", "Jefferson", "Franklin", "Monroe"]
TAGS = ["Pedestrian", "Bicycle", "Underserved", "Speeding", "Fail to Yield",
        "Improper Lane Use", "Alcohol/Drug", "Distraction", "Unbelted"]

def raw(pages):
    parts = []
    for i in pages:
        t = reader.pages[i].extract_text() or ''
        t = re.sub(r'Gateway to Safer Roadways Safety Analysis / Page \d+', '', t)
        parts.append(t)
    return '\n'.join(parts)

def tidy(s):
    return re.sub(r'\s+', ' ', s).strip(' ,;')

def split_name_extents(chunk):
    """Use the PDF's own cell line breaks: name is the first line, extents follow."""
    lines = [tidy(x) for x in chunk.split('\n') if tidy(x)]
    if not lines:
        return '', ''
    joined = ' '.join(lines)
    if ' to ' not in joined:
        return joined, ''
    # the extents cell is the run of lines that contains " to "
    for k in range(len(lines)):
        if ' to ' in ' '.join(lines[k:]):
            name = tidy(' '.join(lines[:k])) if k > 0 else ''
            ext  = tidy(' '.join(lines[k:]))
            if name:
                return name, ext
            break
    # fall back: break before the token group preceding " to "
    i = joined.find(' to ')
    before = joined[:i].split()
    SUF = {'Ave','St','Rd','Dr','Blvd','Cir','Ln','Pkwy','Way','Ct','Ter','Hwy',
           'Pl','Row','Rte','Expy','Bridge','Line','Entrance','Park'}
    cut = len(before)
    for j in range(len(before) - 1, 0, -1):
        if before[j].strip('/,') in SUF:
            cut = j - 1
            break
    return tidy(' '.join(before[:cut])), tidy(joined[len(' '.join(before[:cut])):])

def find_len_county(chunk):
    for c in COUNTIES:
        m = re.search(r'(\d+\.\d{1,2})\s*\n?\s*' + re.escape(c) + r'\b', chunk)
        if m:
            return float(m.group(1)), c, m.start()
    for c in COUNTIES:
        m = re.search(re.escape(c) + r'\b', chunk)
        if m:
            return None, c, m.start()
    return None, None, len(chunk)

def parse_scored(pages, pattern, fields):
    text = raw(pages)
    marks = list(pattern.finditer(text))
    out = []
    for n, m in enumerate(marks):
        start = m.end()
        end = marks[n + 1].start() if n + 1 < len(marks) else len(text)
        body = text[start:end]
        length, county, cut = find_len_county(body)
        head = body[:cut]
        name, ext = split_name_extents(head)
        tail = tidy(body[cut:])
        tags = [t for t in TAGS if t in tail]
        rec = dict(zip(fields, m.groups()))
        rec.update(name=name, extents=ext, length=length, county=county, tags=tags)
        out.append(rec)
    return out

# ---- 1. Regional corridors
CORR_RE = re.compile(r'(?<![\d.])(\d{1,3})\s+(\d+\.\d+)\s+\((\d+)\)\s+\[(\d+)\]')
corridors = parse_scored([64,65,66,67,68,69], CORR_RE, ['rank','score','fatal','si'])

# ---- 2. Regional intersections (no rank column, no length)
INT_RE = re.compile(r'(?<![\d.])(\d+(?:\.\d+)?)\s+\((\d+)\)\s+\[(\d+)\]')
intersections = parse_scored([71,72,73,74], INT_RE, ['score','fatal','si'])

# ---- 3. Regional hot spots (score only, no fatal/SI breakdown)
HOT_RE = re.compile(r'(?<![\d.])(\d{1,3})\s+(\d+(?:\.\d+)?)\s+(?=[A-Z])')
hotspots = parse_scored([76,77], HOT_RE, ['rank','score'])

# ---- 4. Regional pedestrian corridors
PED_RE = re.compile(r'(?<![\d.])(\d{1,3})\s+(\d+\.\d+)\s+(?=[A-Z])')
peds = parse_scored([79,80,81], PED_RE, ['rank','score'])

# ---- 5. Regional interstate corridors
ints = parse_scored([83], CORR_RE, ['rank','score','fatal','si'])

for nm, rows in [('corridors',corridors),('intersections',intersections),
                 ('hotspots',hotspots),('pedestrian',peds),('interstate',ints)]:
    named = sum(1 for r in rows if r['name'])
    cty   = sum(1 for r in rows if r['county'])
    print(f'{nm:>14}: {len(rows):>3} rows | named {named:>3} | county {cty:>3}')

json.dump(dict(corridors=corridors, intersections=intersections, hotspots=hotspots,
               pedestrian=peds, interstate=ints), open('lists.json','w'), indent=1)

print()
for r in corridors[:3]:
    print(' C', r['rank'], r['score'], '|', r['name'], '|', r['extents'], '|', r['county'])
for r in intersections[:3]:
    print(' I', r['score'], '|', r['name'], '|', r['county'])
for r in peds[:3]:
    print(' P', r['rank'], r['score'], '|', r['name'], '|', r['extents'])
for r in ints[:3]:
    print(' X', r['rank'], r['score'], '|', r['name'], '|', r['extents'])
for r in hotspots[:3]:
    print(' H', r['rank'], r['score'], '|', r['name'], '|', r['extents'])
