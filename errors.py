"""Yanlış cevapları sınıflandırır: python errors.py [answers.jsonl] [cases.json]

Yazdıkları: <ad>_errors.csv (elle inceleme için, "note" sütunu boş) ve <ad>_errors.md
"""
import csv
import json
import re
import sys
from pathlib import Path

from generate import EN_TO_TR
from score import CONDITIONS, KEY, MODELS, score

COMPASS = ["north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"]
ANGLE = {label: 45 * i for i, en in enumerate(COMPASS) for label in (en, EN_TO_TR[en])}
TYPES = ["45° sapma", "90° sapma", "135° sapma", "180° (ters yön)",
         "geçersiz: kesilmiş", "geçersiz: satır yok", "geçersiz: etiket"]


def error_type(row, answer):
    """Puanlanmış satırın hata türünü döner; cevap doğruysa None."""
    if row["correct"]:
        return None
    if row["invalid"]:
        if row["truncated"]:
            return "geçersiz: kesilmiş"
        has_line = re.search(KEY[row["condition"][:2]] + r"[ \t*_]*:", answer, re.IGNORECASE)
        return "geçersiz: etiket" if has_line else "geçersiz: satır yok"
    diff = abs(ANGLE[row["label"]] - ANGLE[row["gold"]])
    return TYPES[min(diff, 360 - diff) // 45 - 1]


def find_errors(answers, cases):
    rows = score(answers, cases)
    errors = []
    for a in answers:
        row = rows[a["model"], a["condition"], a["case_id"]]
        kind = error_type(row, a["answer"])
        if kind:
            prompt = next(c["prompts"][a["condition"]] for c in cases if c["id"] == a["case_id"])
            errors.append({"model": a["model"], "condition": a["condition"],
                           "case_id": a["case_id"], "gold": row["gold"], "label": row["label"],
                           "error_type": kind, "prompt": prompt,
                           "solution": a.get("solution", ""), "answer": a["answer"], "note": ""})
    return errors


def summary(errors):
    out = ["| Model | Koşul | " + " | ".join(TYPES) + " | Toplam |",
           "|---|---|" + "---|" * (len(TYPES) + 1)]
    for m, m_name in MODELS.items():
        for k, k_name in CONDITIONS.items():
            kinds = [e["error_type"] for e in errors if (e["model"], e["condition"]) == (m, k)]
            counts = [kinds.count(t) for t in TYPES] + [len(kinds)]
            out.append(f"| {m_name} | {k_name} | " + " | ".join(map(str, counts)) + " |")
    return "\n".join(out) + "\n"


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "answers.jsonl")
    cases_path = Path(sys.argv[2] if len(sys.argv) > 2 else "cases.json")
    csv_path = path.with_name(path.stem + "_errors.csv")
    if csv_path.exists():
        sys.exit(f"{csv_path} zaten var; elle yazılmış notlar silinmesin diye üzerine yazılmadı.")
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    with path.open(encoding="utf-8") as f:
        answers = [json.loads(line) for line in f if line.strip()]
    errors = find_errors(answers, cases)
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["model", "condition", "case_id", "gold", "label",
                                          "error_type", "prompt", "solution", "answer", "note"])
        w.writeheader()
        w.writerows(errors)
    text = summary(errors)
    path.with_name(path.stem + "_errors.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
