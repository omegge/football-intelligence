# Teknik Üretim Yığını: Claude Code + Ücretsiz Yerel Araçlarla Programatik / YZ Destekli Yüzsüz Videolar (2026-11-29 itibarıyla)

> Etiketler: **VERIFIED** = resmi doküman/model kartı/resmi lisans metni (arama sonucu üzerinden alıntılanmış); **ESTIMATE** = üçüncü taraf kaynak ya da araştırmacı çıkarımı; **UNKNOWN** = doğrulanamadı.
> Erişim notu: Bu oturumda `www.remotion.dev`, `elevenlabs.io` ve `www.databasemart.com` doğrudan getirilemedi (DNS/ağ izni yok: "getaddrinfo ENOTFOUND"). Remotion ve ElevenLabs bilgileri bu sitelerin arama sonuçlarındaki resmi sayfa özetlerinden alındı; sayfa tam metni okunmadı. Kullanıcının donanımı incelenmedi; gereksinimler kademe olarak verildi. Ücretli hiçbir servis kullanılmadı.

## 1. Remotion: lisans, render, Lambda, altyazı, ses

### Takeaway
Remotion, toplam çalışan sayısı en fazla 3 olan kuruluşlar ve bireyler için ücretsizdir (ticari kullanım dahil); 4+ kişilik şirketler Company License almalıdır. React/Three.js tabanlı, kodla üretilen 2D/2.5D/3D-lite içerik (veri, karşılaştırma, harita, metin animasyonu, altyazı) için Claude Code ile en otomasyona uygun araçtır.

### Cited Findings
- **VERIFIED** Ücretsiz kullanım: birey, "en fazla 3 kişilik" kuruluş/ekip, kâr amacı gütmeyen kuruluşlar ve henüz ticari kullanmadan değerlendirenler — [Remotion License FAQ](https://www.remotion.dev/docs/license/faq); [Remotion LICENSE.md (GitHub)](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md)
- **VERIFIED** Uygunluk şirketin toplam çalışan sayısına göre belirlenir; 20 kişilik şirkette tek kişi kullansa bile Company License gerekir — [Remotion License FAQ](https://www.remotion.dev/docs/license/faq)
- **VERIFIED** Ücretsiz ve ücretli lisans arasında işlev farkı yok; ücretli lisans önceliklendirilmiş destek ekler — [Remotion License FAQ](https://www.remotion.dev/docs/license/faq)
- **VERIFIED (arama özeti)** Ücretli seçenekler: "Remotion for Creators" koltuk başı aylık $25 (asgari koltuk yok); "Remotion for Automators" render başı $0,01, aylık asgari $100; Enterprise aylık $500'den başlar — [Remotion Pricing](https://www.remotion.dev/docs/license/pricing); [Remotion Terms](https://www.remotion.dev/terms)
- **VERIFIED** LICENSE dosyası "Remotion 5.0'da lisans biraz değişecek" diyor; değişikliğin ayrıntısı bulunamadı — [Remotion LICENSE.md](https://raw.githubusercontent.com/remotion-dev/remotion/HEAD/LICENSE.md)
- **ESTIMATE** Üçüncü taraf rehberler aynı kademeleri tekrar ediyor — [Wireflow](https://www.wireflow.ai/blog/remotion-pricing); [autoae.online](https://autoae.online/blog/is-remotion-free)

### Inferences
- Tek kişilik kanal (kullanıcı) için Remotion **ücretsiz**; bir şirket kurup 4+ kişiye çıkılırsa ~$25/koltuk/ay (Creators) ya da otomasyon için $0,01/render (asgari $100/ay) bütçelenmeli.
- **ESTIMATE** (doğrulanmadı, resmi sayfa açılamadı): `@remotion/three` paketi React Three Fiber sahnelerini Remotion kompozisyonunda kare-senkronlu render eder; `@remotion/captions` Whisper çıktısını (`@remotion/install-whisper-cpp` ile whisper.cpp) TikTok tarzı kelime-kelime altyazıya dönüştürür; `<Audio>`/`<Html5Audio>` ile ses katmanı eklenir. Bu oturumda `remotion:remotion-captions`, `remotion:remotion-render`, `remotion:remotion-maps` becerileri mevcut — bu da bu akışların resmi olarak desteklendiğine işaret ediyor.
- **ESTIMATE** CPU render hızı: Remotion headless Chromium ile her kareyi ekran görüntüsü olarak alır; basit 2D sahnelerde modern 8 çekirdekli CPU'da yaklaşık gerçek zamanın 1–5 katı süre (60 sn Short ≈ 1–5 dk), WebGL/Three.js ağırlıklı sahnelerde GPU'suz ortamda (SwiftShader yazılım render) belirgin şekilde daha yavaş (10x+). Kaynakla doğrulanmadı.
- **ESTIMATE** Lambda: resmi "cost example" sayfası getirilemedi; bilinen yaklaşık değer kısa videolar için render başı birkaç sent mertebesidir — opsiyonel ve kullanıcı kısıtı (ücretli servis yok) nedeniyle önerilmez.

### Gaps
- Remotion resmi docs (license, lambda/cost-example, @remotion/three, captions) tam metni okunamadı: `www.remotion.dev` bu oturumun ağ izinlerinde değil. Lambda maliyet rakamları ve CPU render benchmarkları **UNKNOWN**.
- Remotion 5.0 lisans değişikliğinin içeriği **UNKNOWN**.

## 2. Blender headless (bpy): simülasyon ve render süreleri

### Takeaway
Blender (GPL, ücretsiz) `blender -b -P script.py` ile tamamen kodla sahne kurup rigid-body/fluid/cloth simüle edip render edebilir; ancak Cycles render'ı GPU'suz makinede uzun videolar için pratik değildir. CPU-only için EEVEE (düşük örnek), Workbench ya da düşük çözünürlük/örnek sayısı gerekir; güncel, temiz kare-başı süre tabloları bulunamadı.

### Cited Findings
- **ESTIMATE** RTX 3060 Blender benchmark skoru 2246,81 (Blender 4.0.0), 2531,17 (3.6.0); RTX 4070 Ti 6514,48; Laptop RTX 4070 3674,3 (Open Data kaynaklı tablo, medyan olarak etiketlenmemiş) — [sbc-bench write-up (GitHub)](https://github.com/ThomasKaiser/sbc-bench/blob/master/Benchmarking_some_benchmarks.md)
- **ESTIMATE** RenderJuice (Open Data medyanlarından türetilmiş): RTX 3070 3.378,34; RTX 4060 3.132,59 — [RenderJuice](https://www.renderjuice.com/gpus/compare/rtx-3070-vs-rtx-4060)
- **VERIFIED** Blender Open Data, resmi benchmark sahnelerini otomatik render edip süreleri gösterir; karşılaştırma için en uygun kaynak — [Blender Open Data](https://opendata.blender.org/benchmarks/afb40541-0dd1-4444-8ea8-75d8543734bd)
- **ESTIMATE** Eski (2.8 dönemi) laptop testi: Cycles CPU 1 dk 07 sn vs Cycles GPU 1 dk 06 sn, EEVEE <1 sn (tek test, eski donanım, yalnızca örnek) — [Blender developer T61320](https://developer.blender.org/T61320)
- **ESTIMATE** Sunucu testinde EEVEE sahneleri CPU-only kurulumda 3–4× daha uzun sürdü — [Databasemart RTX4060 vs E5-2667v3](https://www.databasemart.com/blog/blender-gpu-cpu-benchmark-rtx4060-e5-2667v3) (sayfa getirilemedi; arama özeti)
- **ESTIMATE** Blender Cycles'ta GPU-ağırlıklı, EEVEE'de çok daha az talepkâr — [ofzenandcomputing (2026)](https://www.ofzenandcomputing.com/best-laptops-for-blender-rendering/)
- **VERIFIED (metodoloji)** RTINGS laptop testinde CPU ve GPU BMW sahnesini ayrı ayrı render eder — [RTINGS](https://www.rtings.com/laptop/tests/performance/blender)

### Inferences (hepsi ESTIMATE)
- Kare sayısı: 60 sn × 30 fps = 1.800 kare; 10 dk × 30 fps = 18.000 kare. Kare başına 10 sn bile 60 sn'lik Short için 5 saat, 10 dk için 50 saat demektir.
- Kademeler (1080p, basit-orta sahne, sim önbelleği hariç):
  - **CPU-only laptop**: Cycles 30 sn–3+ dk/kare → yalnızca kısa klipler. EEVEE (CPU'da GPU emülasyonu yok; EEVEE OpenGL/Vulkan ister, entegre GPU ile 1–10 sn/kare). Workbench/basit EEVEE ile Short mümkün (birkaç saat), uzun video için pratik değil.
  - **Orta GPU (RTX 3060 12 GB / 4070 12 GB)**: EEVEE ~0,2–2 sn/kare; Cycles (OptiX + denoiser, 32–128 örnek) ~2–20 sn/kare. Short: dakikalar–1-2 saat; 10 dk: EEVEE 1–6 saat, Cycles gece boyu/günler.
  - **Üst segment (RTX 4090/5090 24–32 GB)**: Cycles 4070'in ~2–3 katı hız; uzun-form Cycles birkaç saate iner.
- Simülasyon (rigid body hızlı; Mantaflow sıvı ve cloth çözünürlüğe göre dakikalar–saatler bake süresi; sıvı yüksek çözünürlükte GB'larca önbellek). CPU tek başına bake yapabilir — render darboğazdır.
- Claude Code bpy betiği yazabilir; ancak estetik (ışık, malzeme, kamera) için insan gözüyle önizleme döngüsü gerekir.

### Gaps
- RTX 3060/4070 masaüstü ve tipik CPU'lar için güncel Open Data **medyan** skorları ve bunların sn/kare karşılığı bulunamadı (opendata.blender.org filtrelenmeli). Blender 5.x sürümüne ait veriler **UNKNOWN**.

## 3. Manim, Motion Canvas, p5.js, matplotlib/plotly, D3

### Takeaway
Matematik görselleştirmesi için Manim (MIT) sektör standardıdır; veri/karşılaştırma videolarında Remotion + D3 ya da matplotlib/plotly kareleri + ffmpeg en kolay otomatize edilen yoldur. Hepsi CPU'da çalışır.

### Cited Findings
- **VERIFIED** Manim Community v0.22.1 MIT lisanslı açık kaynak; 3b1b/manim de MIT — [Manim Community docs](https://docs.manim.community/en/stable/); [LICENSE.community](https://github.com/ManimCommunity/manim/blob/main/LICENSE.community); [3b1b/manim](https://github.com/3b1b/manim)
- **ESTIMATE** Projenin büyük bir refaktör sürecinde olduğu (üçüncü taraf inceleme) — [hysenlabs](https://hysenlabs.com/projects/manimcommunity-manim)

### Inferences (ESTIMATE)
- **Manim**: LaTeX denklemleri, geometri, grafikler, dönüşümler; CPU'da Cairo render, 1080p60 basit sahne birkaç dakika. Zayıf yönü: fotogerçekçi 3D yok.
- **Motion Canvas** (MIT, TypeScript, jeneratör tabanlı zamanlama; seslendirmeye senkron için iyi): diyagram/kod/teknoloji açıklayıcıları. Lisans bu oturumda doğrulanmadı.
- **p5.js** (LGPL): "satisfying" üretken animasyonlar, parçacık sistemleri; kare yakalamayla video.
- **matplotlib `FuncAnimation` / plotly**: bar-chart race, zaman serisi, ekonomik veriler; tamamen deterministik, Claude Code tarafından kolay yazılır, CPU yeterli.
- **D3** (ISC): Remotion içinde ölçek/projeksiyon/harita (d3-geo + Natural Earth) için.

### Gaps
- Motion Canvas, p5.js, D3 lisansları ve render hızları bu oturumda kaynakla doğrulanmadı.

## 4. Ücretsiz/yerel TTS vs ücretli; Türkçe; ticari lisans

### Takeaway
Ticari kullanıma uygun ve Türkçe destekleyen en güçlü ücretsiz yerel seçenek **Chatterbox Multilingual (MIT, 23 dil, Türkçe dahil; çıktıda Perth filigranı var)**. Kokoro-82M (Apache-2.0) İngilizcede çok kaliteli ve CPU'da hızlı ama resmi Türkçe yok. XTTS-v2 ve F5-TTS resmi ağırlıkları **ticari kullanıma kapalı**. ElevenLabs aylık $6–$990.

### Cited Findings
- **VERIFIED** Kokoro-82M ağırlıkları Apache-2.0; resmi kartta Türkçe yok — [hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M)
- **ESTIMATE** Topluluk Türkçe ince ayarı `duxx/kikiri-turkish-base` (Kokoro tabanlı, Apache-2.0), eğitim verisi CC BY-SA 3.0 — ticari kullanımda dikkat — [kikiri-turkish-base](https://huggingface.co/duxx/kikiri-turkish-base)
- **VERIFIED** Kokoro StyleTTS2 mimarisinde; yeni dil için en büyük engel g2p ve veri — [Kokoro tartışma #10](https://huggingface.co/hexgrad/Kokoro-82M/discussions/10)
- **VERIFIED** Chatterbox Multilingual: 0,5B, 23 dil, Türkçe (tr) dahil, MIT — [ResembleAI/chatterbox](https://huggingface.co/ResembleAI/chatterbox)
- **VERIFIED** Chatterbox çıktısına Resemble AI Perth filigranı gömülür — [Chatterbox README](https://huggingface.co/ResembleAI/chatterbox/blob/main/README.md)
- **VERIFIED** NVIDIA NIM paketi NVIDIA Open Model Agreement'a tabi; temel model MIT — [NVIDIA model kartı](https://build.nvidia.com/resembleai/chatterbox-multilingual-tts/modelcard)
- **VERIFIED** XTTS-v2: Coqui Public Model License 1.0.0 — yalnızca ticari olmayan kullanım (model ve çıktıları); Coqui kapandı, ticari lisans alınamıyor durumu belirsiz — [XTTS-v2 LICENSE](https://huggingface.co/coqui/XTTS-v2/commits/v2.0.3/LICENSE.txt); [Discussion #65](https://huggingface.co/coqui/XTTS-v2/discussions/65); [coqui-ai/TTS #4145](https://github.com/coqui-ai/TTS/discussions/4145)
- **ESTIMATE** F5-TTS: kod MIT, ağırlıklar CC-BY-NC-4.0 (Emilia verisi) → ticari değil; Apache-2.0 topluluk yeniden eğitimi OpenF5-TTS-Base (alfa) — [ghtrends SWivid/F5-TTS](https://ghtrends.dev/SWivid/F5-TTS/); [OpenF5-TTS-Base](https://huggingface.co/mrfakename/OpenF5-TTS-Base)
- **VERIFIED (resmi sayfa, arama özeti)** ElevenLabs: Starter $6, Creator $22, Pro $99, Scale $299, Business $990 /ay — [ElevenLabs API pricing](https://elevenlabs.io/pricing/api)
- **ESTIMATE** Kredi: Creator 121.000 kredi ($11 ilk ay), Pro 600.000 kredi (Almanca resmi sayfa); eski kaynaklar 100k/500k karakter diyor — çelişki — [ElevenLabs DE](https://elevenlabs.io/de/pricing); [dev.to 2026](https://dev.to/techsifted/elevenlabs-pricing-2026-plans-credits-and-api-costs-explained-1549)
- **ESTIMATE** Kullanılmayan krediler en fazla iki aylık devredilebilir — [bigvu](https://bigvu.tv/blog/elevenlabs-pricing-2026-plans-credits-commercial-rights-api-costs/)

### Inferences (ESTIMATE)
- 10 dk anlatım ≈ 1.300–1.500 kelime ≈ 8.000–10.000 karakter. ElevenLabs Creator (~121k kredi, standart modelde ~1 kredi/karakter varsayımıyla) ayda ~12–15 uzun video ya da ~100 Short. **(Kredi/karakter oranı doğrulanmadı.)**
- Donanım: Kokoro CPU'da gerçek zamandan hızlı; Piper (ONNX) Raspberry Pi'de bile çalışır; Chatterbox 0,5B CPU'da yavaş (dakikalık ses için dakikalar), 6–8 GB VRAM GPU'da rahat.
- Türkçe öneri sırası: Chatterbox Multilingual (MIT) > Piper Türkçe sesi (varlığı ve lisansı doğrulanmadı) > topluluk Kokoro-TR (veri lisansı CC BY-SA kontrol edilmeli) > ElevenLabs (ücretli, en yüksek kalite).

### Gaps
- Piper `tr_TR` sesi (ör. "dfki") varlığı/lisansı, Kokoro'nun güncel resmi dil listesi, ElevenLabs model başına kredi tüketimi **UNKNOWN**. Bağımsız MOS/kalite karşılaştırması bulunamadı.

## 5. Altyazı (STT), müzik, SFX ve lisansları

### Takeaway
Altyazı için whisper.cpp / faster-whisper (yerel, ücretsiz) standart; Remotion'un caption paketi whisper.cpp ile entegre (ESTIMATE). Müzik/SFX'te lisans tek tek kontrol edilmeli: Freesound ses başına lisans (CC0 / CC BY / CC BY-NC), Pixabay 2019 sonrası kendi lisansı.

### Cited Findings
- **VERIFIED** Freesound: her sesin kendi lisansı var (CC0, CC BY = atıf, CC BY-NC = ticari yasak); lisansa göre filtrelenmeli — [Freesound FAQ](https://freesound.org/help/faq/)
- **ESTIMATE** Pixabay: 9 Ocak 2019 öncesi yüklemeler CC0, sonrası "Pixabay Content License" (ücretsiz, değiştirilebilir, atıf gerekmez) — [Wikipedia: Pixabay](https://en.wikipedia.org/wiki/Pixabay); [sonilo karşılaştırma](https://sonilo.com/blog/comparisons/pixabay-music-sound-effects-alternatives-2026)
- **ESTIMATE** Freesound + YouTube monetizasyonu forum tartışması — [Freesound forum](https://freesound.org/forum/legal-help-and-attribution-questions/39864/)

### Inferences (ESTIMATE)
- faster-whisper (MIT, CTranslate2) CPU'da int8 ile "small/medium" modellerle 10 dk sesi birkaç dakikada; GPU'da saniyeler-dakika. whisper.cpp (MIT) CPU'ya optimize. Türkçe dahil çok dilli; senaryo metni zaten elde olduğundan **zorunlu hizalama** (forced alignment) kelime zamanlaması için daha doğru olabilir. Lisanslar ve hız bu oturumda doğrulanmadı.
- YouTube Audio Library: YouTube'a yüklenen videolarda kullanılabilir; bazı parçalar atıf ister (www.youtube.com getirilmesi yasak olduğu için doğrulanmadı).

### Gaps
- faster-whisper / whisper.cpp lisans ve hız rakamları, YouTube Audio Library şartları **UNKNOWN** (bu oturumda doğrulanmadı).

## 6. YZ görsel/video üretimi: yerel vs ücretli

### Takeaway
Yerel görsel üretimi en az 12 GB VRAM'li bir NVIDIA GPU ister (Flux); ticari kullanım için FLUX.1 [schnell] Apache-2.0, FLUX.1 [dev] ise ticari olmayan lisanslı. Ücretli video API'leri saniye başı ~$0,05–$0,60; 10 dk tamamen YZ videosu yüzlerce dolar tutar — bu yüzden YZ video yalnızca B-roll/kanca sahneleri için mantıklı.

### Cited Findings
- **VERIFIED** FLUX.1 [dev] ağırlıkları ticari olmayan ve üretim dışı kullanım içindir — [FLUX.1 [dev] Non-Commercial License](https://open.windriver.com/info/uni-license-list/licenses/flux-1-nc.html)
- **VERIFIED** FLUX.1 [schnell] Apache 2.0; 1–4 adımda üretim — [NVIDIA blog](https://blogs.nvidia.com/blog/ai-decoded-flux-one)
- **VERIFIED** NVIDIA NIM: FLUX.1-dev için asgari 16 GB, önerilen 32 GB GPU belleği, 40 GB sistem RAM (sunucu yapılandırması) — [NVIDIA NIM Support Matrix](https://docs.nvidia.com/nim/visual-genai/1.1.1/support-matrix.html)
- **ESTIMATE** FP8 FLUX.1 dev ~12–14 GB VRAM; 24 GB+ ideal — [jarvislabs](https://jarvislabs.ai/ai-faqs/best-gpu-for-flux); [insiderllm](https://insiderllm.com/guides/flux-locally-complete-guide/)
- **ESTIMATE** Veo 3.x API: Lite ~$0,03–0,05/sn, Fast $0,10 (720p)/$0,12 (1080p), Standard $0,40/sn, 4K $0,60/sn — [apiframe](https://apiframe.ai/blog/ai-video-api-pricing-2026); [CometAPI](https://www.cometapi.com/ai-video-api-pricing/)
- **ESTIMATE** Kling: önceden ödemeli paketler ($9,80 deneme), ~$0,084/sn (3.0, 720p, ses kapalı) ile ~$0,10–0,48/sn arası — [Crazyrouter](https://crazyrouter.com/en/blog/ai-video-generation-api-pricing-may-2026-comparison)
- **ESTIMATE** Runway API: kredi $0,01; Gen-4 Turbo 5 kredi/sn ($0,05/sn), Gen-4.5 12 kredi/sn ($0,12/sn), Veo 3.1 ses dahil 40 kredi/sn — [hypeart](https://hypeart.ai/api-guides/ai-video-api-pricing-guide/); eski kaynaklar $0,50/sn diyor (güncel değil)

### Inferences (ESTIMATE)
- Tümüyle YZ videolu 60 sn Short: Veo Fast ~$6–7, Standard ~$24; 10 dk: $60–$360 (yeniden üretim/elemeler ×2–3 eklenmeli).
- YZ görsel/video **gerektiği yerler**: hayvanlar, korku/gizem atmosferi, tarih sahneleri (insan figürü), arabalar (fotogerçekçi). **Gerekmediği yerler**: matematik, ekonomi, karşılaştırma, harita, uzay (NASA görselleri), fizik simülasyonu (Blender), satisfying.
- Yerel SDXL ~8 GB VRAM'de çalışır (lisans: CreativeML OpenRAIL++-M — doğrulanmadı); CPU'da görsel başına dakikalar.

### Gaps
- Resmi Veo/Kling/Runway fiyat sayfaları doğrudan okunmadı; yerel açık video modelleri (Wan, LTX-Video, HunyuanVideo) VRAM/lisans durumu bu oturumda araştırılamadı.

## 7. Doğruluk için ücretsiz kamu verisi ve lisanslar

### Takeaway
Natural Earth tamamen kamu malı (atıf gerekmez); OSM ODbL atıf ister (videoda harita köşesi + kapanış jeneriği); NASA içeriği çoğunlukla telifsiz ama logo/insignia yasak ve onay ima edilemez.

### Cited Findings
- **VERIFIED** Natural Earth raster/vektör verileri kamu malı; izin gerekmez, atıf gerekmez ("Made with Natural Earth" önerilir) — [Natural Earth Terms](https://www.naturalearthdata.com/about/terms-of-use/); [GitHub LICENSE](https://github.com/nvkelso/natural-earth-vector/blob/master/LICENSE.md)
- **VERIFIED** OSM: "© OpenStreetMap" / "Map data from OpenStreetMap" atfı ürün yakınında; OSM ana bileşense videoda harita köşesinde ve kapanış jeneriğinde — [OSMF Attribution Guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)
- **VERIFIED** Video "produced work" sayılır; diğer içeriği paylaşmak gerekmez, türetilmiş veritabanı paylaşım şartı ayrı — [OSMF Legal FAQ](https://osmfoundation.org/wiki/Licence/Licence_and_Legal_FAQ)
- **VERIFIED** NASA içeriği genellikle telif kapsamında değil, eğitim/bilgilendirme amacıyla izinsiz kullanılabilir, NASA kaynak gösterilmeli — [NASA GPM image policy](https://gpm.nasa.gov/image-use-policy)
- **VERIFIED** NASA insignia, logotype ve mühür izinsiz kullanılamaz; ticari kullanımda NASA onayı ima edilemez; üçüncü taraf telifli materyal olabilir — [NASA Brand Guidelines](https://www.nasa.gov/nasa-brand-center/brand-guidelines/); [NASA Film & Documentary Guidelines](https://www.nasa.gov/collaborating-with-nasa/film-and-documentary-guidelines/)
- **Çelişki**: bir aggregator "tüm NASA medyası CC0" diyor; NASA'nın kendi sayfası imagery'nin kamu malı olmadığını, Media Usage Guidelines'a tabi olduğunu söylüyor — NASA'nın sayfasına güvenilmeli.

### Inferences (ESTIMATE)
- Wikimedia Commons: dosya başına lisans (PD, CC0, CC BY, CC BY-SA); CC BY-SA görsel videoda kullanılınca atıf + lisans bildirimi gerekir. World Bank Open Data CC BY 4.0 (atıf). Bu oturumda doğrulanmadı.

### Gaps
- Wikimedia Commons ve World Bank lisansları bu oturumda kaynakla doğrulanmadı.

## 8. Kategori bazında matris: araç, kalite, otomasyon, süre, maliyet, donanım, insan müdahalesi

### Takeaway
Programatik (kodla) üretim; matematik, ekonomi, karşılaştırma, harita, teknoloji ve uzay kategorilerinde Claude Code ile yüksek otomasyon ve ~$0 maliyet sağlar. Hayvanlar, korku, komedi, arabalar gibi fotogerçekçilik ya da karakter isteyen kategorilerde ya ücretli YZ video ya da güçlü GPU + çok insan emeği gerekir.

### Cited Findings
- Araç lisans/donanım dayanakları yukarıdaki bölümlerde kaynaklandı (Remotion, Manim, Blender benchmarkları, TTS lisansları, Flux VRAM, video API fiyatları, harita/NASA lisansları).
- Bu oturumda programatik pipeline anlatan içerik üreticisi örneklerine (blog/röportaj) dair güvenilir kaynak bulunamadı.

### Inferences (tümü ESTIMATE — araştırmacı çıkarımı; "Süre" = kurulumdan sonra video başına, şablon hazır varsayımıyla; maliyet yerel araçlar + ücretsiz TTS ile elektrik hariç $0)

| Kategori | Ana araçlar | Ulaşılabilir kalite | Otomasyon | Short (~60 sn) | Uzun (8–12 dk) | Ücretli API ihtiyacı | Donanım kademesi | İnsan müdahalesi |
|---|---|---|---|---|---|---|---|---|
| What-if bilim | Remotion + Three.js, Blender EEVEE, NASA/Wikimedia görselleri, ops. Flux | Orta-iyi (stilize) | Yüksek | 1–2 sa | 6–12 sa | Ops. (YZ B-roll) | Orta GPU önerilir | Bilimsel doğrulama, senaryo onayı |
| 3D fizik simülasyonu | Blender bpy (rigid/fluid/cloth) | Yüksek (GPU ile) | Orta-yüksek | 2–8 sa (render) | 1–3 gün (render) | Yok | Orta GPU şart; CPU'da yalnızca Short | Kamera/ışık estetiği, sim parametre ayarı |
| Mühendislik/makineler | Blender (mekanik rig), Remotion diyagram, Motion Canvas | Orta-iyi | Orta | 2–4 sa | 1–2 gün | Ops. | Orta GPU | Teknik doğruluk, model oluşturma emeği yüksek |
| Anatomi | Blender + CC0/CC BY 3D modeller, Remotion etiketleme | Orta (model bulunabilirliğine bağlı) | Orta-düşük | 2–4 sa | 1–2 gün | Ops. (YZ görsel) | Orta GPU | Tıbbi doğruluk incelemesi zorunlu |
| Uzay | Remotion/Three.js, Blender, NASA görselleri | Yüksek | Yüksek | 1–2 sa | 4–10 sa | Yok | CPU yeterli (2D/NASA), GPU (3D) | NASA atıf/logo kontrolü, ölçek doğruluğu |
| Psikoloji | Remotion (kinetik tipografi, ikon), stilize illüstrasyon | Orta | Yüksek | 0,5–1 sa | 3–6 sa | Ops. (YZ illüstrasyon) | CPU | Kaynak (çalışma) doğrulama |
| Tarih/haritalar | Remotion + D3-geo, Natural Earth, OSM, Wikimedia | Yüksek (harita animasyonu) | Yüksek | 1–2 sa | 6–10 sa | Ops. (dönem sahneleri için YZ) | CPU | Sınır/tarih doğrulama, OSM atfı |
| Ekonomi | matplotlib/plotly/D3/Remotion, World Bank verisi | Yüksek | Çok yüksek | 0,5–1 sa | 3–6 sa | Yok | CPU | Veri tarihi/kaynak kontrolü |
| Görsel karşılaştırma | Remotion/Three.js (ölçek), Blender | Yüksek | Çok yüksek | 0,5–1 sa | 3–5 sa | Yok | CPU (2D), orta GPU (3D) | Veri doğrulama |
| Gizem/korku | YZ görsel/video (Flux/Veo/Kling), SFX, ambient müzik | Orta-yüksek (ücretli YZ ile) | Orta | 2–4 sa | 1–2 gün | **Büyük ölçüde gerekli** | Orta-üst GPU (yerel) | Atmosfer, YZ çıktı eleme, telif/hassasiyet |
| Hayvanlar | YZ video ya da lisanslı stok (Pexels/Pixabay/Wikimedia) | Değişken | Düşük-orta | 2–4 sa | 1–2 gün | Genellikle gerekli | Üst GPU (yerel) | Gerçeklik/tür doğruluğu, YZ hataları |
| Animasyonlu komedi | Karakter rig (Blender/2D), YZ, ses tasarımı | Düşük-orta (otomatik) | Düşük | 4–8 sa | 2–5 gün | Muhtemel | Orta GPU | **Yüksek**: mizah zamanlaması, yazım |
| Satisfying simülasyon | Blender sim, p5.js, Three.js, taichi/numpy | Yüksek | Çok yüksek (prosedürel) | 1–6 sa (render) | Nadir format | Yok | Orta GPU (Blender), CPU (p5/2D) | Az; seçim/kürasyon |
| Teknoloji | Remotion, Motion Canvas (kod/diyagram) | Yüksek | Yüksek | 1 sa | 4–8 sa | Ops. | CPU | Teknik doğruluk |
| Arabalar | Blender (araç modeli lisansı?), stok, YZ video | Orta (yerel), yüksek (ücretli YZ) | Düşük-orta | 2–4 sa | 1–2 gün | Genellikle gerekli | Üst GPU | Marka/logo/telif riski, doğruluk |
| Matematik görselleştirme | Manim, Motion Canvas | Çok yüksek (3B1B tarzı) | Yüksek | 1–2 sa | 6–12 sa | Yok | CPU | Matematiksel doğruluk, pedagojik akış |

- Maliyet aralıkları (video başına, ESTIMATE): tamamen yerel/ücretsiz = $0 (+elektrik); ElevenLabs Creator ile ses ≈ $1–2/uzun video ($22/ay bölü ~12–15 video); YZ video B-roll ağırlıklı Short ≈ $2–25, uzun ≈ $50–400.
- Her format için ortak insan kontrol noktaları: (1) senaryo ve kaynak doğrulama, (2) TTS telaffuz (özellikle Türkçe özel isimler), (3) son izleme/QA, (4) lisans/atıf listesi, (5) YouTube "değiştirilmiş/sentetik içerik" beyanı gerekiyorsa işaretleme (doğrulanmadı).
- Claude Code rolü: senaryo taslağı, Remotion/Manim/bpy kodu, veri çekme-temizleme, altyazı JSON'u, ffmpeg birleştirme betikleri, lisans/atıf tablosu üretme. Görsel estetik kararları ve olgusal doğrulama insanda kalmalı.

### Gaps
- Kategori bazlı süre ve maliyet rakamları **ölçülmemiş tahminlerdir**; gerçek benchmark (aynı şablonla N video) yapılmadı.
- Programatik pipeline kullanan içerik üreticilerinin kendi anlatımları (blog/podcast) bu oturumda bulunamadı/kaynaklanamadı.
- Kullanıcının donanımı **UNKNOWN**; Blender ve yerel YZ satırları donanıma göre büyük ölçüde değişir.
