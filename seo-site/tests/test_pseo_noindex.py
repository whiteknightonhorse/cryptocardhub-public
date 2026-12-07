"""CCH-NOINDEX-01 gate — built dist, not sources (Y50). Law literals in the test (Y49)."""
from __future__ import annotations

from pathlib import Path

import pytest

DIST = Path(__file__).resolve().parent.parent / "dist"
pytestmark = pytest.mark.skipif(
    not (DIST / "sitemap-0.xml").is_file(), reason="seo-site/dist absent — run pnpm build first")

NOINDEX = ["how-to/how-to-set-spending-limit-crypto-card", "faq/what-is-the-daily-limit-on-ether-fi-cash"]
CONTROL = "how-to/how-to-add-beneficiary-crypto-card"
META = 'name="robots" content="noindex'


def _html(p):
    return (DIST / p / "index.html").read_text()


@pytest.mark.parametrize("p", NOINDEX)
def test_flagged_page_has_noindex_and_leaves_sitemap(p):
    assert META in _html(p)
    assert f"https://defycard.com/{p}/<" not in (DIST / "sitemap-0.xml").read_text()


def test_unflagged_page_is_indexable_and_listed():
    assert (DIST / CONTROL / "index.html").is_file(), "pick another control page"
    assert META not in _html(CONTROL)
    assert f"https://defycard.com/{CONTROL}/<" in (DIST / "sitemap-0.xml").read_text()
