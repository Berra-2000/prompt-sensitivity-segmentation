# Laboro Tomato | Metin istemi değişince domates maskesi nasıl değişiyor?

**Danışman değerlendirmesi için protokol taslağı • 15 Aralık 2026 • v0.2**

## 1. Ana soru ve karar ölçütü

Aynı görüntüde “tomatoes” ifadesine “all” eklenince oluşan IoU değişimi üç model arasında farklı mı? Pilot sonuçları bu soruyu seçmemizi sağladı. Yeni doğrulama yalnız ayrılmış test bölümünde yapılacak. Bu taslak ön kayıt sayılmaz.

Pilotun 20 görüntüsünde P5 eksi P2 ortalama değişimi SAM 3 için +0,61, Grounding DINO + SAM 2.1 için −2,33, YOLOE-26 için −34,04 yüzde puandı. Grounding DINO hattında ID 616 çıkarıldığında fark +0,44 puana döndü. Pilot görüntülerini dışlamadan bu gözlemi ayrıca raporla. Yeni örneklemde yönü varsayma.

## 2. Veri ve çalışma sırası

1. Resmî ayrımı koru. Veri envanterinde eğitim bölümündeki 643 ve test bölümündeki 161 dosyayı COCO kimlikleri, dosya adları, boyutlar ve SHA-256 ile eşleştir. Kimlikleri bölümle birlikte sakla. Aynı veya çok benzer kareleri ve varsa bitki/çekim gruplarını incele. Bölümler arası çakışmayı test skorlarını görmeden kaydet. Resmî sonuç yanında çakışmasız duyarlılık analizi ver.
2. Eğitim bölümünde 20 pilot ve 5 kalibrasyon kimliğinin ayrık olduğunu doğrula. Kalan 618 görüntü geliştirme sonuçlarının daha geniş ölçekte incelenmesini sağlar. Beş kalibrasyon görüntüsü ana testin parçası olamaz. Denetimsiz çıkarımda bu 643 görüntüyle ağırlık güncellenmez.
3. Önce pilotta P1–P5’i yeniden üret ve eski sonuçlarla karşılaştır. Görüntü yönünü EXIF bilgisiyle düzelt, COCO boyutları ve anotasyon üzerine bindirmeyle denetle. Farkların nedenini çözmeden geniş çalıştırmaya geçme. Ardından 643 görüntü için matrisi tamamla.
4. Test öncesi metinleri, model sürümlerini, eşikleri, analiz kodunu ve eksik veri kurallarını tarihli olarak sabitle. Teste daha önce ayar seçimi için erişilip erişilmediğini doğrula. Erişildiyse bunu açıkla ve bağımsız doğrulama iddiasını sınırla. Test sonuçlarına göre ayar seçme. 804 görüntü özeti yalnız betimsel ekte yer alır.

## 3. Ana istem listesi

Her satır bağımsız çalıştırılır. Hedef altı sınıftaki anotasyonlu domateslerin piksel birleşimidir. Tekil ifadeler kategori etiketi olarak yorumlanır. Bu bir deney varsayımıdır. İki okuyucu test öncesinde her ifadenin kapsamını bağımsız sınıflandırsın. Anlaşmazlıkları ve nihai kararı kaydet.

| Kod | Tam metin | Karşılaştırma amacı |
|---|---|---|
| P1 | `tomato` | Tekil temel |
| P2 | `tomatoes` | Çoğul temel |
| P3 | `tomato fruit` | Tekil meyve ifadesi |
| P4 | `tomato fruits` | Çoğul meyve ifadesi |
| P5 | `all tomatoes` | Ana karşılaştırma, P2’ye all ekleme |
| P6 | `all tomato fruits` | P4’e all ekleme |
| P7 | `tomatoes in the image` | P2’ye görüntü bağlamı |
| P8 | `tomato fruits in the image` | P4’e görüntü bağlamı |
| P9 | `all tomatoes in the image` | P7’ye all ekleme |
| P10 | `all tomato fruits in the image` | P8’e all ekleme |
| P11 | `a photo of tomatoes` | P2 için fotoğraf kalıbı |
| P12 | `a photo of tomato fruits` | P4 için fotoğraf kalıbı |
| P13 | `the tomatoes` | P2’ye the ekleme |
| P14 | `the tomato fruits` | P4’e the ekleme |
| P15 | `all the tomatoes` | P13’e all ekleme |
| P16 | `all the tomato fruits` | P14’e all ekleme |

P2, P4, P5, P6, P7, P8, P9, P10 dengeli bir 2 × 2 × 2 düzen oluşturur. Üç faktör “tomatoes / tomato fruits”, “all var / yok” ve “in the image var / yok” seçimleridir. Her faktör için diğer ikisi sabitken dört eşleşmiş farkı görüntü içinde ortala. Örneğin all etkisi [(P5−P2)+(P6−P4)+(P9−P7)+(P10−P8)]/4 olur. P2−P1 ve P4−P3 çoğul etkisini, P11−P2 ve P12−P4 fotoğraf kalıbını araştırır. Bunlar ikincil analizlerdir. Kalıp etkisini salt kelime sayısına bağlama.

### Yeni kontrol ve yorum sınırları

P13–P16 ikinci bir 2 × 2 × 2 düzeni tamamlar. P2, P4, P5, P6 ortak temel koşullardır. Bu kez görüntü bağlamı yerine “the” varlığı değişir. İki düzen ortak gözlemler içerir. İki bağımsız tekrar olarak sayılmayacak. “The” ile “in the image” birlikte denenmediğinden bu ikisinin etkileşimi tahmin edilemez.

| Soru | Görüntü başına hesaplanacak IoU farkı |
|---|---|
| Pilot bulgu yeni görüntülerde tekrarlanıyor mu? | P5 − P2 |
| “The” sözcüğü “all” etkisini değiştiriyor mu? | (P15 − P13) − (P5 − P2) |
| Görüntü bağlamı bu etkiyi değiştiriyor mu? | (P9 − P7) − (P5 − P2) |
| Meyve ifadesi bu etkiyi değiştiriyor mu? | (P6 − P4) − (P5 − P2) |

JSON içindeki altı “all” çifti ayrı ayrı ve eşit ağırlıklı ortalama olarak betimlenecek. Birinci düzenin dört çiftlik ortalaması ayrıca verilecek. “Tomatoes” ile “tomato fruits” arasındaki değişim hem sözcük hem biçimbilim içerir. İfadelerin doğal bulunma düzeyini ve kategori mi tek nesne mi çağrıştırdığını iki okuyucu ayrı kaydetsin. P11–P12 bir fotoğrafı hedefliyor gibi yorumlanabileceğinden bu iki satır hariç 14 istemle de dayanıklılık ölçülerini raporla.

## 4. Model ve kayıt kontrolü

- SAM 3 için facebook/sam3, Grounding DINO + SAM 2.1 için grounding-dino-base ve sam2.1-hiera-large, YOLOE-26 için yoloe-26l-seg.pt pilot kayıtlarıyla karşılaştırılarak kesinleştirilsin. Her modelin gerçek ağırlık özeti, paket sürümleri, cihaz, sayısal hassasiyet, giriş boyutu, eşikler, NMS ve maske ölçekleme yöntemi kaydedilsin.
- Pilot ayarları başlangıç adayıdır. YOLOE için bildirilen 960 piksel ve 0,01 güven eşiği aşırı maske üretimine katkıda bulunabilir. Geliştirmede yalnız P2 ve P5 ile 0,01 / 0,10 / 0,25 eşiklerini aynı görüntülerde karşılaştır. Bu ek kontrolü ayrı raporla. Tek modele uygulanan kalibrasyonun model sıralamasını etkileyebileceğini belirt. Ana deneyde her model için tek ayar kullan.
- Her istemi ayrı çalıştır. YOLOE sınıf listesini ve metin önbelleğini her istemde doğrula. DINO’ya gereken son noktayı tutarlı ekle, ham ve işlenmiş metni sakla. DINO kutularını SAM 2.1’e otomatik aktar. Kutu sayısı, güveni, koordinatları ve son maskeleri kaydet. İnsan kutusu veya test anotasyonu modele verilmez.
- Her kayıtta bölüm, görüntü, model, istem, ayar kimliği, durum, süre, tahmin sayısı, TP, FP, FN ve maske yolu bulunsun. Birleşik maskeyi kayıpsız sıkıştırılmış RLE veya ikili PNG olarak sakla. Her 25 görüntüde kontrol noktası oluştur. Teknik hatayı boş tahmin sayma. Eksik işleri aynı ayarlarla tekrarla, çözülemeyenleri ve eşleşmiş örnek sayısını açıkla.

### Notebook denetiminden gelen kontroller

Pilot kayıtları SAM 3 için iki eşiği 0,50, Grounding DINO için iki eşiği 0,25, SAM 2.1 için logit eşiğini 0 ve multimask_output değerini false gösteriyor. YOLOE-26 için retina_masks açık. Eski notebook’ta kalibrasyon hücresi sınıfı yeniden atamıyor. Önceki hücredeki P1 durumuna bağlı kalmış olabilir. Her yeni çağrıda sınıfı açıkça ayarla ve kullanılan metni kaydet.

YOLOE eşik kontrolü 643 geliştirme görüntüsünde P2 ve P5 için 960 pikselde yapılır. 0,01 koşulu ana matristen alınır. İki yeni eşik 643 × 2 × 2 = 2.572 ek değerlendirme getirir. Her eşikte P5−P2 için IoU, FP/GT, kesinlik ve duyarlılık farkını hesapla. Düşüş küçülürse ayara bağlılık olasılığını tartış. Kontrolün sonucuna göre ana koşulu değiştirme.

Kod kontrolü için pilotta ID 27, 30 ve 616 üzerinde P2 ve P5’i ters sırayla yeniden çalıştır. Üç model için 18 ek değerlendirmede aynı istemin ilk ve son maske dosyalarının çözümlenmiş piksel dizilerini karşılaştır. Fark varsa önbellek, sıra ve sayısal tekrarlanabilirlik sorununu araştır. Teste geçmeden önce nedenini kaydet.

## 5. Ölçüm ve istatistik

**Birincil analiz.** Her test görüntüsü ve model için d = IoU(P5) − IoU(P2). Üç model çiftinde aynı görüntünün d değerlerini birbirinden çıkar. Sıfır hipotezi her çift için bu farkın beklenen değerinin sıfır olmasıdır. Üç ortalama farkı yüzde puan olarak raporla. Eşleştirilmiş farkları sıfıra merkezleyerek 50.000 bootstrap örneğiyle iki taraflı yaklaşık p hesapla. Mutlak yeniden örneklem ortalaması gözlenen mutlak ortalamaya eşit veya büyük olanların sayısına 1 ekleyip 50.001’e böl. Üç p için Holm düzeltmesi, aile düzeyinde α = 0,05. Merkezlenmemiş örneklerden noktasal %95 yüzdelik güven aralığı ver. Tohum 42. Aynı yeniden örnekleme indekslerini tüm koşullarda kullan. Çekim grupları biliniyorsa tüm grubu birlikte örnekle, görüntü ağırlıklı ortalamayı yeniden hesapla. Grup sayısı çok azsa çıkarımsal sonuçları keşifsel yorumla. Gruplar bilinmiyorsa görüntü bağımsızlığı varsayımını açıkla.

**İkincil ölçütler.** IoU = TP/(TP+FP+FN). Dice = 2TP/(2TP+FP+FN). Görüntü başına hesapla, görüntülere eşit ağırlık ver. Kesinlik, duyarlılık, FP/GT, FN/GT ve IoU < 0,50 sıklığını ekle. Her görüntü ve modelde 16 IoU’nun standart sapmasını (ddof=0), aralığını, en düşük değerini ve 120 tahmin çifti arasındaki ortalama maske IoU’sunu hesapla. Pilotla karşılaştırma için beş istemi ayrıca özetle. 120 çifti bağımsız örnek sayma. Eşleşmiş farkların medyanı, yön sayıları ve bir görüntü çıkarma analizini ekle.

**Boşluk kuralları.** Hedef varken boş tahmin IoU ve Dice için 0’dır. Hedef yoksa yanlış alarm sıklığı ve alanını ayrı raporla. İki tahmin de boşsa tutarlılık IoU’sunu tanımsız bırakıp sayısını bildir. Biri boşsa 0 ver. Paydası sıfır olan oranları eksik işaretle. Testte görüntüleri başarılarına göre eleme.

### Hata analizi ve raporlama

Eğitim bölümünde anotasyon sayısı için 1, 2–5, 6 ve üzeri gruplarını tanımla. Anotasyonlu piksel oranı için eğitimde belirlenen üçte birlik sınırları testte aynen uygula. Her grupta örnek sayısı, P5−P2 ve FP/GT değişimini bildir. Küçük grupları betimsel yorumla. Birleşik IoU tekil nesne sayım başarısını ölçmez. DINO için aynı görüntüde kutu ve maske değişimini birlikte göster.

Her model için testte P5−P2 dağılımının en düşük, medyana en yakın ve en yüksek değerli görüntüsünü göster. Eşitlikte küçük görüntü kimliğini seç. Hata haritalarında yeşil doğru pozitif, kırmızı yanlış pozitif, mavi yanlış negatif olsun. Anotasyonsuz gerçek meyve olasılığını ayrıca not et ve test etiketlerini sonuca göre değiştirme.

## 6. Ek çalışmalar ve maliyet

**Ayrı hedef deneyi.** R1 green tomatoes, R2 fully ripe tomatoes, R3 half-ripe tomatoes. Her istem için yalnız karşılık gelen iki boyut sınıfının maskelerini birleştir. Sınıf adlarını JSON ile doğrula. Diğer domatesler arka plan sayılır. Üç istemin puanlarını ana hassasiyet hesabına katma. Konum ifadelerini seçim kuralı belirlenene kadar ertele.

**İsteğe bağlı birleştirme.** P2, P4 ve P5 maskelerinde piksel başına en az iki oyla karar ver. Sabit P2 ile kıyasla. Üç çıkarım maliyetini yaz. Bu işlem bir eğitim yöntemi replikasyonu değildir. U-Net++ ve RF-DETR Seg eklenirse yalnız eğitim bölümünde grup ayrımlı eğitim/doğrulama yap. Aynı testte ikili maske doğruluğu sun. İstem duyarlılığı sıralamasına ekleme.

| Bölüm | Görüntü | Ana çıkarım | Maske çifti |
|---|---:|---:|---:|
| Geliştirme | 643 | 30.864 | 231.480 |
| Test | 161 | 7.728 | 57.960 |
| Toplam | 804 | 38.592 | 289.440 |

Ayrı hedef deneyi tüm veri üzerinde 7.236 ek çıkarım getirir. Tekrarlar ve eşik kontrolleri hariç iki kol toplam 45.828 çıkarımdır. Önce 20 pilot görüntüde 16 istem × 3 model için süre ve sıkıştırılmış dosya boyutu ölç. Ana çalışma için bu maliyeti 40,2 ile ölçekle. Model yükleme, depolama ve aktarım payını ayrıca hesapla. Kaynak kısıtında testten örnek silmek yerine isteğe bağlı kolları ertele.

## 7. Literatürden alınan kararlar

Numaralar Danisman_Literatur_Matrisi_23.xlsx ve Akademik_Makale_Ozetleri_23.docx içindeki sırayı izler. Bu metin önceki inceleme notlarına dayanır. Yeni istemler bu projeye özgü önerilerdir.

| Çalışma | Deney tasarımına yansıması |
|---|---|
| 1 · Dubois ve ark., yaprak belirtileri | spot/spots örneğinden tekil ve çoğul çiftleri türetildi. |
| 3 · Wu ve ark. | Tüm örnekler ile kategori hedefleri ayrı değerlendirildi. Metin grupları bu deneye uyarlandı. |
| 5 · SEER | Ortalama yanında en kötü istem başarısı ve dağılımı raporlanacak. |
| 9 · Contextual Amnesia | Olgunluk sınıfı bulunmayan sahnelerde yanlış alarm ayrı ölçülecek. |
| 6 · Deka ve ark., görsel dil ile nesne seçimi | Kutu seçimi ve piksel hataları ayrı izlenecek. |
| 8 · VTPSeg | Görüntü şablonu bağımsız sınanacak. Çoklu aday genişletmesi uygulanmayacak. |
| 12 · YOLOE-26 | İfade değişimi sabit metinsel çıkarım modunda ölçülecek. |
| 16 · CLIPSeg ve 18 · Segment Anyword | Hedef kapsamı korunacak. Test anında metin temsili optimize edilmeyecek. |
| 19 · WildRES | Aynı görüntüde farklı istemlerin maskeleri ikili IoU ile karşılaştırılacak. |
| 22 · Fan ve ark., Segment and Pick Any Fruit | Laboro Tomato üzerindeki seçici hasat görevi ayrı hedef koluna taşındı. |
| 23 · Zhang ve ark., çoklu metin | İstem birleştirme yalnız ek çalışma olarak ele alındı. |

**Danışman kararı.** Önce 16 istemli tek hedef deneyini ve birincil P5−P2 karşılaştırmasını görüş. Ek olgunluk ve denetimli referans deneylerini kaynak planına göre ayrı onayla. Çıktılar model–istem tablosu, fark ve güven aralığı grafiği, hata haritaları, eksik kayıt raporu ve yeniden üretim dosyalarıdır.


## 8. Uygulama sırası ve kayıtlar

1. Pilot klasörünü koru. Yeni yapılandırmayı configs/Laboro_Promptlar_v02.json olarak ayrı tut. Pilot notebook beş isteme sabitlenmiştir. Ana çıkarım ve analiz döngülerini JSON anahtarlarına göre düzenlemeden çalıştırma.
2. Geliştirmede 20 × 3 × 16 = 960 koşulluk deneme yap. Ayarlar değişmezse bu satırları geliştirme toplamına dahil et. Kalan 623 görüntü 29.904 koşuldur. Aynı veri ve sürümle üretilmeyen eski pilot sonuçlarını yeni matrise taşıma.
3. Her kombinasyon için benzersiz anahtar kullan. Model başına geliştirmede 10.288, testte 2.576 ana kayıt beklenir. Eğitim ve test tablolarını ayrı tut. JSON özeti, Git commit kimliği ve ortam bilgilerini çıktılara ekle.
4. Ana matris + eşik kontrolü + sıra kontrolü = 41.182 değerlendirme. Olgunluk kolu da eklenirse 48.418. Yeniden denemeler, eski pilot ve denetimli modeller bu bütçenin dışındadır. Bir değerlendirme bir görüntü–model–istem kombinasyonudur. DINO ve SAM çağrıları tek sistem sayılır.
5. Nihai raporda 161 görüntülük bağımsız tabloları önce ver. Pilot bulgularını ve 643 geliştirme görüntüsünü ayrı tut. Ana karşılaştırma için farkın büyüklüğünü, belirsizliğini ve yönünü birlikte yorumla. Anlamlı olmayan farkı eşdeğerlik olarak sunma.
