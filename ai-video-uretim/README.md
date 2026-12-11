# Computed Science: video üretim hattı

- Kanal: **Computed Science** (@ComputedScience, `UCn35zbzr_Bne-UIOHeDVbeQ`), Sinemastika hesabı altında marka kanalı.
  Sinemastika kanalına yükleme yapılmaz.
- Yükleme: `../youtube-uploader/upload_youtube.py`. Kurulum, kurallar ve sınırlar: [YUKLEME_KURULUMU.md](YUKLEME_KURULUMU.md).
- Özet kurallar: her video için metadata JSON + önce `--dry-run`; açık onay olmadan gerçek yükleme yok; gizlilik her zaman
  `private`; fotogerçekçi 3D sahne varsa `synthetic: yes`, yalnızca grafik/diyagramsa `no`; kanal kimliği kontrolü kaldırılmaz;
  `YT_*` sırları yalnızca ortamda, asla dosyada/logda/commit'te.

---

# Remotion video

<p align="center">
  <a href="https://github.com/remotion-dev/logo">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://github.com/remotion-dev/logo/raw/main/animated-logo-banner-dark.apng">
      <img alt="Animated Remotion Logo" src="https://github.com/remotion-dev/logo/raw/main/animated-logo-banner-light.gif">
    </picture>
  </a>
</p>

Welcome to your Remotion project!

## Commands

**Install Dependencies**

```console
npm i --loglevel=error
```

**Start Preview**

```console
npm run dev
```

**Render video**

```console
npx remotion render
```

**Upgrade Remotion**

```console
npx remotion upgrade
```

## Docs

Get started with Remotion by reading the [fundamentals page](https://www.remotion.dev/docs/the-fundamentals).

## Help

We provide help on our [Discord server](https://discord.gg/6VzzNDwUwV).

## Issues

Found an issue with Remotion? [File an issue here](https://github.com/remotion-dev/remotion/issues/new).

## License

Note that for some entities a company license is needed. [Read the terms here](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md).
