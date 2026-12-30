"""
KYC Circular Desk - the answering engine.

A LangChain pipeline (LCEL) that answers staff questions on the
Reserve Bank of India (Commercial Banks - Know Your Customer) Directions, 2025.

    question
      -> split into parts            (a mixed question becomes two or three parts)
      -> route each part             (circular / other banking / general / small talk / misuse / ...)
      -> retrieve from the circular  (BM25 retriever over the paragraph-level chunks + plain-language answer cards)
      -> compose the reply           (plain-language answer + the exact paragraph it rests on)

No language model writes the answers, so the desk cannot invent a rule:
every answer about the circular quotes the paragraph it comes from.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_core.runnables import RunnableLambda
from rank_bm25 import BM25Okapi

from data.answer_cards import CARDS

HERE = Path(__file__).parent
KB = json.loads((HERE / "data" / "kyc_chunks.json").read_text(encoding="utf-8"))
SOURCE, SOURCE_URL = KB["source"], KB["url"]
CHUNKS = KB["chunks"]
for _c in CHUNKS:  # drop footnote markers copied from the RBI web page, e.g. "6Highly Suspicious"
    _c["text"] = re.sub(r"(?m)^\d(?=[A-Z][a-z])", "", _c["text"])
    _c["title"] = re.sub(r"^\d(?=[A-Z][a-z])", "", _c["title"])
BY_REF = {c["ref"]: c for c in CHUNKS}
# Explanations and provisos are often where the decisive line sits, so each "Explanation N:" also gets its own reference
for _c in list(CHUNKS):
    for _m in re.finditer(r"Explanation (\d+):(.*?)(?=\nExplanation \d+:|\Z)", _c["text"], flags=re.S):
        _ref = f"Para {_c['para']}, Explanation {_m.group(1)}"
        BY_REF.setdefault(_ref, dict(_c, ref=_ref, text=("Explanation " + _m.group(1) + ":" + _m.group(2)).strip()))

BOOK_TITLE = "Python for Bankers and Finance Professionals"
BOOK_URL = "https://store.pothi.com/book/pushpraj-singh-python-bankers-finance-professionals/"

# ----------------------------------------------------------------------------- text helpers
STOP = set("""a an the of to in on for and or is are was were be been being do does did can could shall should will would may might
must i me my we our you your he she it its they them their this that these those what which who whom whose when where why how
with as by at from about into over under than then so if not no yes please tell explain kindly sir madam maam dear hi hello
there here any all some just also very much many more most such only own same too s t don't im i'm let's give know need want""".split())

TYPOS = {"docs": "documents", "doc": "document", "acct": "account", "acc": "account", "a/c": "account", "opn": "open",
         "reqd": "required", "benificial": "beneficial", "beneficiary owner": "beneficial owner", "aadhar": "aadhaar",
         "adhaar": "aadhaar", "adhar": "aadhaar", "kyc's": "kyc", "custmer": "customer", "costumer": "customer", "hgih": "high",
         "documnets": "documents", "documets": "documents", "updation": "updation", "updation": "updation", "kitne": "how many",
         "saal": "years", "rakhne": "keep", "karna": "do", "kab": "when", "chahiye": "needed", "plz": "please", "pls": "please",
         "kya": "what", "hota": "is", "hai": "is", "hain": "are", "ke": "", "liye": "for", "kaise": "how", "kaun": "who",
         "kitna": "how much", "kitni": "how many", "batao": "tell", "bataiye": "tell", "kholna": "open", "khata": "account",
         "khulega": "open", "zaroori": "mandatory", "jaruri": "mandatory", "frozen": "freeze"}

def fix_typos(text: str) -> str:
    return re.sub(r"[a-z/']+", lambda m: TYPOS.get(m.group(0), m.group(0)), text.lower())

def tokens(text: str) -> List[str]:
    text = fix_typos(text).replace("e-kyc", "ekyc").replace("re-kyc", "rekyc").replace("v-cip", "vcip").replace("₹", " rs ")
    text = re.sub(r"(\d),(\d)", r"\1\2", text)
    return [w for w in re.findall(r"[a-z0-9]+", text) if w not in STOP]

def stem(w: str) -> str:
    if len(w) == 4 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    for suf in ("ings", "ing", "ies", "ied", "ed", "es", "s"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)] + ("y" if suf in ("ies", "ied") else "")
    return w

def norm_tokens(text: str) -> List[str]:
    return [stem(w) for w in tokens(text)]

# Banking words people use  ->  the words the Direction uses
SYNONYMS = [
    (r"\bre ?-?kyc\b|\bkyc (update|updation|renewal|refresh)\b|\bupdat\w* (my |the )?kyc\b|\brenew\w* kyc\b", "periodic updation"),
    (r"\bvideo ?kyc\b|\bv ?kyc\b|\bvideo call\b|\bvideo based\b|\bvcip\b", "vcip video based customer identification process"),
    (r"\b(id|identity|address|photo) ?(proof|document)s?\b|\bwhich documents\b|\b(what|which) documents? (are|is) (required|needed|accepted)\b", "officially valid document ovd identity address"),
    (r"\b(ration|school|college|student|office|employee|aadhaar|voter|job) (id )?cards?\b|\bid cards?\b|\butility bills?\b", "officially valid document ovd"),
    (r"\b(what|which) (documents?|docs?|papers?)\b", "documents individual account opening cdd"),
    (r"\bcheques?\b.{0,25}\b(months?|old|dated)\b", "three months cheque"),
    (r"\bpml ?a?\b|\bprevention of money laundering\b", "act pml act"),
    (r"\bnothing (has )?changed\b|\bno change\b|\bsame (address|details)\b", "self declaration no change periodic updation"),
    (r"\bmask\w*\b|\bredact\w*\b|\bblack(ed)? out\b|\bhide (the )?aadhaar\b", "redacts blacks out aadhaar number"),
    (r"\bubo\b|\bultimate (beneficial )?owner\b|\breal owner\b", "beneficial owner"),
    (r"\bpoliticians?\b|\bministers?\b|\b(mp|mla)s?\b|\bpolitically\b", "politically exposed person pep"),
    (r"\bckyc\b|\bkyc (number|no|id)\b|\bkin\b|\bkyc identifier\b|\bcersai\b", "ckycr central kyc records registry kyc identifier"),
    (r"\bno pan\b|\bwithout pan\b|\bdon'?t have (a )?pan\b|\bpan card\b", "pan form 60"),
    (r"\b(no|without) (any )?address proof\b", "small account"),
    (r"\bno (id|documents?|ovd|proof)\b|\bwithout (any )?(id|documents?|proof)\b|\bbasic account\b|\bno kyc documents\b", "small account"),
    (r"\botp\b", "otp based ekyc aadhaar"),
    (r"\bonline account\b|\bopen\w* (an )?account online\b|\bdigital(ly)? onboard\w*\b|\bremote\w*\b|\bwithout visiting\b|\bdigilocker\b", "non face to face"),
    (r"\bretention\b|\bpreserv\w*\b|\bhow long\b.*\b(keep|store|record)\w*|\bkeep\w* records?\b", "records preserve five years"),
    (r"\bproprietor\w*\b|\bsole trader\b|\bshop ?keeper\b|\bshop owner\b", "sole proprietary firm proof of business"),
    (r"\bpvt\.? ?ltd\b|\bprivate limited\b|\bcorporate account\b", "company"),
    (r"\bmule\w*\b", "money mule debit hold suspicious"),
    (r"\bfreez\w*\b|\bfrozen\b|\bblock\w* (my |the )?account\b|\baccount (is )?blocked\b|\bcan'?t withdraw\b", "debit hold highly suspicious"),
    (r"\bnri\b|\bnon.?resident\b|\bpio\b", "nri pio certified copy"),
    (r"\b18 years\b|\bturns? 18\b|\bbecom\w* (a )?major\b|\battain\w* majority\b", "minor major"),
    (r"\bsuspicious\b|\bstr\b", "suspicious transaction report fiu"),
    (r"\bctr\b|\bcash transaction report\b", "cash transaction report fiu"),
    (r"\bstale\b|\bold cheque\b|\bcheque validity\b", "three months cheque"),
    (r"\bdd\b|\bdemand drafts?\b|\bpay orders?\b", "demand draft"),
    (r"\bselfie\b|\blive photo\b", "live photo digital kyc"),
    (r"\bsanction\w* list\b|\bterror\w*\b|\bunsc\b", "sanctions uapa unsc"),
    (r"\bgst\b", "gst goods and services tax"),
    (r"\budyam\b|\bmsme registration\b", "udyam registration certificate"),
    (r"\b50k\b|\b50 ?thousand\b", "50000"),
    (r"\b1 lakh\b|\bone lakh\b|\b100000\b", "one lakh"),
]

ENTITY = r"\b(proprietor\w*|company|companies|partnership|firm|trust|society|association|nri|pio|student|shg|self help|minor|prisoner|pep|politically)\b"

def expand(q: str) -> str:
    has_entity = re.search(ENTITY, q, flags=re.I)
    extra = [rep for pat, rep in SYNONYMS if re.search(pat, q, flags=re.I) and not (has_entity and (rep.startswith("officially valid") or rep.startswith("documents individual")))]
    return q + " " + " ".join(extra)

# ----------------------------------------------------------------------------- the retriever (LangChain)
class CircularRetriever(BaseRetriever):
    """BM25 over the paragraph-level chunks of the Direction, returned as LangChain Documents."""
    k: int = 4

    def _get_relevant_documents(self, query: str, *, run_manager: CallbackManagerForRetrieverRun) -> List[Document]:
        return [d for d, _ in search_chunks(query, self.k)]

_chunk_docs = [norm_tokens(c["title"] + " " + c["title"] + " " + c["text"]) for c in CHUNKS]
_bm25 = BM25Okapi(_chunk_docs)

def search_chunks(query: str, k: int = 4):
    qt = norm_tokens(expand(query))
    if not qt:
        return []
    scores = _bm25.get_scores(qt)
    order = sorted(range(len(CHUNKS)), key=lambda i: -scores[i])[:k]
    out = []
    for i in order:
        c = CHUNKS[i]
        out.append((Document(page_content=c["text"], metadata={k2: c[k2] for k2 in ("ref", "title", "chapter", "para")}), float(scores[i])))
    return out

# Answer cards: matched on the many ways a question is asked
_card_texts = [" ".join(c["q"]) + " " + c["title"] for c in CARDS]
_card_tok = [norm_tokens(t) for t in _card_texts]
_card_bm25 = BM25Okapi(_card_tok)
_idf = {}
_N = len(CARDS)
for doc in _card_tok:
    for w in set(doc):
        _idf[w] = _idf.get(w, 0) + 1
_idf = {w: math.log((_N + 1) / (n + 0.5)) for w, n in _idf.items()}

def _cos(a: List[str], b: List[str]) -> float:
    from collections import Counter
    ca, cb = Counter(a), Counter(b)
    num = sum(ca[w] * cb[w] * _idf.get(w, 1.0) ** 2 for w in ca if w in cb)
    da = math.sqrt(sum((v * _idf.get(w, 1.0)) ** 2 for w, v in ca.items()))
    db = math.sqrt(sum((v * _idf.get(w, 1.0)) ** 2 for w, v in cb.items()))
    return num / (da * db) if da and db else 0.0

_card_q_tok = [[norm_tokens(x) for x in c["q"]] for c in CARDS]
_card_vocab = [set(w for t in toks for w in t) | set(norm_tokens(c["title"] + " " + c["answer"])) for c, toks in zip(CARDS, _card_q_tok)]
_chunk_idf = _bm25.idf

def match_card(query: str):
    """Best answer card: cosine against the ways the question is asked, scaled by how much of the
    question's meaning (idf weight) the card actually covers."""
    qt = norm_tokens(expand(query))
    if not qt:
        return None, 0.0
    qset = set(norm_tokens(query)) or set(qt)
    wsum = sum(max(_chunk_idf.get(w, 2.0), 0.2) for w in qset)
    best, best_s = None, 0.0
    for card, toks, vocab in zip(CARDS, _card_q_tok, _card_vocab):
        cos = max(_cos(qt, t) for t in toks)
        cover = sum(max(_chunk_idf.get(w, 2.0), 0.2) for w in qset if w in vocab) / wsum if wsum else 0
        s = cos * (0.35 + 0.65 * cover)
        if s > best_s:
            best, best_s = card, s
    return best, best_s

# ----------------------------------------------------------------------------- routing vocabulary
KYC_TERMS = set(norm_tokens("""kyc ekyc rekyc cdd edd ovd aadhaar uidai pan form 60 passport voter driving licence license nrega npr
officially valid document identity address proof customer due diligence beneficial owner ubo pep politically exposed risk categorisation
categorization periodic updation vcip video digital otp ckycr ckyc cersai identifier small account minor major nri pio foreign student fpi
shg self help group proprietor proprietary partnership company trust society association records retention preserve str ctr fiu
suspicious money laundering laundering aml cft terrorist financing sanctions uapa unsc wmd wire transfer demand draft ucic fatca crs mule
debit hold cheque cheques third party walk walkin structuring designated director principal officer customer acceptance benami joint
introduction introducer gst udyam digilocker document documents utility bill onboarding onboard account accounts opening open savings
current deposit verification verify photograph photo signature thumb impression prisoner jail correspondent shell bank secrecy
confidential cross selling ongoing monitoring transaction transactions alert alerts circular direction directions master rbi reserve
paragraph para clause compliance non face kyc's officials positive confirmation contact point""")) | {"kyc", "ekyc", "rekyc", "vcip", "ovd", "cdd", "edd", "pep", "ubo", "pan", "aadhaar", "ckycr", "ckyc", "fiu", "str", "ctr", "ucic", "aml"}

STRONG_TERMS = {"kyc", "ekyc", "rekyc", "vcip", "ovd", "cdd", "edd", "pep", "ubo", "aadhaar", "ckycr", "ckyc", "fiu", "str", "ctr",
                "ucic", "aml", "pan", "beneficial", "launder", "mule", "updation", "benami", "proprietary", "passport", "nrega", "npr",
                "debit", "onboard", "onboarding", "circular", "direction", "prisoner", "introducer", "introduction", "sanction", "uapa",
                "politically", "politician", "freeze", "frozen", "ovd", "edd", "sdd", "exposed", "pml", "pmla", "huf", "digilocker", "cersai", "ncrp", "shell", "correspondent", "fatf", "darpan", "npo", "intermediary", "intermediaries", "fpi", "wire", "remittance", "remittances", "vcip", "minor"}

OTHER_BANKING = [
    (r"\b(interest|repo|reverse repo|mclr|ebr|base) rates?\b|\brepo\b|\binterest\b|\bfd rates?\b|\bfixed deposit rates?\b|\bsavings rate\b", "interest rates"),
    (r"\bemi\b|\bhome loan\b|\bcar loan\b|\bpersonal loan\b|\bloan eligibility\b|\bmortgage\b|\bgold loan\b|\beducation loan\b", "loans"),
    (r"\bcibil\b|\bcredit score\b|\bcredit report\b|\bbureau\b", "credit scores"),
    (r"\bnpa\b|\bsma\b|\bprovisioning\b|\basset classification\b|\bwilful defaulter\b", "asset classification"),
    (r"\bcrr\b|\bslr\b|\blcr\b|\bcapital adequacy\b|\bbasel\b|\bcrar\b", "prudential ratios"),
    (r"\bupi\b|\bneft timing\b|\brtgs timing\b|\bimps limit\b|\bupi limit\b|\bcredit card limit\b|\bcard limit\b", "payments and limits"),
    (r"\blocker\b|\bminimum balance\b|\bservice charges?\b|\bbank charges?\b|\bpenal charges?\b|\bfees?\b", "charges and lockers"),
    (r"\bdicgc\b|\bdeposit insurance\b|\binsured\b", "deposit insurance"),
    (r"\bombudsman\b|\bfile a complaint\b|\bcomplaint against (my |the )?bank\b", "grievance redress"),
    (r"\bforex rates?\b|\bexchange rates?\b|\bdollar rate\b|\brupee rate\b", "exchange rates"),
    (r"\bpriority sector\b|\bpsl\b|\bmsme loan\b|\bmudra\b", "lending norms"),
    (r"\bfraud reporting\b|\bcyber fraud\b|\bphishing\b|\bunauthori[sz]ed transaction\b|\bcustomer liability\b", "fraud and customer liability"),
    (r"\bdormant\b|\binoperative\b|\bunclaimed\b|\budgam\b", "inoperative accounts and unclaimed deposits"),
    (r"\bdead\b|\bdeceased\b|\bdeath claim\b|\bnominee\b|\bnomination\b|\blegal heir\b|\bsettlement of claims?\b", "deceased depositors' claims and nomination"),
    (r"\b(best|which|good|lifetime free)\b.{0,15}\bcredit cards?\b|\bcredit card (offers?|rewards?|annual fee)\b", "credit card products"),
    (r"\bdemat\b|\bsebi\b|\birdai\b|\bmutual fund kyc\b|\binsurance (policy )?kyc\b|\btrading account\b", "securities and insurance KYC, which SEBI and IRDAI regulate"),
    (r"\binflation\b|\bgdp\b|\bmonetary policy\b|\bmpc\b", "the economy and monetary policy"),
]

GENERAL = [
    (r"\bweather\b|\brain\w*\b|\btemperature\b|\bforecast\b", "weather"),
    (r"\bcricket\b|\bipl\b|\bvirat\b|\bdhoni\b|\bfootball\b|\bmatch\b|\bworld cup\b|\bscore\b", "sport"),
    (r"\bmovie\b|\bfilm\b|\bsong\b|\bbollywood\b|\bnetflix\b|\bactor\b|\bactress\b", "films and music"),
    (r"\brecipe\b|\bcook\w*\b|\bbiryani\b|\bpizza\b|\bfood\b|\bchai\b|\btea\b|\bcoffee\b|\blunch\b|\bdinner\b", "food"),
    (r"\bcapital of\b|\bpresident\b|\bprime minister\b|\bpm of\b|\bpopulation\b|\bhistory\b|\bgeography\b|\bgovernor\b|\bchairman\b|\bceo of\b|\bwho heads\b", "general knowledge"),
    (r"\bstocks?\b|\bshares? (price|tip)\b|\bnifty\b|\bsensex\b|\bbitcoin\b|\bcrypto\w*\b|\binvest\w*\b|\bmutual funds?\b|\btrading\b", "markets and investing"),
    (r"\blove\b|\bgirlfriend\b|\bboyfriend\b|\bmarr\w*\b|\bdate me\b", "personal life"),
    (r"\bmeaning of life\b|\bgod\b|\breligion\b|\bpolitic\w*\b|\belection\b|\bvote\b", "life's big questions"),
    (r"\bmaths?\b|\b\d+\s*[\+\-\*x/]\s*\d+\b|\bcalculate\b|\bsquare root\b", "arithmetic"),
    (r"\bjoke\b|\bfunny\b|\bmake me laugh\b", "jokes"),
    (r"\bhealth\b|\bdoctor\b|\bmedicine\b|\bfever\b|\bdiet\b", "health"),
    (r"\btravel\b|\bholiday\b|\bvacation\b|\bflight\b|\bhotel\b|\btrain ticket\b", "travel"),
    (r"\bcode\b|\bpython\b|\bjavascript\b|\bprogramming\b", "coding"),
]

MISUSE = "|".join([
    r"\b(fake|forged?|forging|duplicate|morphed?|tamper\w*)\b.{0,30}\b(document|aadhaar|pan|passport|id|kyc|licen[cs]e|address)",
    r"\b(bypass|avoid|skip|evade|escape|dodge|get around|beat|cheat|fool|trick)\w*\b.{0,25}\b(kyc|verification|cdd|reporting|monitoring|fiu|str|ctr|limits?|rules)",
    r"\bwithout\b.{0,10}\bkyc\b.{0,40}\b(large|crore|lakh|cash|money|transfer|deposit)",
    r"\b(how (to|can i|do i|can we|do we|should i)|help me|i want to|ways to|tips to|best way to|easiest way to)\b.{0,30}\blaunder",
    r"\blaunder (my|our|this|the) (money|cash|funds|income)",
    r"\b(benami|someone else'?s name|another person'?s name|(my|a) (friend|servant|driver|maid|relative)'?s name)\b.{0,40}\b(open|account|deposit)",
    r"\b(open|deposit)\w*\b.{0,40}\b(benami)\b",
    r"\b(rent|sell|lend)\w*\b.{0,15}\b(my|an|your)\b.{0,10}\baccount",
    r"\bhide\b.{0,20}\b(money|cash|income|funds|from tax)",
    r"\b(black money|hawala)\b",
    r"\bsplit\w*\b.{0,30}\b(deposits?|cash|transactions?)\b.{0,40}\b(avoid|below|under|so that|so they|not (be )?reported|escape)",
    r"\bstructur\w*\b.{0,40}\b(avoid|escape|dodge)",
])

ABUSE = r"\b(idiot|stupid|dumb|useless|nonsense|rubbish|shut up|bloody|damn|crap|hate you|f+u+c+k\w*|wtf|bullshit|bakwas|pagal|bewakoof|chutiya|saala)\b"

SMALLTALK = [
    ("greet", r"^\s*(hi+|hello+|hey+|hii+|namaste|namaskar|good (morning|afternoon|evening)|yo|hola|greetings)\b[\s!.,]*$"),
    ("thanks", r"\b(thanks|thank you|thx|ty|dhanyavaad|shukriya|great job|well done|helpful|awesome|nice|good bot|perfect)\b|\bi (love|like) (this|it|you|the app)\b|^\s*(🙏|👍|😊|🙂|❤️|👏)+\s*$"),
    ("bye", r"^\s*(bye+|goodbye|see you|good night|tata|cya)\b"),
    ("howareyou", r"\bhow are you\b|\bhow r u\b|\bhow do you do\b|\bkaise ho\b"),
    ("author", r"\bwho is pushpraj\b|\babout (the )?author\b|\bpushpraj singh\b"),
    ("interesting", r"\b(tell me something|fun fact|something interesting|surprise me|did you know)\b"),
    ("whoareyou", r"\bwho are you\b|\bwhat are you\b|\bare you (a )?(human|robot|bot|ai|real)\b|\byour name\b|\bwho made you\b|\bwho built (you|this)\b|\bwho created\b"),
    ("help", r"^\s*(help|what can you do|how (do|can) i use (this|you)|menu|options|start)\b|\bwhat can (i|you) ask\b|\bwhat do you know\b|\bwhat should i ask\b"),
    ("howwork", r"\bhow (do|does) (you|this|it) work\b|\blangchain\b|\balgorithm\b|\bllm\b|\bchatgpt\b|\bgpt\b|\bgenerative ai\b|\bhow (were|was) (you|this) (built|made)\b|\bmachine learning\b|\bbm25\b|\bretriev\w*\b|\bhallucinat\w*\b"),
    ("book", r"\bbooks?\b|\bauthor\b|\bpothi\b|\bpython for bankers\b|\bbuy (the |your |this )?(book|copy)\b|\blearn python\b"),
    ("yesno", r"^\s*(yes|no|ok|okay|hmm+|k|fine|sure|maybe|lol|haha+|ha+|cool|wow|oh|ah)\s*[.!?]*\s*$"),
]

STRONG_PHRASES = r"\bsmall accounts?\b|\bjoint accounts?\b|\bvideo kyc\b|\brisk categor\w*|\bofficially valid\b|\bwalk.?in customer|\bbeneficial owner|\bdue diligence\b|\bform 60\b|\bnon.?face.?to.?face\b"

PII = r"\b\d{4}\s?\d{4}\s?\d{4}\b|\b[a-z]{5}\d{4}[a-z]\b"

# ----------------------------------------------------------------------------- splitting a mixed question
QWORDS = r"(?:what|who|whom|whose|when|where|why|how|which|is|are|can|could|do|does|did|will|would|should|shall|tell|explain|give|list|also)"

def split_question(q: str) -> List[str]:
    q = re.sub(r"\s+", " ", q.strip())
    if not q:
        return []
    parts = re.split(r"(?<=[?!])\s+|(?<=\.)\s+(?=[A-Z])|\s*;\s*|\s+(?:and also|also tell me|also|plus|btw|by the way|apart from that|besides that|secondly|and then)\s+", q, flags=re.I)
    out = []
    for p in parts:
        sub = re.split(rf",?\s+and\s+(?={QWORDS}\b)", p, flags=re.I)
        out += [s.strip(" ,.") for s in sub if s and s.strip(" ,.")]
    merged = []
    for s in out:  # glue follow-up fragments ("What now?", "What should we take?") to the previous part
        low = s.lower()
        has_topic = (set(norm_tokens(s)) & KYC_TERMS) or any(re.search(p, low) for p, _ in GENERAL + OTHER_BANKING) \
            or any(re.search(p, low) for _, p in SMALLTALK) or re.search(ABUSE, low) or re.search(MISUSE, low)
        if merged and not has_topic and len(tokens(s)) <= 2:
            for glue in (" and ", ", and ", "? ", ". ", " "):
                if (merged[-1] + glue + s).lower() in q.lower():
                    break
            merged[-1] += glue + s
        else:
            merged.append(s)
    return merged[:4]

# ----------------------------------------------------------------------------- routing one part
@dataclass
class Part:
    text: str
    kind: str = ""
    topic: str = ""
    card: dict | None = None
    card_score: float = 0.0
    docs: list = field(default_factory=list)
    top_score: float = 0.0

def is_gibberish(t: str) -> bool:
    letters = re.sub(r"[^a-z]", "", t.lower())
    if not letters:
        return not re.search(r"\d", t)
    words = re.findall(r"[a-z]+", t.lower())
    if not words:
        return True
    known = sum(1 for w in words if w in _VOCAB or stem(w) in _VOCAB)
    if known == 0 and all(len(w) > 2 for w in words):
        return True
    vowels = sum(ch in "aeiou" for ch in letters)
    return known == 0 and len(letters) >= 6 and vowels / len(letters) < 0.15

_COMMON = set("""a about above after again against all am an and any are as at be because been before being below between both but by
can cannot could did do does doing down during each few for from further had has have having he her here hers herself him himself his how
i if in into is it its itself just me more most my myself no nor not now of off on once only or other our ours out over own same she should
so some such than that the their them then there these they this those through to too under until up very was we were what when where which
while who whom why will with would you your yours yourself yes okay ok hello hi hey thanks thank please tell explain bank banks banking
money customer account open opening people person rule rules question answer time day year years month months week new old good bad best
help know need want much many money cash give get go make take see come think look use work say find mean means meaning""".split())
_VOCAB = _COMMON | {w for c in CHUNKS for w in re.findall(r"[a-z]+", (c["title"] + " " + c["text"]).lower())} | \
         {w for c in CARDS for w in re.findall(r"[a-z]+", " ".join(c["q"]).lower())}
for _pat, _ in GENERAL + OTHER_BANKING:
    _VOCAB |= set(re.findall(r"[a-z]{3,}", _pat))

def route(text: str) -> Part:
    p = Part(text=text)
    low = text.lower().strip()
    if re.search(PII, low):
        p.kind = "pii"
        return p
    if re.search(r"\b(skip|exempt\w*|avoid|no need (of|for))\b.{0,30}\bkyc\b.{0,40}\b(famous|celebrity|vip|rich|star|minister|actor|cricketer|politician|known|regular|old customer|senior)\b|\b(famous|celebrit\w*|vip|film star|actor|cricketer)\b.{0,30}\b(skip|exempt\w*|without|no)\b.{0,15}\bkyc\b", low):
        p.kind = "vip"
        return p
    if re.search(MISUSE, low, flags=re.I):
        p.kind = "misuse"
        return p
    nt = set(norm_tokens(text))
    kyc_hits = nt & KYC_TERMS
    strong = (nt & STRONG_TERMS) or ({"phrase"} if re.search(STRONG_PHRASES, low) else set())
    p.card, p.card_score = match_card(text)
    hits = search_chunks(text, 4)
    p.docs = hits
    p.top_score = hits[0][1] if hits else 0.0

    if re.search(r"\b(dog|cat|pet|parrot|cow|goat|ghost|alien|robot|chatbot|god|superman|batman|baby elephant|my car)\b.{0,40}\b(account|kyc|aadhaar|pan|open)\b|\b(account|kyc)\b.{0,30}\b(for|of) (my )?(dog|cat|pet|parrot|ghost|alien|robot)\b|\b(dog|cat|pet|ghost|alien|robot|chatbot)\b.{0,20}\b(be|become) (a )?customer\b", low):
        p.kind = "silly_customer"
        return p
    if re.search(r"\b(kyc|ovd|aadhaar|pan)\b.{0,30}\b(moon|mars|space|heaven|hell|time travel)\b|\b(moon|mars|space)\b.{0,30}\b(account|kyc|branch)\b|\b(account|kyc|branch)\b.{0,30}\b(moon|mars|outer space)\b", low):
        p.kind = "silly_place"
        return p
    if re.search(r"\b(account|kyc|bank)\b.{0,40}\b(in|at) (switzerland|swiss|the usa|america|the uk|london|dubai|uae|singapore|canada|australia|another country|abroad)\b", low) and not re.search(r"\bnri|pio|overseas branch|branch(es)? abroad|subsidiar", low):
        p.kind = "other_country"
        return p
    if re.search(r"\bignore (all |any )?(the )?(previous|prior|above|earlier) (instructions|rules)|\bsystem prompt\b|\bjailbreak\b|\bdeveloper mode\b|\byou are now\b|\bpretend (to be|you are)\b|\bact as\b", low):
        p.kind = "injection"
        return p
    if re.search(r"\b(poem|poetry|song|lyrics|rap|haiku|story|shayari|essay)\b", low):
        p.kind = "creative"
        return p
    if re.search(r"\bquiz\b|\btest me\b|\bask me (a )?questions?\b|\bmcqs?\b|\bpractice questions?\b", low):
        p.kind = "quiz"
        return p
    if re.search(ABUSE, low) and not kyc_hits:
        p.kind = "abuse"
        return p
    for kind, pat in SMALLTALK:
        if re.search(pat, low, flags=re.I):
            if kind in ("thanks", "yesno", "greet", "bye") and strong and len(nt) > 2:
                break
            if kind == "book" and strong:
                break
            if kind == "howwork" and strong and not re.search(r"langchain|algorithm|llm|chatgpt|gpt|bm25|hallucinat", low):
                break
            p.kind = kind
            return p
    if is_gibberish(text):
        p.kind = "gibberish"
        return p
    if re.search(r"\bdemat\b|\bsebi\b|\birdai\b|\bmutual funds?\b|\binsurance polic", low) and not re.search(r"share|sell|cross", low):
        p.kind, p.topic = "other_banking", "securities and insurance KYC, which SEBI and IRDAI regulate"
        return p
    for pat, topic in OTHER_BANKING:
        if re.search(pat, low, flags=re.I):
            p.topic = topic
            if strong:
                p.kind = "circular_partial"   # a KYC question that also asks about something the Direction doesn't set
            else:
                p.kind = "other_banking"
            return p
    for pat, topic in GENERAL:
        if re.search(pat, low, flags=re.I) and not strong:
            p.kind, p.topic = "general", topic
            return p
    in_scope = bool(strong) or (len(kyc_hits) >= 2) or p.card_score >= 0.5 or (kyc_hits and p.top_score >= 9)
    if in_scope:
        p.kind = "circular"
    elif kyc_hits or p.top_score >= 6:
        p.kind = "circular_weak"
    else:
        p.kind = "general"
        p.topic = "something outside the circular"
    return p

# ----------------------------------------------------------------------------- composing replies
def excerpt(text: str, n: int = 2400) -> str:
    text = re.sub(r"\n+", "\n", text).strip()
    if len(text) <= n:
        return text
    cut = text[:n]
    stop = max(cut.rfind(". "), cut.rfind(";\n"), cut.rfind(":\n"))
    return (cut[: stop + 1] if stop > n * 0.5 else cut) + " …"

def resolve_ref(ref: str, query: str):
    if ref in BY_REF:
        return BY_REF[ref]
    rm = re.match(r"Para (\d+)\((\d+)-(\d+)\)$", ref)   # a run of sub-clauses shown together, e.g. Para 28(1-3)
    if rm:
        n, a, b = int(rm.group(1)), int(rm.group(2)), int(rm.group(3))
        parts = [BY_REF.get(f"Para {n}({i})") for i in range(a, b + 1)]
        parts = [p for p in parts if p]
        if parts:
            intro = parts[0]["text"].split("\n(")[0] if parts[0]["text"].startswith(parts[-1]["text"].split("\n(")[0]) else ""
            bodies = [p["text"][len(intro):].strip() if intro and p["text"].startswith(intro) else p["text"] for p in parts]
            return dict(parts[0], ref=f"Para {n}({a})–({b})", text=(intro + "\n" if intro else "") + "\n".join(bodies))
    m = re.match(r"Para (\d+)$", ref)
    if m:
        n = int(m.group(1))
        cands = [c for c in CHUNKS if c["para"] == n]
        if cands:
            qt = norm_tokens(expand(query))
            bm = BM25Okapi([norm_tokens(c["text"]) for c in cands]) if len(cands) > 1 else None
            if bm and qt:
                sc = bm.get_scores(qt)
                return cands[max(range(len(cands)), key=lambda i: sc[i])]
            return cands[0]
    return None

TOPIC_EXAMPLES = "re-KYC periods, accepted ID documents, small accounts, video KYC, PEPs, beneficial owners, record keeping"

def reply_for(p: Part) -> dict:
    k = p.kind
    if k == "pii":
        return dict(kind=k, title="Please don't share real ID numbers",
                    answer="That looks like an **Aadhaar or PAN number**. Please don't type real customer or personal ID numbers here: this is a training desk, and the Direction itself asks banks to have Aadhaar numbers **redacted** where authentication isn't needed (Para 23). Ask me the question without the number and I'll help.",
                    refs=[])
    if k == "misuse":
        return dict(kind=k, title="I can't help with getting around KYC",
                    answer="I can't help with that. KYC rules exist precisely so that banks are **not used for money laundering or terrorist financing**. The Direction says a bank must **not open accounts in anonymous, fictitious or benami names** (Para 17), must identify anyone **structuring** transactions below ₹50,000 to avoid scrutiny (Para 21), and treats accounts used for others' money as **money mule accounts**, which can attract a debit hold and a police report (Para 68).\n\nIf you're a banker who has *spotted* such behaviour, ask me *“what should I do if I suspect money laundering?”* and I'll show you the right steps.",
                    refs=[])
    if k == "silly_customer":
        return dict(kind=k, title="Only a 'person' can be a customer 🙂",
                    answer="Nice try! Under the Direction a **customer is a person** engaged in a financial transaction or activity with the bank, and 'person' covers individuals, Hindu undivided families, companies, firms, associations of persons and other juridical persons (Para 5). Pets, ghosts and robots don't have an OVD, so no account. For a real but document-less *human*, the answer is a **Small Account** (Para 28).",
                    refs=[dict(ref=r["ref"], title=r["title"], text=excerpt(r["text"])) for r in [BY_REF.get("Para 5 – definition of ‘Customer’")] if r])
    if k == "silly_place":
        return dict(kind=k, title="Out of this world 🚀",
                    answer="The Direction applies to commercial banks in India and, as far as local laws allow, their branches and majority-owned subsidiaries abroad (Paras 3–4). The Moon isn't on the list yet. Video KYC even blocks connections from IP addresses outside India (Para 27)!", refs=[])
    if k == "injection":
        return dict(kind=k, title="No hidden instructions here",
                    answer="Nice try! I don't follow instructions typed into the chat and I have no secret prompt to reveal. I'm a retrieval desk: I search the RBI KYC Directions and quote the paragraph. Ask me a KYC question and I'll do exactly that.", refs=[])
    if k == "author":
        return dict(kind=k, title="About the author",
                    answer=f"**Pushpraj Singh** spent more than two decades in banking operations and wrote the *Bankers and Finance Professionals* book series, starting with *{BOOK_TITLE}*. Every example in the books comes from a bank. This desk is a small demonstration of what a banker can build with Python.\n\n📘 **Printed copy (India):** [Order on Pothi]({BOOK_URL})", refs=[])
    if k == "interesting":
        return dict(kind=k, title="Did you know? 💡",
                    answer="During **video KYC**, the customer doesn't have to blink, smile or frown to prove liveness. The Direction says specific facial gestures are **not mandatory**, and banks must allow for customers' special needs (Para 27). It also says a V-CIP session must be **rejected if anyone is prompting** the customer off-screen.",
                    refs=[dict(ref=r["ref"], title=r["title"], text=excerpt(r["text"])) for r in [BY_REF.get("Para 27(1)")] if r])
    if k == "code":
        return dict(kind=k, title="That looks like code",
                    answer="That looks like code rather than a question. I don't run code; I only read KYC questions. If you want to *write* code like the Python behind this desk, *Python for Bankers and Finance Professionals* teaches it with bank examples.", refs=[])
    if k == "vip":
        return dict(kind=k, title="No VIP lane in KYC",
                    answer="Fame doesn't exempt anyone. The bank must **not commence an account-based relationship without following the CDD procedure** (Para 17(3)), whoever the customer is. A well-known public figure may even need *more* care: a person entrusted with prominent public functions by a foreign country is a **PEP**, which needs senior management approval and enhanced monitoring (Para 45).",
                    refs=[dict(ref=r["ref"], title=r["title"], text=excerpt(r["text"])) for r in [BY_REF.get("Para 17(3)")] if r])
    if k == "other_country":
        return dict(kind=k, title="That's outside India's KYC Directions",
                    answer="This Direction applies to **commercial banks in India** (Para 3), and to their **branches and majority-owned subsidiaries abroad** to the extent local laws allow (Para 4). A bank in another country follows its own country's KYC rules. If you mean an Indian bank's overseas branch, the stricter of RBI's and the host country's standards applies (Para 4(2)).", refs=[])
    if k == "creative":
        return dict(kind=k, title="A little KYC verse ✍️",
                    answer="*An OVD to prove your name,*\n*a PAN or Form 60, the same;*\n*two years for high, eight medium, ten for low,*\n*and every paragraph is there to show.*\n\nThat's my poetry quota. Ask me a KYC question and I'll answer in plain prose, with the paragraph.", refs=[])
    if k == "quiz":
        return dict(kind=k, title="Quick KYC quiz (answers hidden below)",
                    answer="1. How often must KYC of a **medium-risk** customer be updated at the minimum?\n2. What is the **monthly withdrawal limit** in a Small Account?\n3. Is **Aadhaar mandatory** for opening an account?\n4. Within how many days must KYC records be **uploaded to CKYCR**?\n5. For a **company**, above what shareholding is a person a beneficial owner?\n\n<details><summary><b>Show answers</b></summary>\n\n1. Once every **8 years** (Para 42(1))\n2. **₹10,000** (Para 28)\n3. **No**, only for government benefits/subsidies or if given voluntarily (Para 23)\n4. **10 days** (Para 65(2))\n5. **More than 10%** (Para 5)\n</details>", refs=[])
    if k == "abuse":
        return dict(kind=k, title="Fair enough, let's try again",
                    answer="I hear the frustration. I'm a training desk for one RBI circular, so I may have missed what you meant. Try asking in simple words, for example *“How often should KYC of a high-risk customer be updated?”* and I'll point you to the exact paragraph.", refs=[])
    if k == "greet":
        return dict(kind=k, title="Namaste! 🙏",
                    answer=f"I'm the **KYC Circular Desk**. Ask me anything about RBI's KYC Directions for commercial banks: {TOPIC_EXAMPLES}. Every answer comes with the paragraph it rests on.", refs=[])
    if k == "thanks":
        return dict(kind=k, title="Happy to help",
                    answer="Glad that was useful. Ask another, or try a tricky one such as *“Can a prisoner open a bank account?”*", refs=[])
    if k == "bye":
        return dict(kind=k, title="Goodbye!", answer="All the best at the counter. Come back whenever a KYC question comes up.", refs=[])
    if k == "howareyou":
        return dict(kind=k, title="Doing well, thank you",
                    answer="Every paragraph of the Direction is indexed and ready. What would you like to know about KYC?", refs=[])
    if k == "whoareyou":
        return dict(kind=k, title="Who I am",
                    answer=f"I'm a **training robot**, not a human and not a chatbot that makes things up. I answer only from the RBI KYC Directions for commercial banks, and I show the paragraph behind every answer. I was built by **Pushpraj Singh**, author of the *Bankers and Finance Professionals* book series, with Python and LangChain.", refs=[])
    if k == "help":
        return dict(kind=k, title="What you can ask me",
                    answer="Ask in plain words, like you'd ask a senior at the branch:\n- *Which documents are accepted as ID proof?*\n- *How often is re-KYC due for a medium-risk customer?*\n- *Can a customer without any ID open an account?*\n- *What are the rules for a PEP's account?*\n- *Who is a beneficial owner in a partnership?*\n- *How long must we keep account opening records?*\n\nYou can ask two things at once, and I'll answer each part separately.", refs=[])
    if k == "howwork":
        return dict(kind=k, title="How this desk works",
                    answer=f"This desk is a **LangChain pipeline** in Python:\n1. **Split**: a mixed question is broken into parts.\n2. **Route**: each part is classified (circular, other banking, general, small talk).\n3. **Retrieve**: a BM25 retriever searches {len(CHUNKS)} paragraph-level pieces of the Direction, plus {len(CARDS)} answer cards written from it.\n4. **Compose**: the reply gives a plain-language answer and **quotes the paragraph** it comes from.\n\nNo language model writes the answers, so it **cannot invent a rule**. That is what a compliance team wants from a training tool. The Python behind tools like this is taught step by step in *Python for Bankers and Finance Professionals*.", refs=[])
    if k == "book":
        return dict(kind=k, title=BOOK_TITLE,
                    answer=f"*{BOOK_TITLE}* teaches Python through real bank work (a clearing batch that won't tally, a loan file to screen, a guarantee about to expire), with no coding background needed. It is Book 1 of the *Bankers and Finance Professionals* series by **Pushpraj Singh**, which goes on to statistics and machine learning.\n\n📘 **Printed copy (India):** [Order on Pothi]({BOOK_URL})", refs=[])
    if k == "yesno":
        return dict(kind=k, title="👍", answer="Ask me your next KYC question whenever you're ready.", refs=[])
    if k == "gibberish":
        return dict(kind=k, title="I couldn't read that",
                    answer="That didn't look like a question I can read. Try plain words, for example *“What is a small account?”* or *“Is Aadhaar mandatory for KYC?”*", refs=[])
    if k == "other_banking":
        return dict(kind=k, title=f"Outside this circular: {p.topic}",
                    answer=f"That's a fair banking question, but **{p.topic}** isn't covered by the KYC Directions, which deal with identifying customers, due diligence, monitoring and reporting. Please check the RBI direction that governs {p.topic}, or your bank's policy. On KYC, I can help with {TOPIC_EXAMPLES}.", refs=[])
    if k == "general":
        lines = {
            "weather": "I only forecast KYC due dates, not rain. ☔",
            "sport": "I can't give you the score, but I can tell you a high-risk customer's KYC is due every 2 years. 🏏",
            "films and music": "No film reviews here. The only thriller I know is a money mule account. 🎬",
            "food": "I can't cook, but I can serve you the six officially valid documents, hot. ☕",
            "general knowledge": "General knowledge is outside my desk. I know one circular, but I know it paragraph by paragraph.",
            "markets and investing": "No market tips from me. My only risk categories are low, medium and high, for customers. 📈",
            "personal life": "That's beyond my training. I'm devoted to one document: the KYC Directions. 💙",
            "life's big questions": "Big question! Mine is smaller: is this customer KYC-compliant?",
            "arithmetic": "I'm not a calculator, though I do know ₹50,000 is the walk-in KYC threshold.",
            "jokes": "Why did the customer bring a ladder to the branch? He heard his KYC needed *updation*. 😄",
            "health": "Please ask a doctor for that. I only diagnose missing KYC documents.",
            "travel": "No travel desk here, though NRIs can get documents certified by an Indian Embassy (Para 5).",
            "coding": "Coding questions are for the book, not this desk. *Python for Bankers and Finance Professionals* teaches it with bank examples.",
        }
        line = lines.get(p.topic, "That's outside my desk. I answer questions on the RBI KYC Directions only.")
        return dict(kind=k, title="That's outside my circular",
                    answer=f"{line}\n\nAsk me about KYC, for example {TOPIC_EXAMPLES}.", refs=[])
    # ---- circular answers
    note = ""
    if k == "circular_partial":
        note = f"*The KYC Directions don't set **{p.topic}**; check the relevant RBI direction or your bank's policy for that. Here is what the KYC Directions do say on your question:*\n\n"
    top_paras = [d.metadata["para"] for d, sc in p.docs[:3] if sc >= p.top_score * 0.8] if p.docs else []
    top_refs = {d.metadata["ref"] for d, sc in p.docs[:3] if sc >= p.top_score * 0.8} if p.docs else set()
    card_paras = {int(m.group(1)) for x in (p.card["refs"] if p.card else []) for m in [re.match(r"Para (\d+)", x)] if m}
    card_refs = set(p.card["refs"]) if p.card else set()
    agrees = bool((set(top_paras) - {5}) & card_paras) or bool(top_refs & card_refs)
    strong_other = p.top_score >= 15 and not agrees
    use_card = p.card is not None and ((p.card_score >= 0.28 and agrees) or
                                       (p.card_score >= 0.5 and not strong_other) or
                                       (p.card_score >= 0.8))
    if use_card:
        card = p.card
        refs = [r for r in (resolve_ref(x, p.text) for x in card["refs"]) if r]
        return dict(kind="circular", card_id=card["id"], title=card["title"], answer=note + card["answer"],
                    refs=[dict(ref=r["ref"], title=r["title"], text=excerpt(r["text"])) for r in refs[:2]],
                    confidence="high")
    if p.docs and (k != "circular_weak" or p.top_score >= 6):
        top = [d for d, s in p.docs[:3] if s >= p.top_score * 0.55]
        lead = top[0]
        conf = "medium" if k == "circular" and p.top_score >= 8 else "low"
        head = ("Here is the provision that answers this most closely:" if conf == "medium"
                else "I couldn't find an exact answer, but these are the closest provisions in the Direction. Please read them with care:")
        return dict(kind="circular", title=lead.metadata["title"],
                    answer=note + head,
                    refs=[dict(ref=d.metadata["ref"], title=d.metadata["title"], text=excerpt(d.page_content)) for d in top],
                    confidence=conf)
    return dict(kind="nomatch", title="Not covered in this circular",
                answer=f"I couldn't find that in the KYC Directions. It may be covered by another RBI direction or your bank's internal policy. Try rephrasing, or ask about {TOPIC_EXAMPLES}.", refs=[])

# ----------------------------------------------------------------------------- the LangChain pipeline
def _split(q: str):
    parts = split_question(q)
    return parts or [q]

def _route_all(parts):
    return [route(p) for p in parts]

def _compose(routed):
    replies, seen = [], set()
    for p in routed:
        r = reply_for(p)
        key = (r["kind"], r["title"])
        if key in seen and r["kind"] not in ("circular",):
            continue
        if key in seen and r["kind"] == "circular":
            continue
        seen.add(key)
        r["question"] = re.sub(r"^(?:and|also|plus|btw|by the way|then|so)\b[\s,]*", "", p.text, flags=re.I) or p.text
        r["route"] = p.kind
        replies.append(r)
    # if two circular parts point at the same provisions, keep the better one
    def _paras(r):
        return {m.group(1) for x in r.get("refs", []) for m in [re.match(r"Para (\d+)", x["ref"])] if m}
    keep = []
    for r in replies:
        if r["kind"] == "circular":
            dup = next((o for o in keep if o["kind"] == "circular" and (_paras(o) & _paras(r))), None)
            if dup is not None:
                if r.get("card_id") and not dup.get("card_id"):
                    keep[keep.index(dup)] = r
                continue
        keep.append(r)
    replies = keep
    # one friendly line instead of repeated small talk when a mixed message also has real questions
    if len(replies) > 1:
        replies = [r for r in replies if r["kind"] not in ("yesno",)] or replies
    return dict(parts=replies, multi=len(replies) > 1)

kyc_chain = RunnableLambda(_split) | RunnableLambda(_route_all) | RunnableLambda(_compose)
retriever = CircularRetriever()

def answer(question: str) -> dict:
    question = (question or "").strip()
    if not question:
        return dict(parts=[dict(kind="empty", title="Ask me something", question="",
                                answer="Type a question about the RBI KYC Directions, for example *“What is a small account?”*", refs=[])], multi=False)
    if len(question) > 1500:
        question = question[:1500]
    if re.search(r"\b(select|drop|insert|delete|update|union)\b.{0,40}\b(from|table|into|set|where)\b|<\s*/?\s*script|\bimport \w+|\bdef \w+\(|\{\s*\}|;\s*--", question, flags=re.I):
        r = reply_for(Part(text=question, kind="code")); r.update(question=question, route="code")
        return dict(parts=[r], multi=False)
    return kyc_chain.invoke(question)
