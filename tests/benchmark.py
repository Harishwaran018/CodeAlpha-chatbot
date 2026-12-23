"""Run against an isolated local server on port 8091."""

import json, statistics, time, uuid
from pathlib import Path
import httpx

samples = []
with httpx.Client(base_url="http://127.0.0.1:8091", trust_env=False) as client:
    for questions in json.loads(
        Path(__file__).with_name("unseen.json").read_text()
    ).values():
        for q in questions:
            payload = {"session": str(uuid.uuid4()), "message": q}
            start = time.perf_counter()
            r = client.post("/api/chat", json=payload)
            r.raise_for_status()
            samples.append((time.perf_counter() - start) * 1000)
print(
    f"{len(samples)} sequential localhost POST requests. Mean {statistics.mean(samples):.2f} ms, maximum {max(samples):.2f} ms."
)
