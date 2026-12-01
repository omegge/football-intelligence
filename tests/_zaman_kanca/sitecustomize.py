"""Yalnızca testlerde: FI_TEST_SIMDI ayarlıysa alt süreçteki datetime.now'ı sabitler (örnek veri tarihe bağlı)."""
import datetime as _d
import os

_s = os.environ.get("FI_TEST_SIMDI")
if _s:
    _SABIT = _d.datetime.fromisoformat(_s)

    class _SabitDatetime(_d.datetime):
        @classmethod
        def now(cls, tz=None):
            v = _SABIT.astimezone(tz) if tz else _SABIT.replace(tzinfo=None)
            return cls(v.year, v.month, v.day, v.hour, v.minute, v.second, v.microsecond, v.tzinfo)

    _d.datetime = _SabitDatetime
