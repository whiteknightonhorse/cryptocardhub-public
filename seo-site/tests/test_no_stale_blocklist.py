"""No built page may carry ether.fi's retired blocklist wording (CCH-AVAIL-05b)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LITERALS = ("Belarus, Bangladesh", "suspended Philippines services")
MESSAGE = (
    "Retired availability wording is back in the built site. Availability comes from "
    "config/availability.yaml (issuer allow-list); fix the source page, not dist."
)


def offenders(root):
    root = Path(root)
    paths = list(root.rglob("index.html")) + list(root.rglob("*.md"))
    return sorted(
        str(p)
        for p in paths
        if any(s in p.read_text(encoding="utf-8", errors="replace") for s in LITERALS)
    )


def test_dist_has_no_stale_blocklist():
    assert offenders(ROOT / "dist") == [], MESSAGE


def test_controls(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "index.html").write_text("blocked: Belarus, Bangladesh")
    (tmp_path / "b.md").write_text("suspended Philippines services")
    (tmp_path / "c.md").write_text("clean")
    got = {Path(p).name for p in offenders(tmp_path)}
    assert got == {"index.html", "b.md"}, MESSAGE
