# Laboro Tomato pilot • 15 Aralık 2026

Bu paket kayıtlı pilotun düzenlenmiş yeniden çalıştırma kopyasıdır. Ham notebook ve tam hassasiyetli sonuçlar ayrı tutulur. Bu kopya GPU üzerinde yeniden denenmedi.

## Kapsam

Eğitim bölümündeki anotasyonlu görüntülerden tohum 42 ile 20 görüntü seçildi. P1–P5 her görüntüde üç modelle ayrı çalıştırıldı. 300 değerlendirme ve 600 maske çifti var. İstatistiksel birim görüntüdür. Pilot, bağımsız test sonucu değildir.

## Colab hazırlığı

1. Yeni GPU oturumunda notebooks/01_laboro_pilot.ipynb dosyasını aç. Pilot kayıtlarında L4, PyTorch 2.14.1+cu130, Transformers 5.24.1 ve Ultralytics 8.4.239 görülüyor. Transformers sürümünü ve SAM 3 erişimini önceden kontrol et. Hugging Face anahtarını yalnız Colab Secrets içinde HF_TOKEN olarak tanımla.
2. Drive içindeki Prompt_Segmentasyon/configs dizinine iki JSON dosyasını kopyala. Prompt_Segmentasyon/Laboro_Tomato/laboro_tomato.zip özgün veri arşivi olmalı. İçindeki laboro_tomato/annotations/train.json ve train/ gereklidir. 352 dosyalık sonuç yedeğini doğrudan kullanma.
3. Yeni oturumda baştan sırayla çalıştır. Pilot_Reruns/run_001 mevcutsa yeni ad seç. İlk kurulum hücresi mevcut klasörde durur. Model ve analiz hücrelerini tekrar çalıştırmak o koşunun çıktılarını değiştirebilir.
4. Her modelde 100 benzersiz görüntü–istem çifti ve 100 maske, toplamda 300 kayıt ve 600 karşılaştırma beklenir. Yeni 12 istemlik taslağı bu akışta kullanma.

## Değişiklikler

Kaynak notebook'taki bağlantı denemeleri, geçici hata ayıklama, önceki başarısız denemeler, tekrarlı görselleştirme ve hücre çıktıları kaldırıldı. Pilot görüntüleri yeniden seçilip kayıtlı kimliklerle karşılaştırılır. YOLOE kalibrasyonunda P1 açıkça atanır. DINO metinlerine son nokta eklenir. Model eşikleri kodda tanımlıdır. pilot_settings.json bunların kaydıdır, ayarları otomatik değiştirmez.

## Sonuçların kaynağı

results/pilot altındaki üç CSV, özgün defterin 72. hücresindeki görüntülenen tablolardan çıkarılmış ve gösterim hassasiyetinde yuvarlanmıştır. Tam CSV dosyaları Drive'da kalır. İstatistiksel testlerde yuvarlanmış özetleri kullanma. Ağırlık revizyonları ve tüm bağımlılıklar kilitlenmediği için birebir aynı çıktı garanti edilmez.
