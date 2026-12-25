# Dil ve cümle sırası, büyük dil modellerinin yön bulma doğruluğunu etkiliyor mu?

Aynı 50 yön bulma problemi iki modele üç koşulda sorulur: Türkçe sıralı, İngilizce sıralı ve
Türkçe karışık. Ayrıntılar: [PROJECT_PLAN.pdf](PROJECT_PLAN.pdf)

**Modeller:** Trendyol-LLM-7B-chat-v4.1.0 ve Qwen2.5-7B-Instruct

## Dosyalar

| Dosya | Görevi |
|---|---|
| `generate.py` → `cases.json` | 50 vakayı ve üç sürümünü üretir |
| `pilot.py` → `pilot_cases.json` | Asıl testte olmayan yollardan 10 pilot vaka üretir |
| `run_models.ipynb` | Modelleri Google Colab'da çalıştırır, ham cevapları kaydeder |
| `score.py` | Ham cevapları puanlar, sonuç tablosunu yazar |
| `test_cases.py`, `test_score.py` | Vakaları ve puanlamayı denetler |

## Çalıştırma

Yerel kod yalnızca Python 3 ister; ek paket gerekmez.

```
python test_cases.py
python test_score.py
```

1. `run_models.ipynb` dosyasını Colab'da T4 GPU ile açın ve `PILOT = True` ile çalıştırın.
2. İnen dosyayı bu klasöre koyun: `python score.py pilot_answers.jsonl pilot_cases.json`
3. Ayarları sabitleyin, not defterini `PILOT = False` ile çalıştırın: `python score.py`

## Sonuçlar

Henüz çalıştırılmadı.
