"""Build data/kyc_chunks.json from the official text of the RBI (Commercial Banks - KYC) Directions, 2025."""
import json, re
t = open('md_full.txt').read()
t = re.sub(r'[ \t]+', ' ', t)
ms = list(re.finditer(r'\n(\d{1,2})\. ', t))
P = {}
for k, m in enumerate(ms):
    end = ms[k+1].start() if k+1 < len(ms) else len(t)
    P[int(m.group(1))] = t[m.end():end].strip()

CH = [(1,5,'Chapter I – Preliminary'),(6,15,'Chapter II – General'),(16,19,'Chapter III – Customer Acceptance Policy'),
      (20,20,'Chapter IV – Risk Management'),(21,22,'Chapter V – Customer Identification Procedure'),
      (23,29,'Chapter VI – CDD: Individuals'),(30,32,'Chapter VI – CDD: Sole proprietary firms'),
      (33,37,'Chapter VI – CDD: Legal entities'),(38,38,'Chapter VI – Beneficial owner'),
      (39,43,'Chapter VI – On-going due diligence'),(44,46,'Chapter VI – Enhanced due diligence'),
      (47,49,'Chapter VI – Simplified due diligence'),(50,51,'Chapter VII – Record management'),
      (52,55,'Chapter VIII – Reporting to FIU-IND'),(56,64,'Chapter IX – International obligations'),
      (65,79,'Chapter X – Other instructions'),(80,83,'Chapter XI – Repeal')]
def chapter(n):
    for a,b,c in CH:
        if a <= n <= b: return c
    return ''
# strip trailing chapter headings that leak into the end of a paragraph
def clean(s):
    s = re.sub(r'\n(Chapter [IVX]+ –[^\n]*|[A-F](\.\d)? [A-Z][^\n]{3,80})\s*$', '', s.strip())
    s = re.sub(r'(?<=\s)\d(?=[A-Z‘\'(])', '', s)  # footnote markers like "6Highly"
    return re.sub(r'\n{2,}', '\n', s).strip()

def title_of(n, body):
    first = body.split('\n')[0]
    m = re.match(r"([^:]{4,90}):", first)
    if m and n not in (5,): return m.group(1).strip()
    return first[:90].rstrip(' ,;:') + ('…' if len(first) > 90 else '')

chunks = []
for n, body in sorted(P.items()):
    body = clean(body)
    if n == 5:  # definitions: one chunk per defined term
        for m in re.finditer(r"\n?\(([ivx]+[a-z]?)\) ?(\d?)[‘'](.+?)[’']\s*(?:\((\w+)\))?", body):
            pass
        parts = re.split(r"\n(?=\((?:[ivx]+[a-z]?)\) ?\d?[‘'][^’']+[’'])", body)
        for p in parts:
            mm = re.match(r"\(([ivx]+[a-z]?)\) ?\d?[‘']([^’']+)[’']", p)
            term = mm.group(2) if mm else 'Definitions'
            ref = f"Para 5 – definition of ‘{term}’"
            chunks.append(dict(id=f"5-{len(chunks)}", para=5, ref=ref, title=f"Definition: {term}", chapter=chapter(5), text=p.strip()))
        continue
    subs = re.split(r"\n(?=\(\d{1,2}[A-Z]?\) )", body)
    head = title_of(n, body)
    if len(body) < 1800 or len(subs) == 1:
        chunks.append(dict(id=str(n), para=n, ref=f"Para {n}", title=head, chapter=chapter(n), text=body))
    else:
        intro = subs[0].strip()
        for s in subs[1:]:
            sm = re.match(r"\((\d{1,2}[A-Z]?)\)", s)
            sid = sm.group(1) if sm else '?'
            txt = (intro + '\n' + s.strip()) if len(intro) < 400 else s.strip()
            chunks.append(dict(id=f"{n}({sid})", para=n, ref=f"Para {n}({sid})", title=head, chapter=chapter(n), text=txt))
# split two definitions the generic pattern misses
fixed=[]
for c in chunks:
    if c['para']==5:
        for marker,term in [("\n(iv) Beneficial Owner (BO)","Beneficial Owner (BO)"),("\n(xix) A ‘Small Account'","Small Account")]:
            if marker in c['text']:
                a,b=c['text'].split(marker,1)
                fixed.append(dict(c,text=a.strip()))
                c=dict(c,id=c['id']+'b',ref=f"Para 5 – definition of ‘{term}’",title=f"Definition: {term}",text=marker.strip()+b)
    fixed.append(c)
chunks=fixed
json.dump(dict(source="Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025 (RBI/DOR/2025-26/169, DOR.AML.REC.No.88/14.01.002/2025-26, dated November 28, 2025), as updated on November 27, 2026",
               url="https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=13141", chunks=chunks),
          open('app/data/kyc_chunks.json','w'), ensure_ascii=False, indent=1)
print(len(chunks)); 
from collections import Counter
print(Counter(c['para'] for c in chunks).most_common(8))
for c in chunks[:3]+[x for x in chunks if x['para']==5][:12]: print(c['ref'],'|',c['title'][:70])
