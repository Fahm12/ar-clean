"""Measure what ar-clean actually changes on real Arabic prose.

Pulls random Arabic Wikipedia articles through the public API (no key, no
account), splits them into sentences, and reports the statistics that decide
whether the cleaning rules earn their place: how often the marks we remove
really appear, and how much the vocabulary shrinks once letter variants are
folded.

Run:  python benchmarks/wikipedia_sample.py --target 2000
Writes benchmarks/wikipedia_results.json
"""
from __future__ import annotations

import argparse
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ar_clean.digits import has_arabic_digits  # noqa: E402
from ar_clean.text import (  # noqa: E402
    BIDI_CONTROLS,
    TASHKEEL_RANGES,
    arabic_ratio,
    normalize,
    strip_tashkeel,
)

API = "https://ar.wikipedia.org/w/api.php"
USER_AGENT = "ar-clean-benchmark/0.1 (https://github.com/Fahm12/ar-clean)"
_TASHKEEL = re.compile("[" + TASHKEEL_RANGES + "]")
_BIDI = re.compile("[" + BIDI_CONTROLS + "]")
_SENTENCE_SPLIT = re.compile(r"[.؟!\n]+")


def fetch_extracts(batch: int = 20, retries: int = 3) -> list:
    params = {
        "action": "query",
        "format": "json",
        "generator": "random",
        "grnnamespace": "0",
        "grnlimit": str(batch),
        "prop": "extracts",
        "explaintext": "1",
        "exchars": "1500",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    last_error = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = json.loads(response.read().decode("utf-8"))
            pages = payload.get("query", {}).get("pages", {})
            return [page.get("extract", "") for page in pages.values()]
        except Exception as error:  # noqa: BLE001 - network flakiness, retried
            last_error = error
            time.sleep(1 + attempt)
    raise RuntimeError(f"Wikipedia API failed: {last_error}")


def sentences_from(text: str) -> list:
    out = []
    for raw in _SENTENCE_SPLIT.split(text):
        sentence = raw.strip()
        if len(sentence) >= 20 and arabic_ratio(sentence) >= 0.5:
            out.append(sentence)
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=2000, help="sentences to collect")
    parser.add_argument("--out", default="benchmarks/wikipedia_results.json")
    args = parser.parse_args()

    sentences: list = []
    articles = 0
    while len(sentences) < args.target:
        for extract in fetch_extracts():
            articles += 1
            sentences.extend(sentences_from(extract))
        print(f"  collected {len(sentences)} sentences from {articles} articles", flush=True)

    sentences = sentences[: args.target]

    chars_raw = sum(len(s) for s in sentences)
    tashkeel = sum(1 for s in sentences if _TASHKEEL.search(s))
    bidi = sum(1 for s in sentences if _BIDI.search(s))
    arabic_digits = sum(1 for s in sentences if has_arabic_digits(s))
    tatweel = sum(1 for s in sentences if "\u0640" in s)

    started = time.perf_counter()
    normalized = [normalize(s) for s in sentences]
    elapsed = time.perf_counter() - started

    chars_norm = sum(len(s) for s in normalized)
    raw_tokens = [t for s in sentences for t in s.split()]
    norm_tokens = [t for s in normalized for t in s.split()]

    results = {
        "source": "Arabic Wikipedia random articles via ar.wikipedia.org API",
        "collected_at": time.strftime("%Y-%m-%d"),
        "articles": articles,
        "sentences": len(sentences),
        "chars_raw": chars_raw,
        "chars_normalized": chars_norm,
        "chars_removed_pct": round(100 * (chars_raw - chars_norm) / chars_raw, 2),
        "sentences_with_tashkeel_pct": round(100 * tashkeel / len(sentences), 2),
        "sentences_with_tatweel_pct": round(100 * tatweel / len(sentences), 2),
        "sentences_with_bidi_controls_pct": round(100 * bidi / len(sentences), 2),
        "sentences_with_arabic_indic_digits_pct": round(100 * arabic_digits / len(sentences), 2),
        "tokens": len(raw_tokens),
        "distinct_tokens_raw": len(set(raw_tokens)),
        "distinct_tokens_normalized": len(set(norm_tokens)),
        "vocabulary_reduction_pct": round(100 * (1 - len(set(norm_tokens)) / len(set(raw_tokens))), 2),
        "throughput_sentences_per_second": round(len(sentences) / elapsed, 1),
        "example_raw": sentences[0][:120],
        "example_normalized": normalized[0][:120],
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
