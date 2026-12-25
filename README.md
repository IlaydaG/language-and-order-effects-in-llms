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
| `errors.py` | Yanlış cevapları türlerine ayırır, elle inceleme dosyası yazar |
| `test_cases.py`, `test_score.py`, `test_errors.py` | Vakaları, puanlamayı ve hata türlerini denetler |
| `manual_check.md` | 10 vakanın iki dilde elle karşılaştırma formu |
| `report_scoring.md` | Raporun puanlama ve hata incelemesi bölümü (taslak) |

## Çalıştırma

Yerel kod yalnızca Python 3 ister; ek paket gerekmez.

```
python test_cases.py
python test_score.py
python test_errors.py
```

1. `run_models.ipynb` dosyasını Colab'da T4 GPU ile açın ve `PILOT = True` ile çalıştırın.
2. İnen dosyayı bu klasöre koyun: `python score.py pilot_answers.jsonl pilot_cases.json`
3. Ayarları sabitleyin, not defterini `PILOT = False` ile çalıştırın: `python score.py`
4. Yanlış cevapları inceleyin: `python errors.py`, sonra `answers_errors.csv` içindeki `note` sütununu doldurun

## Sonuçlar

Henüz çalıştırılmadı.
