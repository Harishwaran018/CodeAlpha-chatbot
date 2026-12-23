from model import predict, data, ROOT
import json, time, statistics

for name in ["legacy", "unseen", "holdout"]:
    cases = json.loads((ROOT / "tests" / f"{name}.json").read_text())
    train = {s.lower() for v in data.values() for s in v["patterns"]}
    times = []
    errors = []
    rejected = 0
    for k, questions in cases.items():
        for q in questions:
            if name != "legacy":
                assert q.lower() not in train
            start = time.perf_counter()
            label, score, _ = predict(q)
            times.append((time.perf_counter() - start) * 1000)
            rejected += label == k == "unknown"
            if label != k:
                errors.append(f"{q} | {k} -> {label} ({score:.3f})")
    n = len(times)
    print(
        f"{name}: {n - len(errors)}/{n} correct ({1 - len(errors) / n:.2%}), {len(errors)} failed. Unknown rejected {rejected}/{len(cases['unknown'])}. Mean retrieval {statistics.mean(times):.3f} ms."
    )
    print(*errors, sep="\n")
