# Sistem mimarisi: çok kanallı, veri odaklı video üretim sistemi

*Durum: Kanal 1 (İngilizce bilim) için çalışıyor. Diğer kanallar için yalnızca yapı hazır; ayrı üretim hattı **kurulmadı** (bilinçli karar).*

## 1. Aşamalar ve çalışan dosyalar

| # | Aşama | Dosya | Durum | Otomasyon | İnsan noktası |
|---|---|---|---|---|---|
| 1 | Pazar ve rakip araştırması | `../ai-video-arastirma/scripts/topla.py`, `insa.py`, `puanla.py` | Çalışıyor (315 kanal, 5.042 video) | Tam (herkese açık sayfa + RSS; izleme sayfası kullanılmaz) | Yorumlama |
| 2 | Trend ve boşluk tespiti | `puanla.py` (kategori puanı + ağırlık duyarlılığı), `sistem/ogrenme.py` | Çalışıyor | Tam | — |
| 3 | Konu seçimi | Fikir havuzu (araştırma raporu, 50 fikir) + öğrenme çıktısı | Yarı otomatik | Kısmi | **Onay** |
| 4 | Hesap / simülasyon | `hesap/<konu>_modeller.py` + `test_<konu>_modeller.py` | U1: 19/19 test | Tam (testler geçmezse durur) | Yeni konu için model yazımı (Claude Code) + gözden geçirme |
| 5 | Senaryo | `senaryo/<konu>.json` (her iddia → model anahtarı) | U1 pilot + tam | Claude Code ile taslak | **Senaryo onayı** |
| 6 | Seslendirme | `ses/tts.py` (Kokoro, Piper, Chatterbox, espeak) + kalite kapısı (Whisper WER, yeniden deneme) + `senaryo/telaffuz.json` | Çalışıyor | Tam | Ses beğenisi (dinleme) |
| 7 | Altyazı ve senkron | `ses/hizala.py` + `pilot_uret.py` (difflib zaman aktarımı, SRT) | Çalışıyor | Tam | — |
| 8 | Müzik ve efekt | `ses/sentez.py` (prosedürel, lisanssız), `ses/miks.py` (sidechain kısma, -14 LUFS) | Çalışıyor | Tam | Beğeni |
| 9 | Görsel ve animasyon | `src/kit/` (3D Dünya/Ay gölgelendiricileri, tutulma gölgesi, kamera yolları, HUD, altyazı, geçişler, ufuk sahnesi, d3 küre) + `src/projeler/<konu>/` | Çalışıyor | Sahne kodu Claude Code ile | Görsel inceleme |
| 10 | Montaj ve render | `uretim/pilot_uret.py` (Remotion + FFmpeg) | Çalışıyor | Tam | — |
| 11 | Denetim | `uretim/denetim.py` (bilim, WER, LUFS, altyazı, siyah/donmuş kare, lisans) | Çalışıyor | Tam | Kare paftasını gözden geçirme |
| 12 | Paket | `uretim/paket.py` (küçük resim, başlık, bölümlü açıklama, etiket, SRT, Shorts, meta) | Çalışıyor | Tam | Başlık seçimi |
| 13 | Yükleme / zamanlama | `sistem/youtube.py` (Data API v3) | Yalnızca **kuru çalışma** test edildi | Kapalı (3 katmanlı onay) | **Yayın onayı** |
| 14 | Analitik | `sistem/youtube.py analitik` (Analytics API v2) | Kuru çalışma | — | — |
| 15 | Öğrenme | `sistem/ogrenme.py` | Pazar verisiyle çalışıyor | Tam | Kural kabulü |
| 16 | Maliyet / gelir | `sistem/defter.py` (SQLite: maliyet, emek, üretim, gelir) | Çalışıyor | Tam | Gelir girişi (API sonrası otomatik) |
| — | Orkestratör | `sistem/orkestrator.py` + `sistem/kanallar/<kanal>.json` | Çalışıyor (aşama zinciri, durum kaydı) | | |

## 2. Çok kanallı tasarım

- **Kanal profili** (`sistem/kanallar/<kanal>.json`): Dil, format, görsel tema, ses motorları, müzik ayarı, politika kuralları, yayın sıklığı ve ekonomi parametreleri. Kod kanala özgü değil; tema, ses ve format profilden okunur.
- **Durum ve geçmiş:** `kayit/durum/<kanal>_<konu>.json`.
- **Defter:** Maliyet ve gelir kanal bazında tutulur.
- **Görsel kimlik:** `src/kit/stil.ts` içindeki `TEMALAR` sözlüğünde tanımlı. Her kanal ayrı bir tema kullanır; modüller aynı kalır.
- **Gelecekteki kanallar:** Kanal 2–4 (frekans/uyku sesleri, uzay ambiyansı, harita/tarih) yeni bir profil, yeni bir tema ve kanala özgü sahne kitiyle eklenir. `ses/sentez.py` uzun süreli ses üretimine, `StilizeKure` harita kanalına temel olabilir. **Şimdilik bunlar için hiçbir şey kurulmadı.**

## 3. Güvenlik ve yetkiler

- **Sırlar depoda tutulmaz.** OAuth istemci dosyası ve erişim belirteci `~/.config/ai-video/<kanal>/` altında, izin 600 ile durur. `.gitignore` dosyası `client_secret*`, `token.json` ve `defter.sqlite`'ı dışarıda bırakır.
- **Gerçek yükleme için üç koşul birlikte gerekir:** `--gercek` bayrağı, `AI_VIDEO_YUKLEME_ONAYI=<video_id>` ortam değişkeni ve etkileşimli `EVET <video_id>` onayı. Yükleme her zaman `private` olarak yapılır; yayına almak ayrı bir işlemdir.
- **İzin kapsamları en dar tutulur:** `youtube.upload` ve `yt-analytics.readonly`.
- **Ücretli hizmet kullanılmaz.** Bütün seslendirme ve görsel araçları yerel ve açık lisanslı.

## 4. Sürekli iyileştirme döngüsü (çalışan örnekler)

| Sorun | Tespit | Uygulanan çözüm (kalıcı) |
|---|---|---|
| Türkçe seslendirmede yanlış okunan kelimeler ("gergit", "yarım esafe") | Whisper WER denetimi | Bölüm bazında kalite kapısı: WER %8'i aşarsa 3 farklı tohumla yeniden üretip en iyiyi seçer. Ayrıca telaffuz sözlüğü kullanılır. |
| WER'i yapay olarak yükselten sayılar ("384,000" ile "three hundred…") | Denetim çıktısının incelenmesi | WER sayılardan bağımsız hesaplanır, sayılar ayrıca kontrol edilir. |
| Boş, karanlık gerçek ölçek ve yörünge sahneleri | Siyah kare dedektörü + kare paftası | Omuz üstü çekim, tüp yörüngeler ve yakın kamera |
| Tutulma gölgesinin Dünya'yı ıskalaması | Görsel inceleme | Geometrinin düzeltilmesi. Ayrıca render'da gölge çapı ölçüldü (1.751 / 1.749 km). |
| Dokular olmadan tek kare yakalanması | Siyah render | Dokular önceden yüklenir, 3D tuval ancak hazır olunca kurulur. |
| Render tarayıcısının yazı tiplerine ulaşamaması | Zaman aşımı | Yazı tipleri yerelden yüklenir. |
| Python 3.13'te spaCy/Kokoro kurulamaması | Kurulum hatası | uv ile Python 3.11 ortamı |
| Chatterbox filigran modülünün yüklenememesi (`pkg_resources`) | İçe aktarma hatası | `setuptools<81` (filigran devre dışı bırakılmadı) |
| Shorts payının 2027'de kaybolması | Resmî politika doğrulaması | Shorts keşif aracı olarak kullanılır, gelir uzun videodan gelir. |
| Küçük resimde ölçeğin yanlış olması (bugünkü Ay ¼ çapta çizilmişti) | Bilimsel öz-inceleme | Çap ½ yapıldı. |

## 5. Bilinen sınırlar

- **Render:** İşlemciyle (WebGL yazılım üzerinden) kare başına 0,15–0,5 sn sürüyor; 15 dakikalık video dil başına yaklaşık 1,5–2 saat. Ekran kartlı bir makinede belirgin şekilde hızlanması beklenir; ölçülmedi.
- **Türkçe seslendirme:** Ticari kullanıma açık tek nöral seçenek Chatterbox ve yavaş (RTF 5–7). Telaffuz hataları kalite kapısıyla azaltılıyor ama tamamen sıfırlanamıyor.
- **Sesin doğallığı:** Ölçülemiyor (Whisper anlaşılırlığı ölçer, doğallığı değil). İnsan dinlemesi gerekiyor.
- **Analitik ve öğrenme:** Kendi kanal verisi olmadan pazar verisiyle sınırlı. Bulgular korelasyon, nedensellik değil.
