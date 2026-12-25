"""Puanlama kodunu denetler: python test_score.py"""
import json

from score import CONDITIONS, MODELS, mcnemar, parse, report, score

for answer, lang, expected in [
    ("Adımlar...\nCEVAP: kuzeydoğu", "tr", "kuzeydoğu"),
    ("CEVAP: BATI", "tr", "batı"),                       # I -> ı
    ("Cevap:  Kuzeybatı. ", "tr", "kuzeybatı"),
    ("**CEVAP:** güney", "tr", "güney"),
    ("**CEVAP: güney**", "tr", "güney"),
    ("CEVAP: gu\u0308ney", "tr", "güney"),               # ayrık yazılmış ü
    ("CEVAP: kuzey doğu", "tr", "kuzeydoğu"),            # boşluk farkı
    ("CEVAP: kuzey\nDüzeltme:\nCEVAP: doğu", "tr", "doğu"),
    ("ANSWER: SouthWest.", "en", "southwest"),
    ("Cevap kuzeydir.", "tr", None),                     # satır yok
    ("CEVAP: yön", "tr", None),
    ("CEVAP: kuzey veya doğu", "tr", None),
    ("CEVAP: north", "tr", None),                        # yanlış dilde etiket
    ("CEVAP:\nkuzey", "tr", None),
    ("", "en", None),
]:
    assert parse(answer, lang) == expected, (answer, parse(answer, lang))

assert mcnemar(0, 0) == 1 and mcnemar(5, 5) == 1
assert abs(mcnemar(0, 6) - 0.03125) < 1e-12              # 2 * (1/2)^6

# Uçtan uca: yapay cevaplar. Karışık koşulda ilk 6 vaka cevapsız bırakılır.
for name, n in (("cases.json", 50), ("pilot_cases.json", 10)):
    cases = json.load(open(name, encoding="utf-8"))
    assert len(cases) == n
    fake = [{"model": m, "condition": k, "case_id": c["id"], "truncated": False,
             "answer": "" if k == "tr_shuffled" and j < 6 else
             ("CEVAP: " + c["answer_tr"] if k[:2] == "tr" else "ANSWER: " + c["answer_en"])}
            for m in MODELS for k in CONDITIONS for j, c in enumerate(cases)]
    text = report(score(fake, cases), [c["id"] for c in cases])
    assert text.count(f"| {n} / {n} | 100% | 0 |") == 4
    assert text.count(f"| {n - 6} / {n} |") == 2 and text.count("| 6 | 0 | 0.031 |") == 2
    for broken in (fake[:-1], fake + fake[:1]):
        try:
            score(broken, cases)
        except ValueError:
            pass
        else:
            raise AssertionError("eksik veya tekrarlı cevap fark edilmedi")

paths = [{tuple(r["direction"] for r in c["relations"]) for c in json.load(open(f, encoding="utf-8"))}
         for f in ("cases.json", "pilot_cases.json")]
assert not paths[0] & paths[1], "pilot yolu asıl testte de var"

print("Tüm puanlama kontrolleri geçti.")
