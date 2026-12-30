"""Run the battery and print every failure plus a summary. Usage: python tests/run_battery.py [-v]"""
import sys, re, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import answer
from tests.battery import CASES

def first_para(part):
    refs = part.get("refs") or []
    if not refs:
        return None
    m = re.match(r"Para (\d+)", refs[0]["ref"])
    return int(m.group(1)) if m else None

def all_paras(part):
    out = set()
    for r in part.get("refs") or []:
        m = re.match(r"Para (\d+)", r["ref"])
        if m:
            out.add(int(m.group(1)))
    return out

def ok(part, exp):
    for alt in exp.split("|"):
        if alt.startswith("card:"):
            if part.get("card_id") == alt[5:]:
                return True
        elif alt.startswith("para:"):
            if part.get("kind") == "circular" and (first_para(part) == int(alt[5:]) or int(alt[5:]) in all_paras(part)):
                return True
        elif alt == "circular":
            if part.get("kind") == "circular":
                return True
        elif part.get("kind") == alt:
            return True
    return False

def main(verbose=False):
    fails, n = [], 0
    for q, exp in CASES:
        n += 1
        r = answer(q)
        parts = r["parts"]
        got = [(p.get("card_id") or p["kind"]) + (f"[{first_para(p)}]" if p["kind"] == "circular" and not p.get("card_id") else "") for p in parts]
        good = len(parts) == len(exp) and all(ok(p, e) for p, e in zip(parts, exp))
        norm = lambda x: re.sub(r"[^a-z0-9 ]", "", x.lower())
        if q and not all(norm(p.get("question", "")) in norm(q) for p in parts):
            good = False
            got.append("QUESTION-TEXT-MISMATCH")
        if not good:
            fails.append((q, exp, got))
        if verbose:
            print(("PASS " if good else "FAIL ") + q[:70], "->", got)
    for q, exp, got in fails:
        print(f"FAIL: {q!r}\n      expected {exp}\n      got      {got}")
    print(f"\n{n - len(fails)}/{n} passed")
    return len(fails)

if __name__ == "__main__":
    sys.exit(1 if main("-v" in sys.argv) else 0)
