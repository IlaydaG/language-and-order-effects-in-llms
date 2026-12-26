# Puanlama, eşdeğerlik denetimi ve hata incelemesi

> Taslak. `[...]` ile işaretli yerler gerçek cevaplar alındıktan sonra doldurulacak.

## Puanlama yöntemi

Her soru iki adımda sorulur. Model önce soruyu çözer, sonra aynı sohbette yalnızca son cevabını
`CEVAP: yön` (İngilizcede `ANSWER: direction`) biçiminde yazar. Yalnızca ikinci adımın cevabı
puanlanır; çözüm de ham dosyada `solution` alanında saklanır. İkinci adım pilotta eklendi, çünkü
Trendyol tek adımda 30 cevabın 28'inde istenen biçime uymadı. Pilot denemeleri:
[pilot_trials](pilot_trials/README.md).

Cevaplar `score.py` ile otomatik puanlanır. Cevaptaki son `CEVAP:` (İngilizcede `ANSWER:`) satırı
alınır; boşluklar, büyük-küçük harf farkı, baştaki ve sondaki noktalama giderilir. Türkçe I/ı ve
İ/i harfleri ayrıca dönüştürülür. Kalan metin doğru etiketle birebir karşılaştırılır. Satır yoksa
veya etiket sekiz yönden biri değilse cevap geçersiz sayılır ve yanlış puanlanır. Ham cevaplar
değiştirilmez.

Aynı 50 vaka her koşulda sorulduğu için koşullar eşleştirilmiş olarak, kesin ve iki yönlü McNemar
testiyle karşılaştırılır. İngilizce sıralı ve Türkçe karışık koşulların her biri yalnızca Türkçe
sıralı koşulla karşılaştırılır. En sık etiketi hep seçmenin doğruluğu 7/50 = %14'tür.

## Türkçe ve İngilizce sürümlerin eşdeğerliği

İki sürüm aynı yapısal veriden üretilir. `test_cases.py` 50 vakanın tamamında metinleri geri
okuyarak ilişkilerin, sorunun ve doğru cevabın iki dilde aynı olduğunu denetler. Buna ek olarak
grup üyeleri 10 vakayı elle karşılaştırır ([manual_check.md](manual_check.md)).

[Form doldurulduktan sonra elle karşılaştırmanın sonucu]

## Sonuçlar

[`answers_results.md` içindeki iki tablo]

[Koşul 1 ile 2 ve 1 ile 3 arasındaki farkların yorumu]

## Hata incelemesi

Yanlış cevaplar `errors.py` ile sınıflandırılır. Geçerli ama yanlış yönler, doğru yönle aradaki
açıya göre ayrılır:

- **45°:** Cevap komşu yöndür; örneğin kuzeydoğu yerine kuzey.
- **90° ve 135°:** Cevap doğru yönden daha uzaktır.
- **180°:** Cevap tam ters yöndür; olası bir neden, sorudaki iki kişinin yer değiştirmesidir.

Geçersiz cevaplar üçe ayrılır: 512 token sınırında kesilenler, cevap satırı olmayanlar ve
satırı olup etiketi geçersiz olanlar. Bu sınıflar yalnızca son cevaba bakar; hatanın nedeni ham
cevap okunarak `answers_errors.csv` dosyasının `note` sütununa yazılır.

[`answers_errors.md` içindeki tablo]

[Elle okunan yanlış cevap sayısı, görülen örüntüler ve 2-3 örnek]

## Sınırlılıklar

- Koşul başına 50 vaka vardır; küçük farklar istatistiksel olarak ayırt edilemeyebilir.
- Yalnızca dört adımlı yollar ve iki adet 7B model denenmiştir; sonuçlar bunların dışına genellenemez.
- Modeller 4-bit quantization ile çalıştırılır; tam hassasiyetteki sonuçlar farklı olabilir.
- Cevap biçimine uymayan doğru bir yön de yanlış sayılır; bu yüzden geçersiz sayısı ayrıca verilir.
