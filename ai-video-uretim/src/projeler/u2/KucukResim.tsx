import { AbsoluteFill } from "remotion";
import { HalkaGokyuzu } from "../../kit/gokyuzu/HalkaGokyuzu";
import { UfukSahnesi } from "../../kit/gokyuzu/UfukSahnesi";
import { BASLIK, MONO } from "../../kit/stil";
import { BANTLAR, EGIM, sehir } from "./ortak";

/** U2 küçük resim: İstanbul'dan hesaplanan halka kemeri (gerçek geometri), ≤5 büyük kelime. */
export const U2KucukResim: React.FC<{ dil: "en" | "tr" }> = ({ dil }) => (
  <AbsoluteFill>
    <UfukSahnesi ayX={0} ayY={0} ayCap={0} alacakaranlik={0.35} ayYok tohum={8}
      gokKatmani={<HalkaGokyuzu enlem={sehir("Istanbul").enlem} dek={EGIM} saat={21.2} bantlar={BANTLAR} azMerkez={180} k={21} ornek={300} kalinlik={4} />} />
    <div style={{ position: "absolute", left: 84, top: 80, fontFamily: BASLIK, fontWeight: 700, lineHeight: 0.95, color: "#fff", textShadow: "0 8px 30px rgba(0,0,0,0.85)" }}>
      <div style={{ fontSize: dil === "tr" ? 150 : 170 }}>{dil === "tr" ? "DÜNYA'NIN" : "EARTH WITH"}</div>
      <div style={{ fontSize: dil === "tr" ? 150 : 170, color: "#ffd38a" }}>{dil === "tr" ? "HALKALARI?" : "RINGS?"}</div>
    </div>
    <div style={{ position: "absolute", right: 90, top: 96, fontFamily: MONO, fontSize: 48, fontWeight: 600, color: "#fff", textAlign: "right", textShadow: "0 2px 12px #000" }}>
      {dil === "tr" ? "İstanbul'dan" : "from Istanbul"}<br />{dil === "tr" ? "25,6°" : "25.6°"}
    </div>
    <div style={{ position: "absolute", left: 90, bottom: 70, fontFamily: MONO, fontSize: 44, fontWeight: 600, color: "#eef3fa", letterSpacing: 3, textShadow: "0 2px 10px #000" }}>
      {dil === "tr" ? "HESAPLANDI · 12 ŞEHİR" : "CALCULATED · 12 CITIES"}
    </div>
  </AbsoluteFill>
);
