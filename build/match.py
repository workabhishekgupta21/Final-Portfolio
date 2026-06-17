#!/usr/bin/env python3
import os, re, json, shutil, difflib

SRC = "/Users/abhishekgupta/Downloads/Universities Logo_s"
DEST = "/Users/abhishekgupta/abhishek-portfolio/assets/logos/colleges"
LIST = "/Users/abhishekgupta/abhishek-portfolio/build/colleges.txt"

STOP = {"university","institute","institutes","institution","institutions","college","colleges",
        "of","the","and","school","schools","group","management","technology","business","education",
        "for","studies","study","research","sciences","science","global","international","centre",
        "center","campus","powered","by","emversity","extraedge","deemed","to","be","pvt","ltd",
        "pgdm","mba","b","national","higher","educational","academy","faculty","professional","department",
        "engineering","hotel","hospitality","law","pharmacy","commerce","sports","degree","polytechnic",
        "animation","aviation","mass","communication","arts","film","television","dental","design","skills",
        "training","consulting","systems","applied","industrial","art"}

# college-name substring -> forced logo filename, or None to force a monogram fallback
OVERRIDE = {
    "renaissance university": "Renaissance University, Indore.png",
    "mit art, design and technology": "MIT- ADT University.png",
    "ami arham": "AMI.png",
    "adani institute": "Adani.png",
    "dr. mar theophilus": "DMTIMS.png",
    "nitte education trust": "NITTE.png",
    "rms business school": "RMS.png",
    "ramachandran international": "Ramachandra.png",
    "srm university delhi": "SRM UNIVERSITY SONIPAT.png",
    "runax institute of hotel": "Runex Institute of Hotel Management.png",
    "international institute of sports management": "IISM - International Institute of Sports & Management.png",
    # known false positives -> force clean monogram instead of a wrong logo
    "indus business academy": None,
    "apeejay school of management": None,
    "rvs college of engineering": None,
    "gopalan college of engineering": None,
    "the oxford college of engineering": None,
    "dangayach school of hotel": None,
    "maharana pratap group": None,
    "uid bangalore": None,
    "stadion institute of sports": None,
    "oriental group of institutes": None,
    "shivalik institute of management": None,
    "ies university": None,
    "bahra university": None,
}

def norm(s):
    s = s.lower()
    s = re.sub(r'\[[^\]]*\]', ' ', s)      # drop [ ... ]
    s = re.sub(r'\([^\)]*\)', ' ', s)      # drop ( ... )
    s = s.replace('&', ' and ')
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def core(s):
    toks = [t for t in norm(s).split() if t not in STOP and len(t) > 1]
    return toks

def slugify(s):
    s = norm(s)
    return re.sub(r'\s+', '-', s)[:60].strip('-')

def abbr_of(name):
    m = re.search(r'\[([^\]]+)\]', name)
    if m:
        a = re.sub(r'[^A-Za-z0-9]', '', m.group(1))
        if a:
            return a[:5].upper()
    toks = [t for t in core(name)]
    if not toks:
        toks = norm(name).split()
    return ''.join(t[0] for t in toks[:4]).upper() or name[:2].upper()

# index logo files
logos = []
for f in os.listdir(SRC):
    if not f.lower().endswith(('.png','.jpg','.jpeg','.webp')):
        continue
    stem = os.path.splitext(f)[0]
    compact = re.sub(r'[^a-z0-9]', '', stem.lower()).upper()
    logos.append({
        "file": f,
        "norm": norm(stem),
        "core": set(core(stem)),
        "compact": compact,
        "abbr": (re.search(r'\[([^\]]+)\]', stem).group(1).replace(' ','').upper() if re.search(r'\[([^\]]+)\]', stem) else None),
    })

LOGO_BY_FILE = {L["file"]: L for L in logos}

def best_match(name):
    n = norm(name)
    nc = set(core(name))
    ab = abbr_of(name)
    # 0 manual override
    nlow = name.lower()
    for key, val in OVERRIDE.items():
        if key in nlow:
            if val is None:
                return None, 0.0, "override-monogram"
            return LOGO_BY_FILE.get(val), 0.99, "override"
    # 1 exact normalized
    for L in logos:
        if L["norm"] == n and n:
            return L, 1.0, "exact"
    # 2 abbr match (both have explicit abbr) — require >=1 core token overlap to avoid collisions
    cab = re.search(r'\[([^\]]+)\]', name)
    cabn = cab.group(1).replace(' ','').upper() if cab else None
    if cabn:
        for L in logos:
            if L["abbr"] and L["abbr"] == cabn and (not nc or not L["core"] or len(nc & L["core"]) >= 1):
                return L, 0.97, "abbr"
    # 2b abbreviation-as-filename (e.g. BMU.png, IIHMR.png); need >=3 chars to avoid collisions
    cand_abbr = cabn or ab
    if cand_abbr and len(cand_abbr) >= 3:
        for L in logos:
            if L["compact"] == cand_abbr:
                return L, 0.95, "abbr-file"
    # 3 token jaccard + seq ratio
    best, bs, how = None, 0.0, ""
    for L in logos:
        if not nc or not L["core"]:
            jac = 0.0
        else:
            jac = len(nc & L["core"]) / len(nc | L["core"])
        seq = difflib.SequenceMatcher(None, n, L["norm"]).ratio()
        # require meaningful token overlap to avoid false positives
        overlap = len(nc & L["core"])
        score = 0.6*jac + 0.4*seq
        if overlap >= 1 and score > bs:
            best, bs, how = L, score, f"fuzzy({overlap}tok,{score:.2f})"
    if best and bs >= 0.5:
        return best, bs, how
    return None, 0.0, "none"

if os.path.isdir(DEST):
    shutil.rmtree(DEST)
os.makedirs(DEST, exist_ok=True)
colleges = []
used = {}
matched = unmatched = 0
report = []
with open(LIST) as fh:
    names = [ln.strip() for ln in fh if ln.strip()]

# dedupe preserving order
seen = set(); uniq = []
for nm in names:
    k = nm.lower()
    if k not in seen:
        seen.add(k); uniq.append(nm)

for name in uniq:
    L, score, how = best_match(name)
    abbr = abbr_of(name)
    entry = {"name": name, "abbr": abbr}
    if L and how != "none":
        slug = slugify(name)
        # ensure unique dest filename
        base = slug; i = 2
        while slug in used and used[slug] != L["file"]:
            slug = f"{base}-{i}"; i += 1
        used[slug] = L["file"]
        ext = os.path.splitext(L["file"])[1].lower()
        dest_name = f"{slug}{ext}"
        shutil.copy2(os.path.join(SRC, L["file"]), os.path.join(DEST, dest_name))
        entry["logo"] = dest_name
        matched += 1
        report.append(f"OK   [{score:.2f} {how}] {name}  <=  {L['file']}")
    else:
        entry["logo"] = None
        unmatched += 1
        report.append(f"MISS                {name}  (abbr {abbr})")
    colleges.append(entry)

with open("/Users/abhishekgupta/abhishek-portfolio/build/colleges_data.json","w") as fh:
    json.dump(colleges, fh, indent=0, ensure_ascii=False)

used_files = set(used.values())
unused = sorted(L["file"] for L in logos if L["file"] not in used_files)
print(f"TOTAL {len(colleges)}  MATCHED {matched}  MISSING {unmatched}")
print(f"UNUSED LOGO FILES ({len(unused)}):")
print("\n".join("   "+u for u in unused))
print("="*70)
print("\n".join(report))
