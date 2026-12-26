# Pilot denemeleri

Aynı 10 pilot vaka dört ayarla soruldu (model başına 30 cevap). Ayar, doğruluğa göre değil, geçersiz
cevap sayısına göre seçildi. Pilot vakaları asıl testte kullanılmaz.

| Deneme | Dosya | Ayar | Trendyol geçersiz | Qwen geçersiz |
|---|---|---|---|---|
| 1 | `trial1_answers.jsonl` | Sistem mesajı: "You are a helpful assistant." | 28 / 30 | 0 / 30 |
| 2 | `trial2_answers.jsonl` | Adım adım çözüm ve cevap biçimi isteyen İngilizce sistem mesajı | 13 / 30 | 1 / 30 |
| 3 | `trial3_answers.jsonl` | Aynı istek, sorunun dilinde | 15 / 30 | 1 / 30 |
| **4 (seçilen)** | `../pilot_answers.jsonl` | 3. ayar ve yalnızca son cevabı isteyen ikinci adım | **1 / 30** | **1 / 30** |

3. ve 4. denemede ilk adımın 60 cevabı birebir aynıdır. İlk adımda geçerli olan 44 cevabın hiçbiri
ikinci adımda değişmemiştir.

Bir denemeyi puanlamak için: `python score.py pilot_trials/trial1_answers.jsonl pilot_cases.json`
