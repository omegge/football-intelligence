"""Ağır iş kilidi: TTS ve render gibi CPU'yu dolduran adımlar aynı anda yalnızca bir kez çalışır.
Neden: 2026-12-01'de render ile Chatterbox TTS çakışınca render bir karede 33 sn zaman aşımına düştü
ve TTS cümle başına ~10 dk'ya yavaşladı. Kabuktan: flock kayit/.agir.lock <komut>
"""
import contextlib, fcntl, os, time

KILIT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kayit", ".agir.lock")


@contextlib.contextmanager
def agir(ad=""):
    os.makedirs(os.path.dirname(KILIT), exist_ok=True)
    with open(KILIT, "a+") as f:
        t0 = time.time()
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(f"   ⏳ {ad}: ağır iş kilidi bekleniyor", flush=True)
            fcntl.flock(f, fcntl.LOCK_EX)
            print(f"   ⏳ {ad}: kilit alındı ({time.time() - t0:.0f} sn beklendi)", flush=True)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)
