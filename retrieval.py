"""retrieval.py - finds the policy clauses most related to a question.

No AI model here: this is BM25, a classic keyword-ranking formula. A word that
appears in few clauses counts for more than a word that appears in many.
"""
import difflib
import math
import re
from collections import Counter

STOPWORDS = set("""a an the i me my we our you your is are was were be do does did can could should would will
to of in on for and or if it its this that these those with at by from as how what when where which who whom
get got have has had there than then so not no""".split())

K1, B = 1.5, 0.75


def tokenize(text):
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


# ---- version 2 additions (added AFTER looking at the Test 1 failures on the DEV clauses) ----
# Small synonym list: everyday words -> words the rule notes use. Picked only from dev misses
# (dog/cat vs 'pets', kids vs 'children', heater vs 'heating', fix vs 'repair').
# Short on purpose: it does NOT cover every way of saying things, and that limit is reported.
SYNONYMS = {"dog": ["pet"], "dogs": ["pet"], "cat": ["pet"], "cats": ["pet"],
            "kid": ["child"], "kids": ["child"], "heater": ["heating"], "furnace": ["heating"],
            "fix": ["repair"], "fixing": ["repair"]}

MIN_TYPO_LEN = 6      # v2: only try to correct long words (CampusAnswers: 'send' was 'corrected' to 'end')
COMMON_SHARE = 0.4    # v2: a word found in 40%+ of the notes does not count toward the matched-word rule


def stem(w):
    """Very light stemmer: courses->course, dropped->drop, counting->count."""
    if len(w) <= 3 or w.isdigit():
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    for suf in ("ing", "ed"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)]
            if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "aeiouls":
                w = w[:-1]          # dropp -> drop
            return w
    if w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


class Index:
    def __init__(self, passages, normalise=False, synonyms=None):
        self.synonyms = SYNONYMS if synonyms is None else synonyms
        self.passages = passages
        self.normalise = normalise
        self.docs = [tokenize(p["title"] + " " + p["text"]) for p in passages]
        if normalise:
            self.docs = [[stem(t) for t in d] for d in self.docs]
        self.N = len(self.docs)
        self.avg = sum(len(d) for d in self.docs) / self.N
        self.df = Counter(t for d in self.docs for t in set(d))
        self.tf = [Counter(d) for d in self.docs]
        self.vocab = sorted(self.df)

    def query_tokens(self, question):
        """List of (concept_id, token). A word and its synonyms share ONE concept_id (v2)."""
        toks = tokenize(question)
        if not self.normalise:
            return [(t, t) for t in toks]
        out = []
        for n, t in enumerate(toks):
            st = stem(t)
            if st not in self.df and len(st) >= MIN_TYPO_LEN:       # unknown long word: maybe a typo
                close = difflib.get_close_matches(st, self.vocab, n=1, cutoff=0.8)
                if close:
                    st = close[0]
            out.append((n, st))
            out.extend((n, stem(x)) for x in self.synonyms.get(t, []))
        return out

    def is_common(self, token):
        return self.df.get(token, 0) / self.N >= COMMON_SHARE

    def search(self, question, k=3):
        q = self.query_tokens(question)
        seen, uniq = set(), []
        for cid, t in q:                       # each token scored once
            if t not in seen:
                seen.add(t)
                uniq.append((cid, t))
        scored = []
        concepts_by_doc = {}
        for i, d in enumerate(self.docs):
            s = 0.0
            for cid, t in uniq:
                f = self.tf[i].get(t, 0)
                if f == 0:
                    continue
                if not (self.normalise and self.is_common(t)):
                    concepts_by_doc.setdefault(i, set()).add(cid)
                idf = math.log((self.N - self.df[t] + 0.5) / (self.df[t] + 0.5) + 1)
                s += idf * f * (K1 + 1) / (f + K1 * (1 - B + B * len(d) / self.avg))
            scored.append((s, i))
        scored.sort(key=lambda x: (-x[0], x[1]))
        return [{"passage": self.passages[i], "score": round(s, 3),
                 "matched": sorted(str(c) for c in concepts_by_doc.get(i, set()))}
                for s, i in scored[:k]]


def keyword_baseline(question, passages):
    """The simple NON-AI alternative: count shared words, return the best clause.
    No weighting, no cleverness. It always returns something."""
    q = set(tokenize(question))
    best = max(passages, key=lambda p: (len(q & set(tokenize(p["title"] + " " + p["text"]))), -passages.index(p)))
    overlap = len(q & set(tokenize(best["title"] + " " + best["text"])))
    return {"passage": best, "score": float(overlap)}


# Extra everyday-question words for the newcomer chat (site.py). Kept SEPARATE so the measured lease-clause
# system (harness.py) is unchanged. Picked from a dozen practice questions, so treat the chat as lightly tuned.
CHAT_SYNONYMS = dict(SYNONYMS, **{"come": ["enter"], "visit": ["enter"], "raise": ["increase"], "raising": ["increase"],
                                  "lease": ["tenancy"], "agreement": ["tenancy"], "friend": ["guest"], "friends": ["guest"],
                                  "stay": ["guest"], "kicked": ["move"], "leave": ["move"], "sublease": ["sublet"]})
