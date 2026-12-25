"""cases.json dosyasını metinlerden okuyarak denetler: python test_cases.py"""
import json
import re
from collections import Counter

from generate import EN_TO_TR, solve

TR = {"kuzeyindedir": (0, 1), "güneyindedir": (0, -1),
      "doğusundadır": (1, 0), "batısındadır": (-1, 0)}
EN = {"north": (0, 1), "south": (0, -1), "east": (1, 0), "west": (-1, 0)}
NAME = {(0, 1): "north", (0, -1): "south", (1, 0): "east", (-1, 0): "west",
        (1, 1): "northeast", (-1, 1): "northwest", (1, -1): "southeast", (-1, -1): "southwest"}


def read(text, lang):
    """Metindeki ilişkileri ve soruyu okur."""
    if lang == "tr":
        rel = [(a, b, TR[d]) for a, b, d in re.findall(r"(\w+), (\w+)'\w+ bir kare (\w+)\.", text)]
        ask = re.search(r"(\w+), (\w+)'\w+ göre hangi", text).groups()
    else:
        rel = [(a, b, EN[d]) for a, d, b in re.findall(r"(\w+) is one square (\w+) of (\w+)\.", text)]
        ask = re.search(r"direction is (\w+) from (\w+)\?", text).groups()
    return rel, ask


def answer(rel, ask):
    pos = {ask[1]: (0, 0)}
    while len(pos) < 5:
        for a, b, (dx, dy) in rel:
            if b in pos:
                pos[a] = (pos[b][0] + dx, pos[b][1] + dy)
            elif a in pos:
                pos[b] = (pos[a][0] - dx, pos[a][1] - dy)
    assert len(set(pos.values())) == 5, "iki kişi aynı karede"
    x, y = pos[ask[0]]
    assert not (x and y) or abs(x) == abs(y), "tam çapraz değil"
    return NAME[((x > 0) - (x < 0), (y > 0) - (y < 0))]


# Cevap programı, elle çözülmüş örneklerde doğru mu?
assert solve(["north", "east", "north", "east"]) == "northeast"   # plandaki örnek
assert solve(["north", "east", "south"]) == "east"                # ders sitesindeki örnek
assert solve(["north", "south"]) is None                          # çakışma
assert solve(["north", "north", "east"]) is None                  # eşit olmayan uzaklık

cases = json.load(open("cases.json", encoding="utf-8"))
assert len(cases) == 50 and len({c["id"] for c in cases}) == 50
for c in cases:
    p = c["prompts"]
    r1, a1 = read(p["tr_ordered"], "tr")
    r2, a2 = read(p["en_ordered"], "en")
    r3, a3 = read(p["tr_shuffled"], "tr")
    assert len(r1) == 4 and r1 == r2 and a1 == a2 == a3, c["id"]   # Türkçe = İngilizce
    assert r3 != r1 and sorted(r3) == sorted(r1), c["id"]          # yalnızca sıra değişmiş
    assert answer(r1, a1) == answer(r2, a2) == answer(r3, a3) == c["answer_en"], c["id"]
    assert EN_TO_TR[c["answer_en"]] == c["answer_tr"], c["id"]

print("Tüm kontroller geçti.")
print(dict(Counter(c["answer_tr"] for c in cases)))
