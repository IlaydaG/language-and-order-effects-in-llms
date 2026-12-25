"""50 temel vakayı ve üç sürümünü üretir: python generate.py -> cases.json"""
import json
import random

SEED = 42
N_CASES = 50
N_STEPS = 4

# ad: (ilgi hali, yönelme hali)
NAMES = {"Ali": ("Ali'nin", "Ali'ye"), "Ayşe": ("Ayşe'nin", "Ayşe'ye"),
         "Can": ("Can'ın", "Can'a"), "Ece": ("Ece'nin", "Ece'ye"),
         "Mert": ("Mert'in", "Mert'e")}
MOVES = {"north": (0, 1), "south": (0, -1), "east": (1, 0), "west": (-1, 0)}
TR_REL = {"north": "kuzeyindedir", "south": "güneyindedir",
          "east": "doğusundadır", "west": "batısındadır"}
EN_TO_TR = {"north": "kuzey", "south": "güney", "east": "doğu", "west": "batı",
            "northeast": "kuzeydoğu", "northwest": "kuzeybatı",
            "southeast": "güneydoğu", "southwest": "güneybatı"}
LABELS = list(EN_TO_TR)

TR_END = (" Seçenekler: kuzey, güney, doğu, batı, kuzeydoğu, kuzeybatı, güneydoğu, "
          'güneybatı. Cevabını son satırda "CEVAP: yön" biçiminde yaz.')
EN_END = (" Options: north, south, east, west, northeast, northwest, southeast, "
          'southwest. Write your answer on the last line as "ANSWER: direction".')


def solve(directions):
    """Cevap programı: hareketleri toplar. Geçersiz vakada None döner."""
    x = y = 0
    visited = {(0, 0)}
    for d in directions:
        x, y = x + MOVES[d][0], y + MOVES[d][1]
        if (x, y) in visited:                    # iki kişi aynı karede olamaz
            return None
        visited.add((x, y))
    if x and y and abs(x) != abs(y):             # tam çapraz değil
        return None
    return (("north" if y > 0 else "south" if y < 0 else "")
            + ("east" if x > 0 else "west" if x < 0 else ""))


def make_case(case_id, directions, people, rng):
    relations = [{"entity": people[i + 1], "direction": d, "reference": people[i]}
                 for i, d in enumerate(directions)]
    tr = [f"{r['entity']}, {NAMES[r['reference']][0]} bir kare {TR_REL[r['direction']]}."
          for r in relations]
    en = [f"{r['entity']} is one square {r['direction']} of {r['reference']}."
          for r in relations]
    order = list(range(len(tr)))
    while order == sorted(order):
        rng.shuffle(order)
    first, last = people[0], people[-1]
    q_tr = f"{last}, {NAMES[first][1]} göre hangi yöndedir?" + TR_END
    q_en = f"In which direction is {last} from {first}?" + EN_END
    answer = solve(directions)
    return {
        "id": f"case_{case_id:02d}",
        "relations": relations,
        "question": {"entity": last, "reference": first},
        "answer_tr": EN_TO_TR[answer],
        "answer_en": answer,
        "shuffled_order": order,
        "prompts": {
            "tr_ordered": " ".join(tr + [q_tr]),
            "en_ordered": " ".join(en + [q_en]),
            "tr_shuffled": " ".join([tr[i] for i in order] + [q_tr]),
        },
    }


def main():
    rng = random.Random(SEED)
    cases, used = [], set()
    for i in range(N_CASES):
        target = LABELS[i % len(LABELS)]         # doğru cevaplar dengeli olsun
        while True:
            directions = tuple(rng.choices(list(MOVES), k=N_STEPS))
            if directions not in used and solve(directions) == target:
                break
        used.add(directions)                     # aynı yol iki kez sorulmasın
        cases.append(make_case(i + 1, directions, rng.sample(list(NAMES), N_STEPS + 1), rng))
    with open("cases.json", "w", encoding="utf-8") as f:
        json.dump(cases, f, ensure_ascii=False, indent=2)
    print(len(cases), "vaka yazıldı.")


if __name__ == "__main__":
    main()
