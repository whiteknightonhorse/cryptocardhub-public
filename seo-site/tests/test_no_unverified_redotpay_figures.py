"""No page may carry the unverified RedotPay figures removed by CCH-REDOTPAY-11b (fixed strings, per line)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LITERALS = (
    "RedotPay charges tiered ATM fees: 1% for Core tier, 0.5% for Luxe.",
    "RedotPay dropped tier 1 from 1.2% to 0.8% in Q1 2026",
    "RedotPay offers up to 2.5% on a tiered basis",
    "RedotPay for volume, Crypto.com for features",
    "RedotPay is the on-chain Visa standard.",
    "Why RedotPay wins for USDT",
    "This favors ether.fi and RedotPay",
    "compliance tailwinds for ether.fi, RedotPay",
    "broader approval paths than ether.fi",
)
MESSAGE = "Unverified RedotPay figure is back in the built output. Fix the page text, do not drop the literal."


def offenders(root):
    hits = []
    for name in ("index.html", "index.md"):
        for p in Path(root).rglob(name):
            for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if any(lit in line for lit in LITERALS):
                    hits.append(f"{p}:{n}")
    return sorted(hits)


def test_dist_has_no_unverified_redotpay_figures():
    assert offenders(ROOT / "dist") == [], MESSAGE


def test_controls(tmp_path):
    for i, lit in enumerate(LITERALS):
        (tmp_path / f"p{i}").mkdir()
        (tmp_path / f"p{i}" / "index.md").write_text(f"intro\n{lit}\n")
    (tmp_path / "clean").mkdir()
    (tmp_path / "clean" / "index.html").write_text("RedotPay fees vary by tier.")
    got = {Path(h.rsplit(":", 1)[0]).parent.name for h in offenders(tmp_path)}
    assert got == {f"p{i}" for i in range(len(LITERALS))}
