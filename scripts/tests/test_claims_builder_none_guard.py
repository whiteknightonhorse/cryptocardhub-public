"""CCH-CLAIMS-02c: plan_string() must never plan a removal for an element no Law unit touches."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load(card):
    p = ROOT / "taskloop/logs" / card / "scripts/build.py"
    spec = importlib.util.spec_from_file_location("b_" + card.replace("-", "_"), p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_none_verdict_element_is_never_removed():
    for card in ("CCH-CLAIMS-02", "CCH-CLAIMS-02a2"):
        b = _load(card)
        for raw in ("**Last verified:** 2026-09-14", "**Last verified**: 2026-05-18"):
            info, dels, allr = b.plan_string(raw, True)
            assert allr is False and dels == [], (card, raw)
            assert b.plan_string(raw, True, force_all=True)[2] is False, (card, raw)
