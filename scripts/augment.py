"""Ask Claude for natural spoken paraphrases of seed commands.

Seeds are sampled from the v1 grammar, stratified by intent, and split into
a dev half (used to revise the grammar) and a test half (only used to
report coverage). Output: data/paraphrases.jsonl, one line per paraphrase.
"""
import argparse
import json
import random
import re
import subprocess
from collections import defaultdict
from pathlib import Path

import anthropic
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
MODEL = "claude-opus-5-5"
PER_SEED = 6
SEEDS_PER_INTENT = {"set_alarm": 14, "weather": 10, "rain_check": 6, "call": 8,
                    "message": 8, "play_music": 8, "cancel_alarm": 2,
                    "pause_music": 1, "volume_up": 1, "volume_down": 1}

SYSTEM = """You write test data for a Turkish voice assistant on a phone.
For each command you get, write different ways a native Turkish speaker would \
naturally say the same request out loud. Rules:
- Same meaning and the same slot values: same city, person, artist, day, day part and time.
- Vary wording, word order, politeness and everyday spoken forms, the way people really talk.
- Write in standard Turkish spelling, with an apostrophe before suffixes on proper names.
- One sentence each, no numbering, no quotes, no explanations."""

SCHEMA = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "paraphrases": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["id", "paraphrases"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["items"],
    "additionalProperties": False,
}


def pick_seeds(rows, rng):
    by_intent = defaultdict(list)
    for r in rows:
        by_intent[r["intent"]].append(r)
    seeds = []
    for intent, n in SEEDS_PER_INTENT.items():
        pool = by_intent[intent]
        seeds.extend(rng.sample(pool, min(n, len(pool))))
    for i, s in enumerate(seeds):
        s["id"] = f"s{i:03d}"
    # stratified dev/test split
    split = {}
    for intent in SEEDS_PER_INTENT:
        ids = [s["id"] for s in seeds if s["intent"] == intent]
        rng.shuffle(ids)
        for j, sid in enumerate(ids):
            split[sid] = "dev" if j % 2 == 0 else "test"
    for s in seeds:
        s["split"] = split[s["id"]]
    return seeds


def ask(client, batch):
    prompt = f"Write {PER_SEED} paraphrases for each command.\n\n" + "\n".join(
        f'{s["id"]}: {s["text"]}' for s in batch)
    resp = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
        messages=[{"role": "user", "content": prompt}],
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError(f"refused: {resp.stop_details}")
    text = next(b.text for b in resp.content if b.type == "text")
    return json.loads(text)["items"], resp.usage


AGY = Path.home() / "AppData" / "Local" / "agy" / "bin" / "agy.exe"
AGY_MODEL = "gemini-3.8-flash-high"


def ask_agy(batch):
    """Same request through the Antigravity CLI (Gemini). Text in, JSON text out."""
    prompt = (SYSTEM + "\nDo not use any tools. Reply with JSON only, matching: "
              '{"items": [{"id": "...", "paraphrases": ["...", ...]}]}\n\n'
              f"Write {PER_SEED} paraphrases for each command.\n\n"
              + "\n".join(f'{s["id"]}: {s["text"]}' for s in batch))
    out = subprocess.run([str(AGY), "-p", prompt, "--model", AGY_MODEL, "--print-timeout", "600s"],
                         capture_output=True, text=True, encoding="utf-8", timeout=700).stdout
    m = re.search(r"\{.*\}", out, re.S)
    if not m:
        raise RuntimeError(f"no JSON in agy output: {out[:300]!r}")
    return json.loads(m.group(0))["items"], None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["claude", "agy"], default="claude")
    args = ap.parse_args()
    load_dotenv(ROOT / ".env")
    rows = [json.loads(l) for l in open(ROOT / "data" / "grammars_v1_sentences.jsonl", encoding="utf-8")]
    seeds = pick_seeds(rows, random.Random(7))
    with open(ROOT / "data" / "seeds.jsonl", "w", encoding="utf-8") as f:
        for s in seeds:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    client = anthropic.Anthropic(max_retries=4) if args.backend == "claude" else None
    by_id = {s["id"]: s for s in seeds}
    out, cost_in, cost_out = [], 0, 0
    for i in range(0, len(seeds), 10):
        if args.backend == "claude":
            items, usage = ask(client, seeds[i:i + 10])
            cost_in += usage.input_tokens
            cost_out += usage.output_tokens
        else:
            items, _ = ask_agy(seeds[i:i + 10])
        for it in items:
            s = by_id.get(it["id"])
            if not s:
                continue
            for p in it["paraphrases"]:
                out.append({"generator": MODEL if args.backend == "claude" else AGY_MODEL,
                            "seed_id": s["id"], "split": s["split"], "seed_text": s["text"],
                            "intent": s["intent"], "slots": s["slots"], "text": p.strip()})
        print(f"batch {i // 10 + 1}: {len(out)} paraphrases so far")
    with open(ROOT / "data" / "paraphrases.jsonl", "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    usd = cost_in * 4 / 1e6 + cost_out * 20 / 1e6
    print(f"{len(out)} paraphrases ({args.backend}), {cost_in} in / {cost_out} out tokens, ~${usd:.2f}")


if __name__ == "__main__":
    main()
