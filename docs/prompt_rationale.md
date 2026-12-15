# İstem seçimi ve bilimsel gerekçe

**Sürüm 0.2 • Danışman değerlendirmesi için**  
Ana hedef, altı Laboro Tomato sınıfına ait anotasyonların birleşimidir. Aynı görüntü için bu referans sabittir. Metinler araştırmacının İngilizce önerileridir. Türkçe karşılıklar modele verilmez. Bütün ifadelerin anlamsal eşdeğerliği varsayılmıyor.

| Kod | İstem | Neyi ölçüyoruz? | Kontrol ve sınırlılık |
|---|---|---|---|
| P1 | tomato | Kategori adının tekil biçimi | Tek nesne isteği gibi anlaşılabilir. |
| P2 | tomatoes | Çoğul kategori, ana referans | P2−P1 sayı biçimini sınar. |
| P3 | tomato fruit | Meyve organının açık belirtilmesi | P3−P1 bitki ile meyve belirsizliğine duyarlıdır. |
| P4 | tomato fruits | Çoğul meyve ifadesi | P4−P3 çoğulluk, P4−P2 isim öbeği etkisi. |
| P5 | all tomatoes | Açık kapsam | P5−P2 pilot sonrası seçilmiş tek birincil karşıtlık. |
| P6 | all tomato fruits | Kapsam ve organ | P6−P4 ile P5−P2 karşılaştırılır. |
| P7 | tomatoes in the image | Görüntü bağlamı | P7−P2, eklenen ifade uzunluğu da değişir. |
| P8 | tomato fruits in the image | Organ ve görüntü bağlamı | P8−P4, P7−P2 ile birlikte okunur. |
| P9 | all tomatoes in the image | Bağlamda kapsam | P9−P7. |
| P10 | all tomato fruits in the image | Bağlam ve organ sabitken kapsam | P10−P8. |
| P11 | a photo of tomatoes | Fotoğraf kalıbı | P11−P2, fotoğrafın kendisi hedef sanılabilir. |
| P12 | a photo of tomato fruits | Organ ile fotoğraf kalıbı | P12−P4. P11 ve P12 hariç ek analiz yapılır. |
| P13 | the tomatoes | Belirlilik | P13−P2. Belirli bir alt küme çağrışımı olabilir. |
| P14 | the tomato fruits | Organ ile belirlilik | P14−P4. |
| P15 | all the tomatoes | Belirli grubun tümü | P15−P13. |
| P16 | all the tomato fruits | Belirli meyve grubunun tümü | P16−P14. |

## Önceden belirlenen yorum

Her görüntüde ve modelde d = IoU(P5) − IoU(P2). Örneğin d = −0,34 ise P5 ile 34 yüzde puan kayıp vardır. Model A ile B için d(A) − d(B) pozitifse değişim A lehinedir. İki modelin de kayıp yaşaması mümkündür. Eşleştirme birimi görüntüdür. Üç karşılaştırmaya tek Holm düzeltmesi uygulanır. Pilot sonuçları doğrulama kanıtı olarak tekrar kullanılmaz.

İki faktöriyel düzen dört ortak koşul içerir. Ortak satırlar bir kez çalıştırılır. P1, P3, P11 ve P12 bu düzenlerin dışındadır. Bütün istemleri aynı sıklıkla ortalamak yalnız seçilen listeyi tanımlar. Doğal kullanıcı dilinin dağılımı hakkında çıkarım yapılamaz.

## Önceki okumalarla bağlantı

Numaralar 23 çalışmalık danışman matrisine aittir. Bu eşleme önceki çalışma notlarından hazırlanmıştır. Yayın durumu ve kesin bibliyografik bilgiler makale yazımında özgün metinden kontrol edilmelidir.

- 1, Dubois ve arkadaşları, *Text guidance is powerful but prompt-sensitive for weakly-supervised leaf symptom segmentation*. Spot/spots ayrımı tekil ve çoğul çiftleri için örnek oldu.
- 3, Wu ve arkadaşları, *Prompt Group-Aware Training for Robust Text-Guided Nuclei Segmentation*. Tüm nesneler ve kategori hedefleri ayrıldı. Çalışmadaki eğitim yöntemi uygulanmıyor.
- 6, Deka ve arkadaşları, *Prompt Sensitivity in Vision-Language Grounding*, arXiv 2604.17126. Kutu seçimini maske hatasından ayrı incelemek için DINO kutuları ve puanları kaydediliyor.
- 8, *Visual and Text Prompt Segmentation*, DOI 10.1109/ACCESS.2026.3684906. Alan şablonları fotoğraf bağlamı denemesine ilham verdi.
- 12, *YOLOE-26*, arXiv 2602.00168. Metin modu sabit. Güven eşiği etkisi ayrı kontrolde incelenir.
- 19, WildRES. İstemler arası maske örtüşmesi, referansa göre doğruluğun yanında ölçülür.
- 22, Fan ve arkadaşları, *Segment and Pick Any Fruit*. Seçici hasat ifadeleri ayrı hedef gerektirir. R1–R3 için renk/olgunluk sınıfına özgü maskeler kullanılır. Hedef yoksa yanlış alarm ölçülür.
- 23, *Leveraging Multi-Text Joint Prompts in SAM*. Oylama önerisi gelecek ek deneydir. Eğitimli çoklu metin yaklaşımının replikasyonu sayılmaz.

## Danışman görüşmesi öncesi açık kararlar

İki okuyucu her istemi bağımsız olarak tüm meyveler, tek nesne, alt küme veya belirsiz kategorilerinden birine atasın. Ayrı bir sütunda doğallığı 1–5 arasında puanlasın. Anlaşmazlık ve değişiklik gerekçesi saklansın. P11–P12'nin ana listeye alınması, P13–P16'nın doğallığı ve olgunluk kolunun kapsamı testten önce kesinleştirilsin.
