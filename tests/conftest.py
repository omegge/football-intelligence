"""Karar motoru testleri sabit örnek tarihleriyle (28.11.2026) yazıldı; 'maç başlamış' kapısı gerçek saate bağlı
olmasın diye karar motorunun varsayılan saati test başına örnek tarihe sabitlenir (yalnızca `simdi` verilmeyen çağrılar)."""
from datetime import datetime, timezone

import pytest


@pytest.fixture(autouse=True)
def _karar_saati(monkeypatch):
    try:
        from uygulama import karar as K
    except Exception:                                   # noqa: BLE001
        return
    import itertools
    from datetime import timedelta
    sayac = itertools.count()                           # her çağrıda 1 sn ilerler (aynı adlı dosya çakışmasın)
    monkeypatch.setattr(K, "_simdi", lambda: datetime(2026, 11, 28, 1, 30, tzinfo=timezone.utc) + timedelta(seconds=next(sayac)))
