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
