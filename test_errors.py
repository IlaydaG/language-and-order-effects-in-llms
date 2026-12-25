"""Hata sınıflandırmasını denetler: python test_errors.py"""
import json

from errors import error_type, find_errors, summary
from score import CONDITIONS, MODELS, score

cases = json.load(open("cases.json", encoding="utf-8"))
first = cases[0]                                         # doğru cevap: kuzey / north
assert first["answer_tr"] == "kuzey"

for condition, answer, truncated, expected in [
    ("tr_ordered", "CEVAP: kuzey", False, None),
    ("tr_ordered", "CEVAP: kuzeydoğu", False, "45° sapma"),
    ("tr_ordered", "CEVAP: kuzeybatı", False, "45° sapma"),   # 315° değil, 45°
    ("tr_shuffled", "CEVAP: BATI", False, "90° sapma"),
    ("en_ordered", "ANSWER: southeast", False, "135° sapma"),
    ("en_ordered", "ANSWER: south", False, "180° (ters yön)"),
    ("tr_ordered", "Önce Ali", True, "geçersiz: kesilmiş"),
    ("tr_ordered", "Kuzeydedir.", False, "geçersiz: satır yok"),
    ("tr_ordered", "CEVAP: north", False, "geçersiz: etiket"),
]:
    answers = [{"model": m, "condition": k, "case_id": c["id"], "truncated": False,
                "answer": "CEVAP: " + c["answer_tr"] if k[:2] == "tr" else "ANSWER: " + c["answer_en"]}
               for m in MODELS for k in CONDITIONS for c in cases]
    model = next(iter(MODELS))
    changed = {"model": model, "condition": condition, "case_id": first["id"],
               "truncated": truncated, "answer": answer}
    answers = [changed if (a["model"], a["condition"], a["case_id"]) == (model, condition, first["id"])
               else a for a in answers]
    row = score(answers, cases)[model, condition, first["id"]]
    assert error_type(row, answer) == expected, (answer, error_type(row, answer))
    errors = find_errors(answers, cases)
    assert [e["error_type"] for e in errors] == ([expected] if expected else [])
    assert summary(errors).split().count("1") == (2 if expected else 0)   # tür ve toplam

print("Tüm hata sınıflandırma kontrolleri geçti.")
