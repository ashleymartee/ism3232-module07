# style.py
# Author: Ashley Marte

import html

import streamlit as st

BASE_CSS = """
<style>
:root {
  --ink: #0F1A17; --paper: #F2EBDD; --brass: #D9B15A; --brass-d: #6B4C0C;
  --ox: #7A1F2B; --text: #1B1712; --muted: #4A4237;
  --serif: "Didot", "Bodoni 72", "Bodoni MT", "Playfair Display", Georgia, "Times New Roman", serif;
  --sans: "Avenir Next", "Helvetica Neue", -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
}
html, body, .stApp, [class*="css"] { font-family: var(--sans); }
h1, h2, h3, h4 { font-family: var(--serif) !important; font-weight: 600; letter-spacing: -0.01em; }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMain"], section.main { scroll-timeline: --pg block; }
.block-container { max-width: 1180px; padding: 3rem clamp(1rem, 3vw, 2rem) 7rem; }
:focus-visible { outline: 3px solid #F5A623 !important; outline-offset: 2px; }
.hm-seal {
  width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center; flex: none;
  background: radial-gradient(circle at 30% 28%, #F0D48F, #B8892B 60%, #7C5A12); color: #2A1D05;
  font: 700 1.3rem var(--serif); box-shadow: 3px 4px 10px rgba(0,0,0,.45), inset 0 0 0 2px rgba(255,240,200,.5);
}
@keyframes sway { 0%, 100% { transform: rotate(-3deg); } 50% { transform: rotate(3deg); } }
@keyframes reveal { from { opacity: .25; transform: translateY(36px); } to { opacity: 1; transform: none; } }
@keyframes far { to { transform: translateY(70px); } }
@keyframes mid { to { transform: translateY(-24px); } }
@keyframes near { to { transform: translateY(-60px); } }
@keyframes grow { from { height: 7vh; } to { height: 100vh; } }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
</style>
"""

HOME_CSS = """
<style>
.stApp {
  background:
    radial-gradient(760px 520px at 8% -4%, rgba(255,190,100,.30), transparent 62%),
    radial-gradient(1400px 900px at 8% -4%, rgba(255,190,100,.08), transparent 70%),
    #0B120F;
}
.block-container { padding-top: 1.2rem; }
.hm-ribbonbar {
  position: fixed; left: 4px; top: 0; width: 8px; height: 7vh; z-index: 50; pointer-events: none;
  background: linear-gradient(90deg, #5d1520, #8f2a38 50%, #5d1520);
  clip-path: polygon(0 0, 100% 0, 100% 100%, 50% calc(100% - 10px), 0 100%);
}
.hm-nav { display: flex; flex-wrap: wrap; align-items: center; gap: .8rem; padding: .4rem .2rem 1rem; color: var(--paper); }
.hm-brand { font: 600 1.15rem var(--serif); letter-spacing: .04em; }
.hm-tag { margin-left: auto; font-size: .72rem; letter-spacing: .18em; text-transform: uppercase; color: var(--brass);
  border: 1px solid rgba(217,177,90,.5); padding: .3rem .8rem; border-radius: 999px; }
.hm-hero {
  --hp: clamp(1.4rem, 4vw, 3.4rem);
  position: relative; isolation: isolate; overflow: hidden; display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); gap: clamp(1rem, 3vw, 3rem); align-items: center;
  min-height: clamp(520px, 74vh, 740px); padding: var(--hp); border-radius: 28px;
  border: 1px solid rgba(217,177,90,.25);
  background: linear-gradient(160deg, rgba(255,200,120,.10), rgba(255,200,120,0) 40%), #101C18;
  box-shadow: 0 40px 80px -30px rgba(0,0,0,.8);
}
.hm-bg {
  position: absolute; top: -60px; right: 0; bottom: 0; left: 0; z-index: -2; opacity: .5; filter: blur(1.2px);
  background: repeating-linear-gradient(90deg, #1d3128 0 16px, #26402f 16px 24px, #2b1d1d 24px 44px, #16231c 44px 58px, #3a2f18 58px 68px);
  -webkit-mask-image: linear-gradient(to bottom, transparent 0, #000 35%, #000 62%, transparent 100%);
  mask-image: linear-gradient(to bottom, transparent 0, #000 35%, #000 62%, transparent 100%);
}
.hm-lamp {
  position: absolute; z-index: -1; top: -90px; left: -40px; width: min(360px, 50%); height: 170px;
  border-radius: 0 0 70% 20% / 0 0 100% 30%; background: linear-gradient(135deg, #2c2110, #0d0a05 70%);
  box-shadow: inset -10px -12px 24px rgba(255,200,120,.35), 0 40px 90px 10px rgba(255,190,100,.28);
}
.hm-copy { position: relative; z-index: 2; min-width: 0; }
.hm-eyebrow { font-size: .74rem; letter-spacing: .24em; text-transform: uppercase; color: var(--brass); margin: 0 0 1rem; }
.hm-hero h1.hm-h1 {
  font-size: clamp(2.6rem, 6.6vw, 6rem) !important; line-height: .98 !important; letter-spacing: -.02em !important;
  margin: 0 0 1.2rem !important; padding: 0 !important; color: var(--paper) !important; text-shadow: 3px 5px 18px rgba(0,0,0,.55);
}
.hm-h1 em { color: var(--brass); font-style: italic; }
.hm-lede { font-size: clamp(1rem, 1.5vw, 1.2rem); line-height: 1.55; color: #E7DFCC; max-width: 34rem; }
.hm-scene { position: relative; z-index: 1; min-width: 0; align-self: end; margin: 0 calc(-1 * var(--hp)) calc(-1 * var(--hp)) 0; }
.hm-scene svg { width: 100%; height: auto; display: block; overflow: visible; filter: drop-shadow(0 26px 24px rgba(0,0,0,.45)); }
.hm-ribbon { transform-box: fill-box; transform-origin: 50% 0; animation: sway 7s ease-in-out infinite; }
.hm-book { transition: transform .5s cubic-bezier(.2,.7,.2,1); }
.hm-scene:hover .hm-book { transform: translateY(-8px) rotate(-.6deg); }
.hm-chapters { display: grid; gap: clamp(1.6rem, 4vw, 3rem); margin: clamp(2rem, 6vw, 4.5rem) 0; }
.hm-page {
  position: relative; display: grid; grid-template-columns: minmax(3.5rem, 7rem) minmax(0, 1fr) minmax(0, 15rem);
  gap: 1.5rem; align-items: center; padding: clamp(1.4rem, 3vw, 2.4rem) clamp(1.2rem, 3vw, 2.6rem);
  border-radius: 6px 18px 18px 6px; border-left: 10px solid #1F3A2F; color: var(--text);
  background:
    repeating-linear-gradient(180deg, transparent 0 1.85rem, rgba(60,40,10,.07) 1.85rem calc(1.85rem + 1px)),
    linear-gradient(100deg, #E6DCC6, #F5EEDF 18%, #F2EBDD);
  box-shadow: 16px 22px 40px -8px rgba(0,0,0,.55), inset 0 0 60px rgba(120,80,20,.12);
}
.hm-num { font-family: var(--serif); font-size: clamp(3.4rem, 7vw, 5.6rem); line-height: 1; color: var(--ox); font-style: italic; }
.hm-page h2 {
  font-size: clamp(1.6rem, 3.2vw, 2.5rem) !important; line-height: 1.05 !important; margin: 0 0 .6rem !important;
  padding: 0 !important; color: var(--text) !important;
}
.hm-body { font-size: 1.05rem; line-height: 1.55; color: var(--muted); }
.hm-fig { border-top: 2px solid var(--ox); padding-top: .6rem; min-width: 0; }
.hm-fig b { display: block; font: 600 clamp(1.6rem, 3vw, 2.3rem) var(--serif); color: var(--text); overflow-wrap: anywhere; }
.hm-fig span { font-size: .78rem; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
.hm-finale { text-align: center; padding: clamp(2rem, 6vw, 4.5rem) 1rem 1rem; color: var(--paper); }
.hm-finale .hm-seal { margin: 0 auto 1.2rem; width: 64px; height: 64px; font-size: 2rem; }
.hm-finale h2 {
  font-size: clamp(2.2rem, 6vw, 4.6rem) !important; line-height: 1 !important; margin: 0 0 1rem !important;
  padding: 0 !important; color: var(--paper) !important;
}
.hm-finale .hm-lede { margin: 0 auto; }
.hm-foot { text-align: center; color: #CFC6B0; font-size: .82rem; line-height: 1.7; padding: 2.2rem 1rem 0; margin-top: 2.5rem; border-top: 1px solid rgba(217,177,90,.25); }
[data-testid="stButton"] { display: flex; justify-content: center; margin-top: 1.4rem; }
.stApp .stButton > button {
  background: linear-gradient(180deg, #E3C173, #B8892B); color: #241802; border: 1px solid #F0D48F; border-radius: 999px;
  padding: .7rem 1.8rem; font-weight: 700; letter-spacing: .04em; box-shadow: 4px 6px 16px rgba(0,0,0,.5);
  transition: transform .2s, box-shadow .2s;
}
.stApp .stButton > button:hover { transform: translateY(-3px); box-shadow: 6px 12px 22px rgba(0,0,0,.55); color: #241802; border-color: #FFF3CC; }
.stApp .stButton > button p { color: #241802; font-weight: 700; }
div[role="dialog"] { background: var(--paper) !important; border-radius: 18px !important; }
@media (max-width: 860px) {
  .hm-hero { grid-template-columns: 1fr; min-height: 0; }
  .hm-scene { margin: 0 calc(-1 * var(--hp)) calc(-1 * var(--hp)); }
  .hm-page { grid-template-columns: 1fr; gap: .6rem; }
  .hm-num { font-size: 3rem; }
}
@supports (animation-timeline: scroll()) {
  .hm-bg { animation: far linear both; animation-timeline: --pg; animation-range: 0px 800px; }
  .hm-lamp { animation: near linear both; animation-timeline: --pg; animation-range: 0px 800px; }
  .hm-scene { animation: mid linear both; animation-timeline: --pg; animation-range: 0px 800px; }
  .hm-ribbonbar { animation: grow linear both; animation-timeline: --pg; }
  .hm-reveal { animation: reveal linear both; animation-timeline: view(); animation-range: entry 5% entry 55%; }
}
</style>
"""

DASH_CSS = """
<style>
.stApp {
  background:
    radial-gradient(900px 520px at 6% -6%, rgba(255,214,150,.5), transparent 62%),
    radial-gradient(rgba(60,40,10,.06) 1px, transparent 1.5px) 0 0 / 7px 7px,
    #EFE7D6;
}
[data-testid="stSidebar"] { background: linear-gradient(180deg, #0F1A17, #14241E); border-right: 1px solid rgba(217,177,90,.35); }
[data-testid="stSidebar"], [data-testid="stSidebar"] * { color: #F2EBDD; }
.rd-brand { display: flex; align-items: center; gap: .7rem; margin: .2rem 0 1rem; }
.rd-brand b { font: 600 1.15rem var(--serif); letter-spacing: .03em; }
.rd-user { font-size: .85rem; color: #CFC6B0; margin-bottom: 1rem; border-bottom: 1px solid rgba(217,177,90,.3); padding-bottom: .9rem; overflow-wrap: anywhere; }
.rd-side-kicker { font-size: .68rem; letter-spacing: .22em; text-transform: uppercase; color: var(--brass) !important; margin: 1rem 0 .3rem; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: .15rem; }
[data-testid="stSidebar"] [role="radiogroup"] label {
  padding: .55rem .8rem; border-radius: 8px; border-left: 3px solid transparent; cursor: pointer; transition: background .2s, border-color .2s;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(217,177,90,.12); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: rgba(217,177,90,.18); border-left-color: var(--brass); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:focus-visible) { outline: 3px solid #F5A623; }
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child { display: none; }
.rd-head { margin: .2rem 0 1.4rem; padding-bottom: 1rem; border-bottom: 3px double rgba(60,40,10,.35); }
.rd-kicker { font-size: .72rem; letter-spacing: .24em; text-transform: uppercase; color: var(--brass-d); font-weight: 700; }
.rd-head h1.rd-title {
  font-size: clamp(2rem, 4.6vw, 3.4rem) !important; line-height: 1.02 !important; margin: .25rem 0 .4rem !important;
  padding: 0 !important; color: var(--text) !important; overflow-wrap: anywhere;
}
.rd-blurb { color: var(--muted); max-width: 46rem; font-size: 1.02rem; line-height: 1.5; }
.rd-band { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem; margin: 0 0 1.6rem; }
.rd-tile {
  background: linear-gradient(160deg, #FBF7EC, #F2EBDD); border: 1px solid rgba(60,40,10,.18); border-top: 3px solid var(--ox);
  border-radius: 6px 16px 6px 16px; padding: 1rem 1.2rem; box-shadow: 6px 9px 18px -6px rgba(60,40,10,.35);
}
.rd-tile b { display: block; font: 600 clamp(1.5rem, 2.6vw, 2.1rem) var(--serif); color: var(--text); overflow-wrap: anywhere; }
.rd-tile span { font-size: .72rem; letter-spacing: .16em; text-transform: uppercase; color: var(--muted); }
.rd-foot { text-align: center; color: var(--muted); font-size: .82rem; line-height: 1.7; margin-top: 2.5rem; padding-top: 1rem; border-top: 3px double rgba(60,40,10,.3); }
[data-testid="stVerticalBlockBorderWrapper"] { background: #FBF7EC; border-radius: 6px 16px 6px 16px; }
[data-testid="stMetric"] { background: #FBF7EC; border: 1px solid rgba(60,40,10,.18); border-left: 4px solid var(--brass-d); border-radius: 10px; padding: .8rem 1rem; }
[data-testid="stChatMessage"] { background: #FBF7EC; border: 1px solid rgba(60,40,10,.18); border-radius: 6px 16px 6px 16px; padding: 1rem; }
.stTabs [data-baseweb="tab-list"] { gap: 1.6rem; border-bottom: 1px solid rgba(60,40,10,.25); flex-wrap: wrap; }
.stTabs [data-baseweb="tab"] { padding: .5rem 0; height: auto; }
.stTabs [data-baseweb="tab"] p { font: 600 1.02rem var(--serif); color: var(--muted); }
.stTabs [aria-selected="true"] p { color: var(--ox); }
.stTabs [data-baseweb="tab-highlight"] { background: var(--ox); height: 3px; }
.stButton > button, [data-testid="stFormSubmitButton"] > button, [data-testid="stDownloadButton"] > button {
  border-radius: 999px; font-weight: 600; padding: .45rem 1.2rem; border: 1px solid rgba(60,40,10,.4); background: #FBF7EC; color: var(--text);
}
.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover, [data-testid="stDownloadButton"] > button:hover { border-color: var(--ox); color: var(--ox); }
[data-testid="stSidebar"] .stButton > button { background: transparent; color: #F2EBDD; border-color: rgba(217,177,90,.6); }
[data-testid="stSidebar"] .stButton > button:hover { background: rgba(217,177,90,.15); color: #F2EBDD; }
[data-testid="stPopover"] { position: fixed; bottom: 24px; right: 24px; z-index: 1000; width: auto; }
[data-testid="stPopover"] button { background: var(--ink); border: 2px solid var(--brass); border-radius: 999px; padding: .7rem 1.4rem; box-shadow: 4px 8px 22px rgba(0,0,0,.4); }
[data-testid="stPopover"] button, [data-testid="stPopover"] button p { color: var(--paper); font-weight: 700; }
[data-testid="stPopover"] button:hover { background: var(--ox); }
[data-testid="stPopoverBody"] { width: min(440px, 92vw); max-height: 80vh; border-radius: 16px; }
</style>
"""

SCENE = """<svg viewBox="40 170 480 260" role="img" aria-label="A closed green leather ledger with a red ribbon bookmark resting on a wooden desk, lit by a lamp from the upper left">
<defs>
<linearGradient id="wd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a3a1c"/><stop offset="1" stop-color="#2a1a0c"/></linearGradient>
<linearGradient id="cv" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#34614c"/><stop offset=".55" stop-color="#1F3A2F"/><stop offset="1" stop-color="#0f211a"/></linearGradient>
<linearGradient id="sp" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#143023"/><stop offset="1" stop-color="#0c1f16"/></linearGradient>
<linearGradient id="pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F6EFDF"/><stop offset="1" stop-color="#CDBF9F"/></linearGradient>
<radialGradient id="gl" cx=".12" cy=".05" r=".9"><stop offset="0" stop-color="#FFE2A8" stop-opacity=".6"/><stop offset="1" stop-color="#FFE2A8" stop-opacity="0"/></radialGradient>
<filter id="bl" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>
<linearGradient id="fd" gradientUnits="userSpaceOnUse" x1="40" y1="0" x2="200" y2="0"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>
<mask id="dm" maskUnits="userSpaceOnUse" x="-400" y="150" width="3000" height="600"><rect x="-400" y="150" width="3000" height="600" fill="url(#fd)"/></mask>
</defs>
<g mask="url(#dm)">
<path d="M-400 278 L2200 278 L2200 700 L-400 700 Z" fill="url(#wd)"/>
<path d="M-400 278 L2200 278" stroke="#B88A4A" stroke-opacity=".7" stroke-width="2" fill="none"/>
<g stroke="#000" stroke-opacity=".2" fill="none"><path d="M-400 312 L2200 312"/><path d="M-400 350 L2200 350"/><path d="M-400 392 L2200 392"/></g>
</g>
<polygon points="130,372 430,350 520,382 300,414" fill="#000" opacity=".5" filter="url(#bl)"/>
<g class="hm-book">
<polygon points="104,292 380,272 424,328 148,352" fill="url(#cv)"/>
<polygon points="148,352 424,328 424,352 148,376" fill="url(#pg)"/>
<g stroke="#8a7a58" stroke-opacity=".5" fill="none"><path d="M148 359 L424 335"/><path d="M148 366 L424 342"/><path d="M148 372 L424 348"/></g>
<polygon points="104,292 148,352 148,376 104,316" fill="url(#sp)"/>
<polygon points="128,300 366,283 402,328 160,347" fill="none" stroke="#D9B15A" stroke-width="1.6" stroke-opacity=".85"/>
<ellipse cx="262" cy="314" rx="34" ry="22" fill="#D9B15A"/>
<text x="262" y="323" text-anchor="middle" font-size="26" font-weight="700" fill="#2A1D05" style="font-family: Didot, 'Bodoni 72', Georgia, serif">R</text>
<polygon points="104,292 380,272 424,328 148,352" fill="url(#gl)"/>
<g class="hm-ribbon"><path d="M322 359 L338 358 L343 405 L331 397 L320 407 Z" fill="#7A1F2B"/></g>
</g>
</svg>"""


def _h(text):
    """Make text safe for HTML. A $ becomes an entity so Streamlit does not read it as math."""
    return html.escape(str(text)).replace("$", "&#36;")


def apply_home_style():
    """Add the dark, lamp-lit styling for the public homepage."""
    st.markdown(BASE_CSS + HOME_CSS, unsafe_allow_html=True)


def apply_dash_style():
    """Add the paper-and-ink styling for the private dashboard."""
    st.markdown(BASE_CSS + DASH_CSS, unsafe_allow_html=True)


def hero_html():
    """Return the top bar and the big opening scene."""
    return (
        '<div class="hm-ribbonbar" aria-hidden="true"></div>'
        '<div class="hm-nav"><span class="hm-seal">R</span>'
        '<span class="hm-brand">Reade Intelligence</span>'
        '<span class="hm-tag">Private credit · Demo</span></div>'
        '<div class="hm-hero">'
        '<div class="hm-bg" aria-hidden="true"></div>'
        '<div class="hm-lamp" aria-hidden="true"></div>'
        '<div class="hm-copy">'
        '<div class="hm-eyebrow">Private credit portfolio operations</div>'
        '<h1 class="hm-h1">Every loan,<br><em>on the record.</em></h1>'
        '<div class="hm-lede">Reade keeps the book on your facilities, covenants and '
        "reporting dates, and files change requests that only a person on staff "
        "can approve.</div></div>"
        f'<div class="hm-scene">{SCENE}</div></div>'
    )


def chapters_html(commitments, facility_count, breaches):
    """Return the three ledger pages. The numbers come from the database."""
    noun = "facility" if facility_count == 1 else "facilities"
    flag = "covenant breach" if breaches == 1 else "covenant breaches"
    pages = [
        (
            "I",
            "The Record",
            "Borrowers, facilities and covenant tests, kept in one book and answered from the data, never from memory.",
            f"${commitments / 1_000_000:,.1f}M",
            f"committed across {facility_count} {noun}",
        ),
        (
            "II",
            "The Watch",
            "Covenant results and reporting dates are checked against the record, so a missed date or a breach shows up first.",
            str(breaches),
            f"{flag} on watch",
        ),
        (
            "III",
            "The Seal",
            "Reade proposes a change. Staff approve or reject it. Until a person puts a seal on it, nothing in the book moves.",
            "Zero",
            "changes without a staff approval",
        ),
    ]
    cards = "".join(
        f'<div class="hm-page hm-reveal"><div class="hm-num">{_h(n)}</div>'
        f'<div><h2>{_h(t)}</h2><div class="hm-body">{_h(b)}</div></div>'
        f'<div class="hm-fig"><b>{_h(big)}</b><span>{_h(small)}</span></div></div>'
        for n, t, b, big, small in pages
    )
    return f'<div class="hm-chapters">{cards}</div>'


def finale_html():
    """Return the closing call to action."""
    return (
        '<div class="hm-finale hm-reveal"><div class="hm-seal">R</div>'
        "<h2>Request entry.</h2>"
        '<div class="hm-lede">Analysts look things up and propose changes. Staff '
        "approve them. Sample data only, no account, nothing saved.</div></div>"
    )


def home_footer(email):
    """Return the business details for the bottom of the homepage."""
    return (
        '<div class="hm-foot">© 2026 Reade Intelligence · A student capstone project '
        f"for ISM3232 · Fictional sample data only<br>Contact: {_h(email)}</div>"
    )


def page_head(kicker, title, blurb=""):
    """Return the heading block at the top of a dashboard page."""
    return (
        f'<div class="rd-head"><div class="rd-kicker">{_h(kicker)}</div>'
        f'<h1 class="rd-title">{_h(title)}</h1><div class="rd-blurb">{_h(blurb)}</div></div>'
    )


def stat_band(items):
    """Return a row of big numbers. Items are (label, value) pairs."""
    tiles = "".join(
        f'<div class="rd-tile"><b>{_h(value)}</b><span>{_h(label)}</span></div>'
        for label, value in items
    )
    return f'<div class="rd-band">{tiles}</div>'


def sidebar_brand(name, role):
    """Return the logo and who is signed in, for the sidebar."""
    return (
        '<div class="rd-brand"><span class="hm-seal">R</span><b>Reade Intelligence</b></div>'
        f'<div class="rd-user">{_h(name)} · {_h(role)}</div>'
    )


def dash_footer(email):
    """Return the business details for the bottom of every dashboard page."""
    return (
        '<div class="rd-foot">© 2026 Reade Intelligence · Student capstone project, '
        f"ISM3232 · Fictional sample data only · Contact: {_h(email)}</div>"
    )