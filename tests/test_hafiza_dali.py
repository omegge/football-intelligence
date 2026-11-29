"""Hafıza dalı güvenlik kapısı (28.11 düzeltmesi): yetim dal açılmaz, uzak geçmiş korunur, silme/üzerine yazma yok."""
import subprocess
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "lib"))
sys.path.insert(0, str(KOK))

from uygulama import hafiza as H  # noqa: E402

DAL = H.HAFIZA_DALI


def g(*a, cwd):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout.strip()


@pytest.fixture
def depolar(tmp_path):
    """origin (bare) üzerinde hafıza dalı: output/tahminler/uzak.json + kayit.jsonl (1 satır); yerel klon."""
    origin = tmp_path / "origin.git"
    g("init", "-q", "--bare", str(origin), cwd=tmp_path)
    tohum = tmp_path / "tohum"
    g("init", "-q", str(tohum), cwd=tmp_path)
    g("checkout", "-q", "-b", "main", cwd=tohum)
    (tohum / "README.md").write_text("kod\n")
    g("add", "-A", cwd=tohum)
    g("commit", "-q", "-m", "kod", cwd=tohum)
    g("checkout", "-q", "--orphan", DAL, cwd=tohum)
    g("rm", "-rfq", ".", cwd=tohum)
    (tohum / "output" / "tahminler").mkdir(parents=True)
    (tohum / "output" / "tahminler" / "uzak.json").write_text('{"uzak": 1}')
    (tohum / "output" / "tahminler" / "kayit.jsonl").write_text('{"dosya": "uzak.json"}\n')
    (tohum / "output" / "tahminler" / "ortak.json").write_text('{"surum": "uzak"}')
    g("add", "-A", cwd=tohum)
    g("commit", "-q", "-m", "uzak hafıza", cwd=tohum)
    g("remote", "add", "origin", str(origin), cwd=tohum)
    g("push", "-q", "origin", "main", DAL, cwd=tohum)
    yerel = tmp_path / "yerel"
    g("clone", "-q", "-b", "main", str(origin), str(yerel), cwd=tmp_path)
    out = yerel / "output"
    (out / "tahminler").mkdir(parents=True)
    (out / "tahminler" / "yerel.json").write_text('{"yerel": 1}')
    (out / "tahminler" / "kayit.jsonl").write_text('{"dosya": "yerel.json"}\n')
    (out / "tahminler" / "ortak.json").write_text('{"surum": "yerel"}')
    return origin, yerel, out


def _dal_dosyalari(depo, ref=DAL):
    return set(g("ls-tree", "-r", "--name-only", ref, cwd=depo).splitlines())


def test_yerel_dal_yoksa_uzaktan_acilir_ve_yalnizca_ekler(depolar):
    origin, yerel, out = depolar
    r = H.dal_hazirla(out, depo=yerel)
    assert r["degisiklik"] and r["iliski"] == "yalniz_uzak"
    dosyalar = _dal_dosyalari(yerel)
    assert {"output/tahminler/uzak.json", "output/tahminler/yerel.json"} <= dosyalar     # uzak dosya silinmedi
    uzak = g("rev-parse", f"refs/remotes/origin/{DAL}", cwd=yerel)
    assert g("merge-base", "--is-ancestor", uzak, DAL, cwd=yerel) == ""                  # fast-forward mümkün
    assert g("show", f"{DAL}:output/tahminler/ortak.json", cwd=yerel) == '{"surum": "uzak"}'   # üzerine yazılmadı
    assert r["cakisma"] == ["tahminler/ortak.json"]
    kayit = g("show", f"{DAL}:output/tahminler/kayit.jsonl", cwd=yerel).splitlines()
    assert kayit == ['{"dosya": "uzak.json"}', '{"dosya": "yerel.json"}']                 # satır birleşimi
    assert g("rev-parse", f"refs/remotes/origin/{DAL}", cwd=yerel) == uzak               # uzak ref değişmedi


def test_yetim_yerel_dal_reddedilir_hicbir_sey_degismez(depolar):
    origin, yerel, out = depolar
    g("fetch", "-q", "origin", f"{DAL}:refs/remotes/origin/{DAL}", cwd=yerel)
    wt = yerel.parent / "yetim"
    g("worktree", "add", "-q", "--detach", str(wt), cwd=yerel)
    g("checkout", "-q", "--orphan", DAL, cwd=wt)
    g("rm", "-rfq", ".", cwd=wt)
    (wt / "a.txt").write_text("yetim")
    g("add", "-A", cwd=wt)
    g("commit", "-q", "-m", "yetim", cwd=wt)
    once = g("rev-parse", DAL, cwd=yerel)
    assert H.dal_durumu(yerel)["iliski"] == "ilgisiz_gecmis"
    with pytest.raises(H.HafizaDaliHatasi, match="uzak geçmişi"):
        H.dal_hazirla(out, depo=yerel)
    assert g("rev-parse", DAL, cwd=yerel) == once                                       # yerel commit korunur
    assert not (out / ".hafiza_dali").exists()


def test_ikinci_hazirla_ekleme_ve_tekrar(depolar):
    _, yerel, out = depolar
    H.dal_hazirla(out, depo=yerel)
    (out / "tahminler" / "yeni.json").write_text("{}")
    r = H.dal_hazirla(out, depo=yerel)
    assert r["eklenen"] == 1 and r["iliski"] == "yerel_ileride"
    assert H.dal_hazirla(out, depo=yerel)["degisiklik"] is False
    assert "output/tahminler/uzak.json" in _dal_dosyalari(yerel)
