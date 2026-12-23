from difflib import get_close_matches
import json, re, os, unicodedata
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT / "training.json").read_text(encoding="utf8"))
config = {
    "price": os.getenv("STARTER_PRICE", "₹5,000"),
    "contact": os.getenv("CONTACT", "Contact details have not been published"),
}
stop = set(
    "who a an the is are do does can could would will you your i we my our for to it how what when where about this me please tell have need want on of in with any there website websites site web be get some that us offer".split()
)


def clean(s):
    words = re.findall("[a-z0-9]+", unicodedata.normalize("NFKC", s).lower())
    return " ".join(w for w in words if w not in stop) or " ".join(words)


pairs = [(clean(p), k) for k, v in data.items() for p in v["patterns"]]
texts, labels = zip(*pairs)
vocabulary = sorted(set(" ".join(texts).split()))
indexes = []
for analyzer, span, weight in [("char_wb", (3, 5), 0.65), ("word", (1, 2), 0.35)]:
    v = TfidfVectorizer(analyzer=analyzer, ngram_range=span, sublinear_tf=True)
    indexes.append((v, v.fit_transform(texts), weight))


def predict(text, previous=None):
    q = clean(text)
    if (
        q in ("more", "details", "explain", "example", "go on", "more details")
        and previous in data
    ):
        return (
            previous,
            None,
            "For "
            + previous
            + ", "
            + data[previous]["answer"].format(**config)
            + " Next, ask the team to include this topic in your written project brief.",
        )
    # Correct only long, unfamiliar words with a close spelling match.
    words = q.split()
    for index, word in enumerate(words):
        if len(word) >= 6 and word not in vocabulary:
            matches = get_close_matches(word, vocabulary, n=1, cutoff=0.87)
            if matches:
                words[index] = matches[0]
    q = " ".join(words)
    scores = sum(
        w * cosine_similarity(v.transform([q]), matrix)[0] for v, matrix, w in indexes
    )
    i = scores.argmax()
    score = float(min(1, scores[i]))
    k = labels[i]
    if score < 0.36:
        return (
            "unknown",
            score,
            "I couldn’t match that to a WebDuo service. Try a short question about pricing, hosting or support.",
        )
    return k, score, data[k]["answer"].format(**config)
