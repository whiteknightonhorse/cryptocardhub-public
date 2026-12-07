"""No page may carry the stale forecasts removed by CCH-FORECAST-02b (fixed strings)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LITERALS = (
    "check in Q3 2026 if your region isn't supporte",
    "Q3 2026 FCA MiCA-equivalent guidance",
    "Monitor Q3 2026 for simpler alternatives that",
    "as of May 2026, ether.fi is Scroll-only",
    "(live since Dec 2023) may push compliance",
    "As of May 2026, ERC-4337 adoption is accelerating",
    "ether.fi actively pursuing licenses in some excluded states",
    "Pinnacle-tier expedited shipping launch",
    "Ethereum staking APY compression",
    "announced Q3 2026 country expansions",
    "watch for Netherlands and Finland re-entry",
    "Issuers are tightening geoblocking to avoid regulatory friction",
    "pays 3% + 15% promo cashback",
    "ether.fi expands country support quarterly",
    "Binance may restrict card access in other regions",
    "Ether.fi Cash currently offers 3% base and 15% promo",
    "may offer lower fees than mainnet competitors within 12 months",
    "watch ether.fi's help center and announcements for hardware-backed recovery",
)
MESSAGE = "Stale forecast is back in the built output. Fix the page text, do not drop the literal."


def offenders(root):
    root = Path(root)
    files = list(root.rglob("index.html")) + list(root.rglob("*.md"))
    return sorted(
        str(p) for p in files
        if any(lit in p.read_text(encoding="utf-8", errors="replace") for lit in LITERALS)
    )


def test_dist_has_no_stale_forecasts():
    assert offenders(ROOT / "dist") == [], MESSAGE


def test_controls(tmp_path):
    for i, lit in enumerate(LITERALS):
        (tmp_path / f"p{i}").mkdir()
        (tmp_path / f"p{i}" / "index.md").write_text(f"intro\n{lit}\n")
    (tmp_path / "clean").mkdir()
    (tmp_path / "clean" / "index.html").write_text("Check back for updates.")
    assert {Path(h).parent.name for h in offenders(tmp_path)} == {f"p{i}" for i in range(len(LITERALS))}
