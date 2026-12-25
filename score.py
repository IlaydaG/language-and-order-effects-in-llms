"""Ham cevapları puanlar: python score.py [answers.jsonl] [cases.json]

Ham cevap dosyasını değiştirmez. Yazdıkları: <ad>_scored.csv ve <ad>_results.md
"""
import csv
import json
import re
import string
import sys
import unicodedata
from math import comb
from pathlib import Path

from generate import EN_TO_TR

MODELS = {"Trendyol/Trendyol-LLM-7B-chat-v4.1.0": "Trendyol 7B v4.1.0",
          "Qwen/Qwen2.5-7B-Instruct": "Qwen2.5 7B"}
CONDITIONS = {"tr_ordered": "1. Türkçe, sıralı", "en_ordered": "2. İngilizce, sıralı",
              "tr_shuffled": "3. Türkçe, karışık"}
VALID = {"tr": set(EN_TO_TR.values()), "en": set(EN_TO_TR)}
KEY = {"tr": "CEVAP", "en": "ANSWER"}
PUNCT = string.punctuation + "“”‘’«»…"


def normalize(text, lang):
    text = unicodedata.normalize("NFC", text)
    if lang == "tr":                             # Python'da "I".lower() == "i" olur
        text = text.replace("I", "ı").replace("İ", "i")
    return "".join(text.lower().split()).strip(PUNCT)


def parse(answer, lang):
    """Son CEVAP: / ANSWER: satırındaki etiketi döner; yoksa veya geçersizse None."""
    found = re.findall(KEY[lang] + r"[ \t*_]*:([^\r\n]*)", answer, re.IGNORECASE)
    if not found:
        return None
    label = normalize(found[-1], lang)
    return label if label in VALID[lang] else None


def mcnemar(b, c):
    """Kesin, iki yönlü McNemar p değeri. b ve c: yalnızca bir koşulda doğru olan vakalar."""
    n = b + c
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n)


def score(answers, cases):
    """(model, koşul, vaka) -> puanlanmış satır. Eksik veya tekrarlı cevapta hata verir."""
    cases = {c["id"]: c for c in cases}
    rows = {}
    for a in answers:
        key = (a["model"], a["condition"], a["case_id"])
        if key in rows:
            raise ValueError(f"tekrarlı cevap: {key}")
        lang = a["condition"][:2]
        label = parse(a["answer"], lang)
        gold = cases[a["case_id"]]["answer_" + lang]
        rows[key] = {"model": a["model"], "condition": a["condition"], "case_id": a["case_id"],
                     "gold": gold, "label": label or "", "correct": int(label == gold),
                     "invalid": int(label is None), "truncated": int(a["truncated"])}
    expected = {(m, k, i) for m in MODELS for k in CONDITIONS for i in cases}
    if set(rows) != expected:
        raise ValueError(f"{len(expected - set(rows))} cevap eksik, "
                         f"{len(set(rows) - expected)} beklenmeyen cevap var")
    return rows


def report(rows, ids):
    out = ["| Model | Condition | Correct / total | Accuracy | Invalid | Truncated |",
           "|---|---|---|---|---|---|"]
    n = len(ids)
    for m, m_name in MODELS.items():
        for k, k_name in CONDITIONS.items():
            r = [rows[m, k, i] for i in ids]
            good, bad, cut = (sum(x[f] for x in r) for f in ("correct", "invalid", "truncated"))
            out.append(f"| {m_name} | {k_name} | {good} / {n} | {good / n:.0%} | {bad} | {cut} |")
    out += ["", "| Model | Karşılaştırma | Yalnızca 1 doğru | Yalnızca diğeri doğru | McNemar p |",
            "|---|---|---|---|---|"]
    for m, m_name in MODELS.items():
        for k in ("en_ordered", "tr_shuffled"):
            pairs = [(rows[m, "tr_ordered", i]["correct"], rows[m, k, i]["correct"]) for i in ids]
            b, c = pairs.count((1, 0)), pairs.count((0, 1))
            out.append(f"| {m_name} | 1 ile {CONDITIONS[k]} | {b} | {c} | {mcnemar(b, c):.3f} |")
    return "\n".join(out) + "\n"


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "answers.jsonl")
    cases_path = Path(sys.argv[2] if len(sys.argv) > 2 else "cases.json")
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    with path.open(encoding="utf-8") as f:
        answers = [json.loads(line) for line in f if line.strip()]
    rows = score(answers, cases)
    with path.with_name(path.stem + "_scored.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(next(iter(rows.values()))))
        w.writeheader()
        w.writerows(rows.values())
    text = report(rows, [c["id"] for c in cases])
    path.with_name(path.stem + "_results.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
