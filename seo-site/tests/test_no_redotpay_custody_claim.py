"""No page may call RedotPay non-custodial / self-custodial (it holds the funds)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERN = re.compile(
    r"(?i)redotpay(\*\*)?('s| is| are|:\*\*|:)? \(?(a |the |fully )?(non-?custod|self-?custod)"
    r"|(non-?custod\w*|self-?custod\w*)( \w+)? \([^)]{0,60}redotpay"
)
MESSAGE = (
    "RedotPay is custodial; no page may describe it as non-custodial or self-custodial. "
    "Fix the page text, do not loosen the regex."
)


def offenders(root):
    root = Path(root)
    hits = []
    for name in ("index.html", "index.md"):
        for p in root.rglob(name):
            for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if PATTERN.search(line):
                    hits.append(f"{p}:{n}")
    return sorted(hits)


def test_dist_has_no_redotpay_custody_claim():
    assert offenders(ROOT / "dist") == [], MESSAGE


def test_controls(tmp_path):
    pages = {
        "a": "RedotPay (non-custodial, Visa)",
        "b": "Non-custodial cards (ether.fi, RedotPay)",
        "c": "Nexo Card Review: Custodial Yield vs. Self-Custody",
    }
    for slug, text in pages.items():
        (tmp_path / slug).mkdir()
        (tmp_path / slug / "index.md").write_text(text)
    got = {Path(h.rsplit(":", 1)[0]).parent.name for h in offenders(tmp_path)}
    assert got == {"a", "b"}, MESSAGE
