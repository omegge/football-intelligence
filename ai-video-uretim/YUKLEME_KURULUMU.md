# YouTube yükleme: GÜNCEL DURUM (2026-12-05)

> Bu bölüm aşağıdaki eski planın (2026-12-02, `sistem/yukleme.py` + Remote Control akışı) yerini alır.
> Kanal ve Google Cloud kurulumu kullanıcı tarafından ayrı bir sohbette yapıldı.

## Kanal
- Ad: **Computed Science**, handle **@ComputedScience**, kanal ID `UCn35zbzr_Bne-UIOHeDVbeQ`.
- Sinemastika Google hesabının altında **marka kanalı**. Sinemastika ayrı bir kanaldır; ona **yükleme yapılmaz**.
- Açıklama, profil fotoğrafı (turuncu ızgaralı gezegen + veri noktalı camgöbeği halka) ve banner
  ("COMPUTED SCIENCE / We don't guess. We run the numbers.") yayında.

## Google Cloud
- Proje `computed-science-uploader`, YouTube Data API v3 etkin.
- OAuth: External, durum **Testing**, test kullanıcısı Sinemastika hesabı, Desktop istemcisi.
- Testing durumunda refresh token **7 günde bir** sona erer. "In production" için doğrulanmış alan adında ana sayfa +
  gizlilik politikası gerekir (şimdilik yok). Token haftada bir kullanıcının Mac'inde `get_token.py` ile yenilenir.

## Dosyalar (`youtube-uploader/`, depo kökünde)
- `upload_youtube.py`: yükleme betiği. Token başka bir kanala aitse yüklemeyi reddeder; **bu kontrol kaldırılmaz**.
- `get_token.py`: yalnızca kullanıcının Mac'inde çalışır, token üretir.
- `KURULUM.md`: kurulum notu.
- Durum (2026-12-05): `upload_youtube.py` ve `get_token.py` depoda. `KURULUM.md` henüz gelmedi.
- Bu oturumda sistem `python3` içinde google-api-python-client 2.202.0 ve google-auth 2.63.1 kurulu (paket yüklemeye gerek yok).
- **Dikkat:** metadata JSON'da `synthetic` gerçek JSON boolean olmalı (`true`/`false`). Betik `bool(...)` uyguladığı için
  `"no"` dizgesi `True` olur ve AI etiketini yanlışlıkla açar. Kategori anahtarı `category_id`.
- Kuru çalışma: `python3 youtube-uploader/upload_youtube.py --file <video> --meta youtube-uploader/metadata/<id>.json --dry-run`

## Kimlik bilgileri
- `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` yalnızca ortama **gizli değişken** olarak eklenir.
  Asla dosyaya, loga, commit'e ya da sohbete yazılmaz. `client_secret*.json`, `token.json`, `.env*` git dışıdır.
- Gereken ağ izinleri: `oauth2.googleapis.com`, `www.googleapis.com`, `youtube.googleapis.com`.

## Yükleme kuralları
1. Her video için metadata bir JSON dosyasına yazılır (`title`, `description`, `tags`, `synthetic`, `thumbnail`);
   önce `--dry-run` çalıştırılır ve çıktı kullanıcıya gösterilir. **Kullanıcının açık onayı olmadan gerçek yükleme yok.**
2. Gizlilik **her zaman private**. `--privacy public` kullanılmaz; yayına alma kullanıcı tarafından Studio'dan yapılır.
3. AI etiketi (`--synthetic`): fotogerçekçi 3D sahne içeren videolarda (ör. NASA dokulu Dünya'da yaşanmamış bir olay,
   halkalı Dünya) `yes`; yalnızca grafik/diyagram olanlarda `no`. Etiket para kazanmayı etkilemez.
4. Varsayılan dil `en`, kategori `28` (Bilim ve Teknoloji). Varsayılan 10 etiket betikte tanımlı; videoya özel
   etiketler JSON'da verilir.

## Bilinen sınırlar
- Doğrulanmamış API projesinden yüklenen videolar YouTube tarafından private'a kısıtlanır; `publishAt` zamanlaması da
  denetim geçilene kadar çalışmayabilir.
- Özel küçük resim için kanalın telefonla doğrulanması gerekir (youtube.com/verify); yoksa betik videoyu yükler,
  küçük resmi atlar.
- Türkçe ek ses parçası API ile eklenemez; Studio'dan elle eklenir.
- Kota: günde 100 yükleme; plan (haftada 1 uzun + 2–3 Shorts) bunun çok altında.

## Sıradaki adımlar
1. Tamam: betik eklendi, U5 pilot metadata taslağı hazır, `--dry-run` başarılı (2026-12-05).
2. Kullanıcı token'ı ekleyince tek bir private test yüklemesi yapılıp sonucu raporlanacak.

---

# YouTube yükleme sistemi ve video arşivi: kurulum

Tarih: 2026-12-02. Durum: kod hazır ve kuru çalışmada test edildi; **gerçek yükleme henüz yapılmadı** (YouTube
yetkilendirmesi yok). Gerçek API yolu kimlik bilgisi olmadan test edilemedi.

## Nasıl çalışır

```
bulut oturumu (üretim) ──paketle──► teslim paketi ──► Google Drive (gizli arşiv) ──► sizin bilgisayarınız ──► YouTube
                                    manifest+SHA-256                                  token yalnızca burada
```

1. `sistem/arsiv.py paketle <video> <sürüm>`: videoları, küçük resimleri, SRT'leri ve meta veriyi tek klasöre
   toplar; her dosyanın SHA-256'sı `manifest.json`'a yazılır. `dogrula` bozulma ya da eksik dosyayı yakalar.
2. `sistem/yukleme.py`: kuyruk (`kuyruk.json`), onay kaydı ve yükleyici.
   - Onay yoksa yükleme yok. Onay, dosyanın SHA-256'sına bağlı; dosya değişirse onay düşer.
   - Onaydaki gizlilik (private / unlisted / public) ve yayın zamanı aynen uygulanır.
   - Aynı girdi iki kez yüklenmez; geçici ağ/sunucu hatalarında yeniden dener.
   - Yükleme sonrası `dogrula`, videonun YouTube'daki gerçek durumunu okur ve onayla karşılaştırır.
3. Sırlar yalnızca sizin bilgisayarınızda `~/.config/ai-video/<kanal>/` altında (izin 600). Depoya, pakete ve bu
   bulut oturumuna girmez.

Test edilenler (kuru çalışma, paket kopyasında): onaysız yükleme reddi, notsuz onay reddi, "private + yayın
zamanı" reddi, onaydan sonra değişen dosyanın reddi, manifestin bozuk dosyayı yakalaması, yayın zamanında
gizliliğin "private + publishAt" olarak gönderilmesi.

## Neden yükleme sizin bilgisayarınızda çalışıyor

Bu bulut oturumu geçicidir; içindeki dosyalar ve sırlar oturum kapanınca silinir. YouTube yetkisi (yenileme
belirteci) burada saklanamaz ve sohbete yapıştırılmamalıdır. Bu yüzden belirteç sizin bilgisayarınızda kalır;
ben komutları Remote Control ile orada çalıştırırım.

## Sizin yapmanız gerekenler (bir kez)

1. **Google Drive bağlantısını yazma izniyle yeniden bağlayın** (claude.ai → Ayarlar → Bağlayıcılar → Google
   Drive). Şu an bağlantı dosya oluşturma iznine sahip değil; bu yüzden arşiv Drive'a henüz konamadı.
2. **YouTube kanalını açın** (kanal açmak sizin kararınız ve hesabınızla yapılır).
3. **Google Cloud projesi** (ücretsiz): console.cloud.google.com → yeni proje → "YouTube Data API v3" ve
   "YouTube Analytics API"yi etkinleştirin → OAuth izin ekranı (External, test kullanıcısı olarak kendi
   hesabınız) → Kimlik bilgileri → OAuth istemci kimliği, tür "Desktop app" → JSON'u indirin.
4. **Bilgisayarınızda Remote Control**: Claude masaüstü uygulaması → Ayarlar → Claude Code → Remote Control →
   bir çalışma klasörü ekleyin (ör. `~/ai-video`). O klasöre bu depoyu klonlayın ve
   `pip install -r ai-video-uretim/sistem/requirements-yukleme.txt` çalıştırın (ya da bunu bana yaptırın).
5. Klasör bağlanınca ben şunları çalıştırırım (tarayıcıda Google girişi sizin onayınızla açılır):
   `python3 sistem/youtube.py kur kanal1_bilim <indirdiğiniz_json>` ve `python3 sistem/youtube.py yetkilendir kanal1_bilim`.

## Her yüklemede

1. Siz sohbette hangi videonun hangi gizlilikle (ve isterseniz hangi saatte) yükleneceğini söylersiniz.
2. Ben bunu `onayla ... --onay-notu "<sizin cümleniz, tarih>"` ile kayda geçiririm, önce kuru çalışmayı gösteririm.
3. `yukle --gercek` → `dogrula` → sonucu ve YouTube bağlantısını size bildiririm.

## Bilinmesi gerekenler

- Google, 2020'den beri "doğrulanmamış API projesinden yüklenen videolar özel kalır" kuralı uyguluyordu. Arama
  sonuçlarına göre bu kural Kasım 2026'da kaldırılmış görünüyor; ancak Google'ın sayfasını bu ortamdan açıp
  doğrulayamadım. İlk yüklemeden sonra `dogrula` videonun gerçek gizlilik durumunu okuyacak; video "private"
  kilitli kalırsa çözüm ya YouTube Studio'dan elle yükleme ya da projenin Google denetimine başvurmasıdır.
- Varsayılan kota sınırlıdır (arama sonucuna göre günde ~100 yükleme çağrısı); haftada birkaç video için yeterli.
- Türkçe uzun video: API ile aynı videoya ikinci ses parçası eklenemiyor (bildiğim kadarıyla bu, Studio'dan
  yapılır). Türkçe sürüm için ayrı kanal ya da Studio'dan ses parçası kararı sizin.
- Kuyruktaki 8 girdi (EN/TR uzun video + 6 Shorts) şu an "onay_bekliyor".
