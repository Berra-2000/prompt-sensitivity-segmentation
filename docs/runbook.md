# Uygulama kılavuzu

## Şimdi

README içindeki çevrimdışı kontroller dışında çalıştırma gerekmiyor. Pilot notebook, ana deneyi yönetmez. İki yapılandırmayı karıştırma. Model ayarları src/models.py içinde pilot değerleriyle sabittir. JSON içindeki pilot_reference_settings tarihsel kayıttır. İstem metinleri JSON'dan okunur. Bu sürüm P1–P16 kodlarını ve belirlenmiş karşıtlıkları bekler.

## Danışman değerlendirmesi sonrasında

1. GitHub'a yüklenmiş proje klasörünü Colab'a al ve çalışma dizinini repo kökü yap. CUDA destekli PyTorch ve uyumlu torchvision gerekir. Pilotta PyTorch 2.14.1+cu130 kullanılmıştı. requirements.txt pilot sürümlerini esas alır, temiz ortamda doğrulanmadı. Colab'da %pip install -r requirements.txt çalıştırıp gerekirse oturumu yenile.
2. Drive'ı bağla. Laboro Tomato arşivini /content/laboro_tomato/laboro_tomato altına aç. Bu dizin train, test ve annotations dizinlerini içermeli. SAM 3 erişimi için Colab Secrets kullan. Aşağıdaki satırları Python hücresine yaz. Token çıktısını kaydetme.

~~~python
import os
from google.colab import userdata, drive
drive.mount('/content/drive')
os.environ['HF_TOKEN'] = userdata.get('HF_TOKEN')
~~~

3. Dizinleri, sınıfları, görüntü tekrarlarını ve çekim gruplarını denetle. GPU oturumunda önce tek model ve 20 eğitim görüntüsüyle doğrula. Aşağıdaki komutlar terminal içindir. Colab'da başlarına ünlem ekle. --approved bir kullanıcı beyanıdır. Onay öncesinde çalıştırma.

~~~bash
python -m src.experiment --run --approved --pilot --model sam3 --data /content/laboro_tomato/laboro_tomato --out /content/drive/MyDrive/Prompt_Segmentasyon/outputs/v02
~~~

4. dino_sam21 ve yoloe için ayrı süreçlerde tekrarla. P1–P5 sonuçlarını pilotla kıyasla. Her modelde 320 kayıt beklenir. Isınma, yükleme, toplam süre ve disk kullanımını ölç. Ayarlar aynıysa --pilot seçeneğini kaldırarak eğitim bölümünü tamamla. PNG ve JSON çifti doğrulanmış kayıtlar atlanır. Hatalar işlemi durdurur. Aynı çıktı yolunda eşzamanlı iki iş başlatma. Drive üzerinde çok sayıda dosya üretildiğinden aktarım hızını ve kotayı kontrol et.
5. Ayrı işlemlerde --arm order (üç model), --arm thresholds (yalnız yoloe) ve istenirse --arm targeted ekle. Order kolu P5 sonra P2 çalıştırır. Aynı görüntünün ana koşul maskeleriyle karşılaştır. Eşik kolu 0,10 ve 0,25 kullanır. 0,01 kayıtlarını ana koldan al. Teknik tekrarda farklı kod veya ağırlıkla yeni çıktı kökü seç.
6. Testten önce Git commit, gerçek ağırlık revizyonları, ortam, eşikler, kapsam ve istatistik planını kayda geçir. Onay sonrası --split test --frozen-test ekle. --pilot kullanma. Tüm ana modeller bitmeden istatistikleri hesaplama.

## Ana analiz

~~~bash
python -m src.analyze /content/drive/MyDrive/Prompt_Segmentasyon/outputs/v02/train
~~~

Test için train yerine test yaz. İkinci argüman isteğe bağlı çekim grupları JSON dosyasıdır. Örnek biçim {"25":"sera1","27":"sera1"}. Tüm analiz görüntülerinin eşlemesi gereklidir. Dosya olmadan görüntüler bağımsız kabul edilir. Çıktı tables dizininde scores.csv, pairs.csv, sensitivity.csv ve primary.csv içerir. IoU birimi 0–1. Birincil farkı yüzde puana çevirmek için 100 ile çarp. İki tahmin de boşsa tutarlılık eksik bırakılır. Hedef boşsa yanlış alarm scores.csv içinde bulunur. Başarısız analizin tablolarını yorumlama.

## Sınırlar

GPU, pycocotools ve gerçek veri ile uçtan uca doğrulama bekliyor. Sürüm ve ağırlık dosyası doğrulaması, veri sızıntısı denetimi, iki okuyucunun kapsam kararı kullanıcıya aittir. Yeni CLI ana karşıtlıkları ve maske tutarlılığını hesaplar. Ek deney kolları ham kayıt üretir. Alt grup grafiklerinin, çoğunluk oylamasının, denetimli modellerin ve pilotun tüm ikincil istatistiklerinin ana deneye taşınması bu sürüme dahil değildir.
