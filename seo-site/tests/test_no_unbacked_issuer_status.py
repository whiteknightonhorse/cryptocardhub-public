"""No built page may state an other-issuer status, programme or competitor figure no fact backs."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LITERALS = (
    "Gnosis Pay no longer offers direct consumer sign-ups in most regions",
    ", but direct affiliate closed in 2025",
    "outearns competitors by $200–$500",
    "Why Gnosis Pay Disappeared as an Option",
    "Choose Gnosis Pay if:",
    "Gnosis Pay: Best for EU USDT Holders",
)
NOTICE = "both stop on 20 December 2026"
NOTICE_PAGES = (
    "compare/bleap-vs-gnosis-pay",
    "compare/ether-fi-vs-gnosis-pay",
    "help/gnosis-pay-alternative",
    "tools/gnosis-pay-rewards-calculator",
    "how-to/how-to-sign-up-for-gnosis-pay-alternative",
    "how-to/how-to-switch-from-gnosis-pay-to-ether-fi",
    "reviews/is-gnosis-pay-legit",
    "learn/what-is-gnosis-pay",
)
# CCH-CLAIMS-02c: pages whose "Last verified" bullet 02b removed with no Law unit behind it
LAST_VERIFIED_PAGES = (
    "faq/are-crypto-cards-a-good-idea",
    "compare/best-crypto-card-for-ethereum",
    "compare/best-crypto-card-for-high-spenders",
    "compare/best-crypto-card-for-online-shopping",
    "compare/best-crypto-card-for-solana",
    "hub/best-crypto-card-for-spending",
    "geo/best-crypto-card-germany",
    "hub/crypto-card-cashback-top-picks",
    "for/crypto-card-for-daily-spending",
    "for/crypto-card-for-entrepreneurs",
    "for/crypto-card-for-gamers",
    "for/crypto-card-for-groceries",
    "for/crypto-card-for-high-net-worth",
    "for/crypto-card-for-inflation-hedge",
    "for/crypto-card-for-onlyfans-creators",
    "for/crypto-card-for-passive-income-while-spending",
    "for/crypto-card-for-small-business",
    "for/crypto-card-for-steam",
    "for/crypto-card-for-tax-efficiency-us",
    "for/crypto-card-for-usd-spending",
    "for/crypto-card-for-utility-bills",
    "for/crypto-card-for-youtubers",
    "help/crypto-card-insufficient-balance",
    "tools/crypto-card-monthly-spend-calculator",
    "help/crypto-card-stuck-loading",
    "tools/crypto-card-tax-calculator-usa",
    "for/crypto-card-to-accumulate-bitcoin",
    "for/crypto-card-to-avoid-banks",
    "help/crypto-card-transaction-failed",
    "learn/crypto-card-vs-wise-card",
    "compare/crypto-com-vs-binance-card",
    "hub/defi-crypto-card",
    "reviews/ether-fi-cash-review-uk",
    "compare/ether-fi-cash-vs-crypto-com",
    "learn/how-does-ether-fi-cash-work",
    "learn/how-is-crypto-card-cashback-paid",
    "how-to/how-to-add-beneficiary-crypto-card",
    "how-to/how-to-maximize-crypto-card-cashback",
    "how-to/how-to-pay-rent-with-crypto-card",
    "how-to/how-to-recover-ether-fi-account",
    "how-to/how-to-report-lost-crypto-card",
    "faq/is-ether-fi-available-in-my-country",
    "learn/mastercard-vs-visa-crypto-card",
    "learn/metal-vs-plastic-crypto-card",
    "learn/stablecoin-card-vs-traditional-debit-card",
    "learn/tier-1-vs-tier-2-crypto-com-card",
    "faq/who-issues-ether-fi-cash-card",
    "help/why-is-my-crypto-card-not-working",
)
MESSAGE = (
    "Other-issuer status/programme/arithmetic statements need a fact in config/facts/ "
    "(CCH-ISSUERS-03a/03b); a literal that is back in dist means the corpus edit was lost."
)


def offenders(root):
    out = []
    for p in sorted(Path(root).rglob("*")):
        if p.suffix in (".html", ".md") and p.is_file():
            text = p.read_text(encoding="utf-8", errors="replace")
            out += [f"{p}: {lit}" for lit in LITERALS if lit in text]
    return out


def test_dist_has_no_unbacked_issuer_status():
    assert offenders(ROOT / "dist") == [], MESSAGE


def test_controls(tmp_path):
    (tmp_path / "a.md").write_text("x " + LITERALS[0])
    (tmp_path / "b.html").write_text("clean")
    assert len(offenders(tmp_path)) == 1


def test_issuer_stop_date_quote_stands_on_the_eight_notice_pages():
    missing = [
        f"{page}/index.{ext}"
        for page in NOTICE_PAGES
        for ext in ("html", "md")
        if NOTICE not in (ROOT / "dist" / page / f"index.{ext}").read_text(encoding="utf-8")
    ]
    assert missing == [], "CCH-ISSUERS-05b: the issuer's stop-date quote is missing"


NL_FORBIDDEN_RE = r"(?<![\d.])[2345] % cashback"
NL_FORBIDDEN_STR = "up to 5% cashback"
NL_FORBIDDEN_UNBACKED = "shifted twice"
NL_REQUIRED = ("1.5 % cashback", "2.5 % cashback", "3.5 % cashback", "4.5 % cashback", "up to 4.5% cashback")


def nl_problems(root):
    """CCH-ISSUERS-08: the Netherlands page states Crypto.com tiers as crypto.com/nl/cards does (1.5/2.5/3.5/4.5)."""
    import re
    out = []
    for ext in ("html", "md"):
        text = (Path(root) / "geo/best-crypto-card-netherlands" / f"index.{ext}").read_text(encoding="utf-8")
        if re.search(NL_FORBIDDEN_RE, text):
            out.append(f"{ext}: old tier figure")
        if NL_FORBIDDEN_STR in text:
            out.append(f"{ext}: {NL_FORBIDDEN_STR}")
        if NL_FORBIDDEN_UNBACKED in text:
            out.append(f"{ext}: {NL_FORBIDDEN_UNBACKED}")
        out += [f"{ext}: missing {r}" for r in NL_REQUIRED if r not in text]
    return out


def test_netherlands_page_states_issuer_tier_cashback():
    assert nl_problems(ROOT / "dist") == []


CLAIMS_LITERALS = (
    "3.2× the yield",
    "Airdrop eligibility is usually based on",
    "resets on your card's anniversary",
    "10–15% annual gains on every dollar spent",
    "adjust based on network health",
)


def test_dist_has_no_unsourced_ether_fi_statements():
    """CCH-CLAIMS-01: no term/mechanism/statistic about ether.fi that no fact or source backs."""
    hits = [f"{p}: {lit}" for p in sorted((ROOT / "dist").rglob("index.*"))
            if p.suffix in (".html", ".md")
            for lit in CLAIMS_LITERALS
            if lit in p.read_text(encoding="utf-8", errors="replace")]
    assert hits == [], hits


OTHER_ISSUER_FIGURES_LITERALS = (
    "**Bybit cashback:** 2–5 %",
    "Crypto.com charges 0% issuance but levies 2–3% FX",
    "Crypto.com: $10,000 spend at 1.5% FX = $150 loss",
)


def test_dist_has_no_unbacked_other_issuer_figures():
    """CCH-ISSUERS-09b: other-issuer figures that no fact of that issuer backs."""
    hits = [f"{p}: {lit}" for p in sorted((ROOT / "dist").rglob("index.*"))
            if p.suffix in (".html", ".md")
            for lit in OTHER_ISSUER_FIGURES_LITERALS
            if lit in p.read_text(encoding="utf-8", errors="replace")]
    assert hits == [], hits


SPEND_LIMIT_LITERALS = (
    "Core tier: $2,000/month",
    "hit Core limits",
    "$10,000 Luxe",
    "hit this limit",
    "reset happens on calendar month",
    "Monthly Spending Limits",  # CCH-CLAIMS-04b
    "Monthly Spend Limits",
)
SPEND_LIMIT_HEADING_SKIP = (  # CCH-CLAIMS-05: 3 withdraw candidates + the V1 STAY heading of headings-v1.tsv
    "how-to/how-to-set-spending-limit-crypto-card",
    "help/crypto-card-limit-exceeded",
    "faq/what-is-the-daily-limit-on-ether-fi-cash",
    "compare/bleap-vs-gnosis-pay",
)
SPEND_LIMIT_HELD_PAGES = (  # held by CCH-CLAIMS-02b, writer card removes
    "for/crypto-card-with-low-kyc",
)
SPEND_LIMIT_DAILY_STAY = {  # daily cap STAY, CCH-CLAIMS-02a2 stay-list rows 86-87
    "help/bybit-card-declined": "daily limit ($2,000 Core, $10,000 Luxe)",
}


def test_dist_has_no_spend_limit_family_literals():
    """CCH-CLAIMS-02b: no fact holds a monthly per-tier spend limit; the literals must stay out."""
    dist = ROOT / "dist"
    skip = {dist / page / f"index.{ext}" for page in SPEND_LIMIT_HELD_PAGES for ext in ("html", "md")}
    heading_skip = {dist / page / f"index.{ext}" for page in SPEND_LIMIT_HEADING_SKIP for ext in ("html", "md")}
    daily = {dist / page / f"index.{ext}": phrase
             for page, phrase in SPEND_LIMIT_DAILY_STAY.items() for ext in ("html", "md")}
    hits = []
    for p in sorted(dist.rglob("index.*")):
        if p.suffix not in (".html", ".md") or p in skip:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if p in daily:
            text = text.replace(daily[p], "")
        hits += [f"{p}: {lit}" for lit in SPEND_LIMIT_LITERALS
                 if lit in text and not (p in heading_skip and lit.startswith("Monthly Spend"))]
    assert hits == [], hits


def test_restored_pages_render_last_verified():
    missing = [f"{p}.{ext}" for p in LAST_VERIFIED_PAGES for ext in ("html", "md")
               if "Last verified" not in (ROOT / "dist" / p / f"index.{ext}").read_text(encoding="utf-8")]
    assert missing == [], "CCH-CLAIMS-02c: the Last verified bullet is gone from the built page"
