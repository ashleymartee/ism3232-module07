# style.py
# Author: Ashley Marte

import html

import streamlit as st

BASE_CSS = """
<style>
:root {
  --bg: #FFFFFF; --surf: #F5F7FB; --surf2: #ECF0F7; --line: #D9E0EB; --line2: #E8ECF3;
  --ink: #0E1420; --mute: #566277; --blue: #1F4FFF; --blued: #1236B8; --navy: #0B1B4D;
  --org: #F26B1D; --yel: #F5B700; --grid: rgba(31,79,255,.17);
  --disp: "Avenir Next", "SF Pro Display", "Helvetica Neue", Inter, Arial, sans-serif;
  --sans: "Avenir Next", "SF Pro Text", "Helvetica Neue", Inter, Arial, sans-serif;
}
:root:has(.rd-dark) {
  --bg: #E2E2E2; --surf: #DADADA; --surf2: #D1D1D1; --line: #BDBDBD; --line2: #CBCBCB;
  --ink: #161616; --mute: #5A5A5A; --grid: rgba(31,79,255,.2);
}
html:has(.rd-dark) { filter: invert(1) hue-rotate(180deg); background: var(--bg); }
@property --mx { syntax: "<number>"; inherits: true; initial-value: 0; }
@property --my { syntax: "<number>"; inherits: true; initial-value: 0; }
@property --lift { syntax: "<number>"; inherits: true; initial-value: 1; }
html, body, .stApp, [class*="css"] { font-family: var(--sans); color: var(--ink); }
.stApp { background: var(--bg); }
h1, h2, h3, h4 { font-family: var(--disp) !important; font-weight: 700; letter-spacing: -0.03em; color: var(--ink); }
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"] { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbarActions"], [data-testid="stMainMenu"], [data-testid="stAppDeployButton"], [data-testid="stStatusWidget"] { display: none !important; }
[data-testid="stMain"], section.main { scroll-timeline: --pg block; scroll-behavior: smooth; }
.block-container { overflow-x: clip; max-width: 1280px; padding: 1.4rem clamp(1rem, 3vw, 2.4rem) 6rem; }
:focus-visible { outline: 3px solid var(--blue) !important; outline-offset: 3px; }
[data-testid="stSidebar"] { background: var(--surf); border-right: 1px solid var(--line); }
div[role="dialog"], [data-baseweb="popover"] > div { background: var(--bg) !important; border: 1px solid var(--line) !important; border-radius: 8px !important; }
.hm-mark {
  width: 34px; height: 34px; display: grid; place-items: center; flex: none; background: var(--blue); color: #fff;
  font: 800 1.15rem var(--disp); letter-spacing: -.02em; clip-path: polygon(0 0, 100% 0, 100% 72%, 72% 100%, 0 100%);
}
@keyframes flow { to { background-position: 0 -24px; } }
@keyframes scan { 0% { translate: 0 -8%; opacity: 0; } 12% { opacity: 1; } 88% { opacity: 1; } 100% { translate: 0 108%; opacity: 0; } }
@keyframes float1 { 0%, 100% { translate: 0 0 0; } 50% { translate: 0 0 calc(var(--s) * .018); } }
@keyframes ping { 0% { box-shadow: 0 0 0 0 rgba(245,183,0,.65); } 100% { box-shadow: 0 0 0 14px rgba(245,183,0,0); } }
@keyframes dots { 0%, 80%, 100% { opacity: .25; transform: scale(.8); } 40% { opacity: 1; transform: scale(1.15); } }
@keyframes reveal { from { opacity: .2; transform: translateY(28px); } to { opacity: 1; transform: none; } }
@keyframes grow { from { width: 0; } to { width: 100%; } }
@keyframes nudge { 0%, 72%, 100% { transform: translateX(0); } 86% { transform: translateX(.32rem); } }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } html { scroll-behavior: auto; } }
</style>
"""

DRAWER_CSS = """
<style>
[data-testid="stHorizontalBlock"]:has(.hm-nav) { position: relative; z-index: 50; }
.hm-nav { display: flex; align-items: center; gap: .8rem; padding: .5rem 0; min-height: 3.2rem; }
.hm-brand { font: 700 1.05rem var(--disp); letter-spacing: -.01em; margin-right: 1.4rem; }
.hm-nav { justify-content: space-between; }
.hm-nav .hm-left { display: flex; align-items: center; gap: .8rem; }
.hm-right { display: flex; align-items: center; gap: .6rem; }
.hm-nav a.rd-theme { margin: 0; text-decoration: none; }
.hm-nav a.rd-theme:hover { border-bottom-color: var(--blue); }
.rd-drawer > summary, .hm-nav a.rd-theme { list-style: none; cursor: pointer; display: inline-flex; align-items: center; gap: .7rem; box-sizing: border-box; height: 2.5rem; padding: 0 1rem; border: 1px solid var(--line); border-radius: 4px; background: var(--bg); font: 700 .78rem/1 var(--sans); letter-spacing: .08em; text-transform: uppercase; color: var(--ink); user-select: none; transition: border-color .25s, background .25s; }
.rd-drawer > summary::-webkit-details-marker { display: none; }
.rd-drawer > summary:hover, .hm-nav a.rd-theme:hover { border-color: var(--blue); color: var(--ink); }
.rd-drawer .bars { width: 1.1rem; height: .7rem; border-top: 2px solid currentColor; border-bottom: 2px solid currentColor; position: relative; flex: none; }
.rd-drawer .bars::after { content: ""; position: absolute; left: 0; right: 0; top: 50%; height: 2px; margin-top: -1px; background: currentColor; }
.rd-drawer .mc { display: none; }
.rd-drawer[open] > summary { position: fixed; top: 1.1rem; right: clamp(1rem, 3vw, 2.4rem); z-index: 999999; background: var(--bg); }
.rd-drawer[open] .mo { display: none; } .rd-drawer[open] .mc { display: inline; }
.dr-scrim { display: none; }
.rd-drawer[open] .dr-scrim { display: block; position: fixed; inset: 0; z-index: 999990; background: rgba(11,27,77,.4); animation: fadein .4s ease both; }
.dr-layer { position: fixed; left: 0; right: 0; top: 0; z-index: 999991; display: none; transform-origin: top; }
.rd-drawer[open] .dr-layer { display: block; animation: drop .6s cubic-bezier(.2,.8,.2,1) both; }
.dr-l3 { height: min(78vh, 430px); background: var(--yel); animation-delay: 0s !important; z-index: 999991; }
.dr-l2 { height: min(75vh, 410px); background: var(--org); animation-delay: .07s !important; z-index: 999992; }
.dr-l1 { height: min(72vh, 390px); background: var(--navy); animation-delay: .14s !important; z-index: 999993; color: #fff; box-shadow: 0 18px 40px rgba(11,27,77,.35); }
.dr-in { max-width: 1280px; margin: 0 auto; height: 100%; box-sizing: border-box; padding: 5.2rem clamp(1rem, 3vw, 2.4rem) 2rem; display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 0 2rem; align-content: start; }
.hm-nav .dr-in a { display: block; color: #fff; text-decoration: none; border-top: 1px solid rgba(255,255,255,.28); padding: 1.1rem 0 1.4rem; margin: 0; transition: color .25s, padding-left .35s cubic-bezier(.2,.8,.2,1); }
.hm-nav .dr-in a b { display: block; font: 700 .74rem var(--sans); letter-spacing: .2em; color: var(--yel); margin-bottom: .6rem; }
.hm-nav .dr-in a span { display: block; font: 800 clamp(1.6rem, 3.4vw, 2.6rem) var(--disp); letter-spacing: -.035em; line-height: 1.02; }
.hm-nav .dr-in a:hover { color: var(--yel); padding-left: .7rem; }
.dr-note { grid-column: 1 / -1; color: #C7D3F5; font-size: .82rem; margin-top: 1.2rem; }
@keyframes drop { from { transform: translateY(-105%); } to { transform: none; } }
@keyframes fadein { from { opacity: 0; } to { opacity: 1; } }
.hm-nav a { color: var(--mute); font-size: .86rem; text-decoration: none; padding: .3rem .1rem; margin-right: 1.2rem; border-bottom: 1px solid transparent; transition: color .25s, border-color .25s; }
.hm-nav a:hover { color: var(--ink); border-bottom-color: var(--blue); }
.rd-drawer.tall .dr-l3 { height: min(90vh, 600px); }
.rd-drawer.tall .dr-l2 { height: min(87vh, 580px); }
.rd-drawer.tall .dr-l1 { height: min(84vh, 560px); }
.rd-drawer.fixed > summary { position: fixed; top: 1.1rem; right: clamp(1rem, 3vw, 2.4rem); z-index: 999999; }
.dr-in.compact { overflow-y: auto; padding-top: 5rem; align-content: start; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); }
.hm-nav .dr-in.compact a { padding: .75rem 0 .9rem; }
.hm-nav .dr-in.compact a span { font-size: clamp(1.05rem, 1.9vw, 1.45rem); }
.hm-nav .dr-in a.cur span { color: var(--yel); }
.dr-head { grid-column: 1 / -1; font: 700 .64rem var(--sans); letter-spacing: .22em; text-transform: uppercase; color: #C7D3F5; padding: .9rem 0 .5rem; }
.hm-crumb { color: var(--mute); font-size: .86rem; margin-left: .2rem; }
</style>
"""

HOME_CSS = """
<style>
[data-testid="stHeader"], [data-testid="stHeader"] * { pointer-events: none; }
.hm-progress { position: fixed; top: 0; left: 0; height: 3px; width: 0; z-index: 99; background: var(--blue); pointer-events: none; }
[data-testid="stHorizontalBlock"]:has(.hm-copy) { position: relative; z-index: 1; }
[data-testid="stHorizontalBlock"]:has(.hm-copy) { align-items: center; gap: 0; }
.hm-copy { position: relative; z-index: 3; padding: clamp(1rem, 4vw, 3rem) 0 0; }
.hm-eyebrow { display: inline-flex; align-items: center; gap: .6rem; font-size: .7rem; letter-spacing: .22em; text-transform: uppercase; color: var(--blue); font-weight: 700; margin: 0 0 1.2rem; }
.hm-eyebrow::before { content: ""; width: 28px; height: 2px; background: var(--org); }
.hm-copy h1.hm-h1 {
  font-size: clamp(2.4rem, 4.7vw, 4.5rem) !important; line-height: .96 !important; font-weight: 800 !important; letter-spacing: -.045em !important;
  margin: 0 0 1.4rem !important; padding: 0 !important; color: var(--ink) !important;
}
.hm-h1 em { color: var(--blue); font-style: italic; font-weight: 800; letter-spacing: -.05em; }
.hm-lede { font-size: clamp(1rem, 1.35vw, 1.18rem); line-height: 1.6; color: var(--mute); max-width: 30rem; }
.hm-sub { display: inline-flex; align-items: center; gap: .8rem; margin: 1.1rem 0 0 .2rem; color: var(--ink); text-decoration: none; font-weight: 600; font-size: .9rem; vertical-align: middle; }
.hm-sub .ar, .hm-sub2 .ar { width: 1.6rem; height: .6rem; background: currentColor; transition: transform .45s cubic-bezier(.2,.8,.2,1), width .45s cubic-bezier(.2,.8,.2,1);
  clip-path: polygon(0 44%, 88% 44%, 68% 0, 76% 0, 100% 50%, 76% 100%, 68% 100%, 88% 56%, 0 56%); }
.hm-sub:hover .ar { transform: translateX(.45rem); width: 2.3rem; color: var(--blue); }
.hm-sub:hover { color: var(--blue); }
.cp { --s: min(40vw, 470px); position: relative; height: calc(var(--s) * 1.28); min-height: 440px; perspective: 1700px; perspective-origin: 50% 26%; margin-left: -4%; margin-top: 6.5rem; }
.cp-stage {
  position: absolute; left: 50%; top: 58%; width: var(--s); height: var(--s); margin: calc(var(--s) / -2) 0 0 calc(var(--s) / -2);
  transform-style: preserve-3d; transition: --lift .9s cubic-bezier(.2,.8,.2,1);
  transform: rotateX(calc(60deg + var(--my, 0) * -7deg)) rotateZ(calc(-40deg + var(--mx, 0) * 9deg));
}
.cp, .cp * { pointer-events: none; }
[data-testid="stHorizontalBlock"]:has(.cp):hover .cp { --lift: 1.28; }
.plate {
  position: absolute; inset: 0; transform-style: preserve-3d; border: 1px solid rgba(31,79,255,.45);
  transform: translateZ(calc(var(--s) * .27 * var(--lift, 1) * var(--k)));
  background-color: rgba(255,255,255,.62);
  background-image: linear-gradient(var(--grid) 1px, transparent 1px), linear-gradient(90deg, var(--grid) 1px, transparent 1px);
  background-size: 10% 10%; box-shadow: 0 0 0 1px rgba(255,255,255,.7) inset;
}
.plate::before, .plate::after { content: ""; position: absolute; width: 14px; height: 14px; border: 2px solid var(--blue); }
.plate::before { left: -1px; top: -1px; border-right: 0; border-bottom: 0; }
.plate::after { right: -1px; bottom: -1px; border-left: 0; border-top: 0; }
.pl1 { --k: 0; } .pl2 { --k: 1; animation: float1 7s ease-in-out infinite; } .pl3 { --k: 2; animation: float1 7s ease-in-out -2s infinite; }
.pl2 { background-color: rgba(236,241,255,.55); }
.ground { position: absolute; inset: -6%; transform: translateZ(-2px); background: radial-gradient(closest-side, rgba(11,27,77,.2), transparent 72%); filter: blur(14px); }
.scan { position: absolute; left: 0; right: 0; top: 0; height: 100%; overflow: hidden; pointer-events: none; }
.scan::after { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 9%; background: linear-gradient(180deg, transparent, rgba(245,183,0,.5), transparent); border-bottom: 1px solid var(--yel); animation: scan 5.5s linear infinite; }
.hb { position: absolute; left: calc(var(--s) * var(--x)); top: calc(var(--s) * var(--y)); height: calc(var(--s) * .034); transform-style: preserve-3d;
  width: calc(var(--s) * var(--w)); background: var(--blue); box-shadow: 0 2px 0 rgba(11,27,77,.25); }
.hb.neg { background: var(--org); }
.hb-track { position: absolute; left: calc(var(--s) * .08); right: calc(var(--s) * .08); height: calc(var(--s) * .034); background: var(--surf2); }
.cb { --H: calc(var(--s) * var(--h)); position: absolute; left: calc(var(--s) * var(--x)); top: calc(var(--s) * var(--y));
  width: calc(var(--s) * var(--w)); height: calc(var(--s) * var(--w)); transform-style: preserve-3d; }
.cb > i { position: absolute; display: block; box-sizing: border-box; }
.cb .t { inset: 0; transform: translateZ(var(--H)); }
.cb .f { left: 0; width: 100%; top: calc(100% - var(--H)); height: var(--H); transform-origin: 50% 100%; transform: rotateX(-90deg); }
.cb .b { left: 0; width: 100%; top: calc(var(--H) * -1); height: var(--H); transform-origin: 50% 100%; transform: rotateX(-90deg); }
.cb .r { left: 100%; top: 0; width: var(--H); height: 100%; transform-origin: 0 50%; transform: rotateY(-90deg); }
.cb .l { left: 0; top: 0; width: var(--H); height: 100%; transform-origin: 0 50%; transform: rotateY(-90deg); }
.cb.out > i { background: rgba(31,79,255,.1); border: 1px solid rgba(31,79,255,.5); }
.cb.out .t { background: rgba(31,79,255,.06); }
.cb.in .t { background: #7C9BFF; } .cb.in .l, .cb.in .b { background: #3F69FF; } .cb.in .f { background: #1F4FFF; } .cb.in .r { background: #1636BF; }
.cb.warn.in .t { background: #FFB483; } .cb.warn.in .l, .cb.warn.in .b { background: #F58A47; } .cb.warn.in .f { background: #F26B1D; } .cb.warn.in .r { background: #C4500F; }
.wire { position: absolute; left: calc(var(--s) * var(--x)); top: calc(var(--s) * var(--y)); width: 2px; height: calc(var(--s) * .54 * var(--lift, 1));
  transform-origin: 50% 0; transform: rotateX(90deg);
  background-image: linear-gradient(0deg, var(--blue) 50%, transparent 50%); background-size: 2px 24px; animation: flow 1.4s linear infinite; opacity: .75; }
.wire.y { background-image: linear-gradient(0deg, var(--yel) 50%, transparent 50%); }
.leader { position: absolute; left: calc(var(--s) * var(--x)); top: calc(var(--s) * var(--y)); width: 1px; height: calc(var(--s) * var(--hh)); background: var(--ink); opacity: .5;
  transform-origin: 50% 0; transform: translateZ(calc(var(--s) * var(--z0))) rotateX(90deg); }
.ring3 { position: absolute; left: 50%; top: 50%; width: calc(var(--s) * .34); height: calc(var(--s) * .34); margin: calc(var(--s) * -.17) 0 0 calc(var(--s) * -.17); border: 3px solid var(--blue); transform-style: preserve-3d; }
.ring3::before { content: ""; position: absolute; inset: 18%; background: var(--navy); }
.ring3.has::after { content: ""; position: absolute; right: -9px; top: -9px; width: 14px; height: 14px; border-radius: 50%; background: var(--yel); animation: ping 1.8s ease-out infinite; }
.bb { position: absolute; left: calc(var(--s) * var(--x)); top: calc(var(--s) * var(--y)); width: 0; height: 0; transform-style: preserve-3d; }
.bb > span {
  position: absolute; left: 0; bottom: 0; white-space: nowrap; transform-origin: 0 100%;
  transform: translate3d(0, 0, calc(var(--s) * var(--z, 0))) rotateZ(calc(40deg - var(--mx, 0) * 9deg)) rotateX(calc(-60deg + var(--my, 0) * 7deg));
  background: var(--bg); border: 1px solid var(--line); border-left: 3px solid var(--blue); padding: .22rem .55rem; font: 600 .66rem var(--sans); letter-spacing: .04em; color: var(--ink);
  box-shadow: 0 6px 16px rgba(11,27,77,.12);
}
.bb > span b { display: block; font: 700 .86rem var(--disp); letter-spacing: -.01em; }
.bb.o > span { border-left-color: var(--org); } .bb.y > span { border-left-color: var(--yel); }
.hm-section { padding: clamp(3.5rem, 9vw, 7rem) 0 0; }
.hm-kick { font-size: .7rem; letter-spacing: .22em; text-transform: uppercase; color: var(--blue); font-weight: 700; display: flex; align-items: center; gap: .6rem; margin-bottom: 1rem; }
.hm-kick::before { content: ""; width: 28px; height: 2px; background: var(--org); }
.hm-section h2 { font-size: clamp(2rem, 4.4vw, 3.6rem) !important; line-height: 1.02 !important; letter-spacing: -.04em !important; margin: 0 0 1.2rem !important; padding: 0 !important; max-width: 40rem; }
.hm-section p.lead { font-size: 1.1rem; line-height: 1.65; color: var(--mute); max-width: 36rem; margin: 0; }
.hm-problem { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: clamp(1.5rem, 5vw, 5rem); align-items: start; }
.hm-list { border-top: 2px solid var(--ink); }
.hm-list div { display: grid; grid-template-columns: 3rem 1fr; gap: 1rem; padding: 1.1rem 0; border-bottom: 1px solid var(--line); }
.hm-list b { font: 700 .8rem var(--sans); color: var(--org); letter-spacing: .1em; padding-top: .2rem; }
.hm-list span { color: var(--ink); line-height: 1.5; font-size: 1.02rem; }
.hm-steps { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0; margin-top: 2.4rem; position: relative; }
.hm-steps::before { content: ""; position: absolute; left: 0; right: 0; top: 1.45rem; height: 2px; background: var(--line); }
.hm-step { position: relative; padding: 0 1.4rem 0 0; }
.hm-step i { display: grid; place-items: center; width: 2.9rem; height: 2.9rem; background: var(--bg); border: 2px solid var(--blue); color: var(--blue); font: 800 1rem var(--disp); font-style: normal; margin-bottom: 1.1rem; position: relative; z-index: 1; transition: background .3s, color .3s; }
.hm-step:hover i { background: var(--blue); color: #fff; }
.hm-step.act i { border-color: var(--org); color: var(--org); } .hm-step.act:hover i { background: var(--org); color: #fff; }
.hm-step h3 { font-size: 1.2rem !important; margin: 0 0 .4rem !important; padding: 0 !important; letter-spacing: -.02em !important; }
.hm-step p { margin: 0; color: var(--mute); line-height: 1.55; font-size: .94rem; }
.hm-tools { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 1px; background: var(--line); border: 1px solid var(--line); margin-top: 2.4rem; }
.hm-tool { background: var(--bg); padding: 1.2rem 1.3rem; transition: background .3s; }
.hm-tool:hover { background: var(--surf); }
.hm-tool code { display: block; font: 600 .74rem ui-monospace, "SF Mono", Menlo, monospace; color: var(--blue); margin-bottom: .5rem; background: none; padding: 0; }
.hm-tool span { color: var(--mute); font-size: .92rem; line-height: 1.5; }
.hm-tool.act code { color: var(--org); }
.hm-data { display: grid; grid-template-columns: minmax(0, .9fr) minmax(0, 1.4fr); gap: clamp(1.5rem, 4vw, 4rem); align-items: center; }
.hm-chart { background: var(--surf); border: 1px solid var(--line); padding: clamp(1rem, 2.4vw, 2rem); }
.hm-chart svg { width: 100%; height: auto; display: block; overflow: visible; }
.hm-chart .cap { font-size: .68rem; letter-spacing: .16em; text-transform: uppercase; color: var(--mute); font-weight: 700; margin: 0 0 .8rem; }
.hm-chart text { font-family: var(--sans); fill: var(--ink); }
.hm-staff { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: clamp(1.5rem, 5vw, 5rem); align-items: center; background: var(--navy); color: #fff; padding: clamp(2rem, 5vw, 4.5rem); margin-top: clamp(3.5rem, 9vw, 7rem); }
.hm-staff h2 { color: #fff !important; margin: 0 0 1rem !important; }
.hm-staff p { color: #C7D3F5; font-size: 1.08rem; line-height: 1.65; margin: 0; max-width: 32rem; }
.hm-staff .big { font: 800 clamp(4rem, 10vw, 8rem)/.9 var(--disp); letter-spacing: -.05em; color: var(--yel); }
.hm-staff .big small { display: block; font: 600 .74rem var(--sans); letter-spacing: .2em; text-transform: uppercase; color: #C7D3F5; margin-top: 1rem; }
.hm-finale { padding: clamp(3rem, 8vw, 6rem) 0 .5rem; }
.hm-finale h2 { font-size: clamp(2.6rem, 6.4vw, 5.4rem) !important; line-height: .98 !important; letter-spacing: -.045em !important; margin: 0 0 1rem !important; padding: 0 !important; }
.hm-finale h2 span { color: var(--blue); }
.hm-foot { color: var(--mute); font-size: .8rem; line-height: 1.8; padding: 1.6rem 0 0; margin-top: 3rem; border-top: 1px solid var(--line); }
.stApp [data-testid="stButton"] { display: flex; justify-content: flex-start; margin-top: 1.5rem; }
.stApp [data-testid="stHorizontalBlock"]:has(.hm-nav) [data-testid="stButton"] { justify-content: flex-end; margin-top: 0; }
.stApp [data-testid="stHorizontalBlock"]:has(.hm-nav) { align-items: center; }
.stApp .stButton > button {
  position: relative; overflow: hidden; isolation: isolate; border-radius: 4px; background: var(--blue); border: 1px solid var(--blue);
  padding: .95rem 1.9rem; min-height: 3.1rem; transition: box-shadow .4s, transform .25s;
}
.stApp .stButton > button::before {
  content: ""; position: absolute; inset: 0; z-index: -1; background: var(--navy); transform: translateX(-102%); transition: transform .5s cubic-bezier(.2,.8,.2,1);
}
.stApp .stButton > button::after {
  content: ""; position: absolute; top: 0; bottom: 0; left: -60%; width: 30%; z-index: 1; pointer-events: none; transform: skewX(-20deg);
  background: linear-gradient(100deg, transparent, rgba(245,183,0,.55), transparent); transition: left .8s cubic-bezier(.2,.8,.2,1);
}
.stApp .stButton > button p { display: inline-flex; align-items: center; gap: .9rem; margin: 0; color: #fff !important; font: 700 .86rem var(--sans) !important; letter-spacing: .06em; }
.stApp .stButton > button p::after {
  content: ""; display: inline-block; width: 1.7rem; height: .65rem; background: currentColor; flex: none; animation: nudge 4.4s ease-in-out 1.6s infinite;
  clip-path: polygon(0 44%, 88% 44%, 68% 0, 76% 0, 100% 50%, 76% 100%, 68% 100%, 88% 56%, 0 56%);
  transition: transform .45s cubic-bezier(.2,.8,.2,1), width .45s cubic-bezier(.2,.8,.2,1), filter .45s;
}
.stApp .stButton > button:hover, .stApp .stButton > button:focus-visible, .stApp .stButton > button:active { box-shadow: 0 10px 28px rgba(31,79,255,.35); border-color: var(--navy); }
.stApp .stButton > button:hover::before, .stApp .stButton > button:focus-visible::before, .stApp .stButton > button:active::before { transform: none; }
.stApp .stButton > button:hover::after, .stApp .stButton > button:focus-visible::after { left: 130%; }
.stApp .stButton > button:hover p::after, .stApp .stButton > button:focus-visible p::after, .stApp .stButton > button:active p::after {
  transform: translateX(.7rem); width: 2.4rem; animation: none; filter: drop-shadow(-.9rem 0 0 rgba(245,183,0,.9));
}
.stApp [data-testid="stHorizontalBlock"]:has(.hm-nav) .stButton > button { background: transparent; border: 1px solid var(--line); box-sizing: border-box; height: 2.5rem !important; min-height: 2.5rem !important; padding: 0 1rem; border-radius: 4px; }
.stApp [data-testid="stHorizontalBlock"]:has(.hm-nav) .stButton > button p { color: var(--ink) !important; font: 700 .78rem/1 var(--sans) !important; letter-spacing: .08em; text-transform: uppercase; margin: 0; }
.stApp [data-testid="stHorizontalBlock"]:has(.hm-nav) .stButton > button p::after { display: none; }
.stApp [data-testid="stHorizontalBlock"]:has(.hm-nav) .stButton > button:hover p { color: #fff !important; }
@media (max-width: 900px) {
  .cp { --s: min(78vw, 360px); margin-left: 0; height: calc(var(--s) * 1.22); }
  .hm-problem, .hm-data, .hm-staff { grid-template-columns: 1fr; }
  .hm-steps { grid-template-columns: 1fr; gap: 1.6rem; } .hm-steps::before { display: none; }
}
@supports (animation-timeline: scroll()) {
  .hm-progress { animation: grow linear both; animation-timeline: --pg; }
  .hm-reveal { animation: reveal linear both; animation-timeline: view(); animation-range: entry 5% entry 50%; }
}
</style>
"""

DASH_CSS = """
<style>
[data-testid="stSidebar"] { padding-top: .4rem; transition: transform .45s cubic-bezier(.2,.8,.2,1), width .45s cubic-bezier(.2,.8,.2,1), margin .45s cubic-bezier(.2,.8,.2,1); box-shadow: 8px 0 30px rgba(11,27,77,.06); }
[data-testid="stSidebarCollapsedControl"] button, [data-testid="stExpandSidebarButton"], [data-testid="collapsedControl"] button, [data-testid="stSidebarCollapseButton"] button {
  position: relative; width: 2.5rem; height: 2.5rem; min-height: 0; padding: 0; overflow: hidden; border-radius: 4px;
  background: var(--blue) !important; border: 1px solid var(--blue) !important; color: transparent !important; font-size: 0 !important;
  box-shadow: 0 6px 16px rgba(31,79,255,.28); transition: background .3s, box-shadow .3s, transform .3s;
}
[data-testid="stSidebarCollapsedControl"] button > *, [data-testid="stExpandSidebarButton"] > *, [data-testid="collapsedControl"] button > *, [data-testid="stSidebarCollapseButton"] button > * { display: none !important; }
[data-testid="stSidebarCollapsedControl"] button::after, [data-testid="stExpandSidebarButton"]::after, [data-testid="collapsedControl"] button::after, [data-testid="stSidebarCollapseButton"] button::after {
  content: ""; position: absolute; left: 50%; top: 50%; width: 1.3rem; height: .55rem; margin: -.275rem 0 0 -.65rem; background: #fff;
  clip-path: polygon(0 44%, 88% 44%, 68% 0, 76% 0, 100% 50%, 76% 100%, 68% 100%, 88% 56%, 0 56%);
  transition: transform .4s cubic-bezier(.2,.8,.2,1);
}
[data-testid="stSidebarCollapseButton"] button::after { transform: rotate(180deg); }
[data-testid="stSidebarCollapsedControl"] button:hover, [data-testid="stExpandSidebarButton"]:hover, [data-testid="collapsedControl"] button:hover, [data-testid="stSidebarCollapseButton"] button:hover { background: var(--navy) !important; box-shadow: 0 10px 24px rgba(31,79,255,.4); }
[data-testid="stSidebarCollapsedControl"] button:hover::after, [data-testid="stExpandSidebarButton"]:hover::after, [data-testid="collapsedControl"] button:hover::after { transform: translateX(.25rem); }
[data-testid="stSidebarCollapseButton"] button:hover::after { transform: rotate(180deg) translateX(.25rem); }
[data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"] { z-index: 999; }
@keyframes navin { from { opacity: 0; transform: translateX(-18px); } to { opacity: 1; transform: none; } }
@keyframes bar { from { transform: scaleY(0); } to { transform: scaleY(1); } }
[data-testid="stSidebar"] [data-testid="stElementContainer"] { animation: navin .55s cubic-bezier(.2,.8,.2,1) both; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(1) { animation-delay: 35ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(2) { animation-delay: 70ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(3) { animation-delay: 105ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(4) { animation-delay: 140ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(5) { animation-delay: 175ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(6) { animation-delay: 210ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(7) { animation-delay: 245ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(8) { animation-delay: 280ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(9) { animation-delay: 315ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(10) { animation-delay: 350ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(11) { animation-delay: 385ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(12) { animation-delay: 420ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(13) { animation-delay: 455ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(14) { animation-delay: 490ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(15) { animation-delay: 525ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(16) { animation-delay: 560ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(17) { animation-delay: 595ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(18) { animation-delay: 630ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(19) { animation-delay: 665ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(20) { animation-delay: 700ms; }
[data-testid="stSidebar"] [data-testid="stElementContainer"]:nth-child(21) { animation-delay: 735ms; }
.rd-brand { display: flex; align-items: center; gap: .7rem; margin: .2rem 0 .9rem; }
.rd-brand b { font: 700 1.05rem var(--disp); letter-spacing: -.01em; }
.rd-user { font-size: .8rem; color: var(--mute); margin-bottom: .4rem; padding-bottom: .8rem; border-bottom: 1px solid var(--line); overflow-wrap: anywhere; }
.rd-side-kicker { font-size: .64rem; letter-spacing: .22em; text-transform: uppercase; color: var(--mute); font-weight: 700; margin: 1.2rem 0 .3rem; }
[data-testid="stSidebar"] .stButton { margin: 0 0 .12rem; }
[data-testid="stSidebar"] .stButton > button {
  width: 100%; justify-content: flex-start; text-align: left; white-space: pre; min-height: 0; background: transparent !important;
  border: 0 !important; border-left: 3px solid transparent !important; border-radius: 0; padding: .5rem .8rem; transition: background .25s, border-color .25s;
}
[data-testid="stSidebar"] .stButton > button p { color: var(--mute) !important; text-align: left; font: 600 .9rem var(--sans); }
[data-testid="stSidebar"] .stButton > button:hover { background: var(--surf2) !important; border-left-color: var(--blue) !important; }
[data-testid="stSidebar"] .stButton > button p { transition: transform .35s cubic-bezier(.2,.8,.2,1), color .25s; }
[data-testid="stSidebar"] .stButton > button:hover p { transform: translateX(.45rem); }
[data-testid="stSidebar"] .stButton > button:active { transform: scale(.98); }
[data-testid="stSidebar"] .stButton > button:hover p { color: var(--ink) !important; }
[data-testid="stSidebar"] .stButton > button[kind="primary"], [data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] { background: var(--bg) !important; border-left-color: var(--blue) !important; }
[data-testid="stSidebar"] .stButton > button[kind="primary"] p, [data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] p { color: var(--blue) !important; }
.rd-head { margin: .2rem 0 1.6rem; padding-bottom: 1.1rem; border-bottom: 1px solid var(--line); }
.rd-kicker { font-size: .68rem; letter-spacing: .24em; text-transform: uppercase; color: var(--blue); font-weight: 700; display: flex; align-items: center; gap: .6rem; }
.rd-kicker::before { content: ""; width: 22px; height: 2px; background: var(--org); }
.rd-head h1.rd-title { font-size: clamp(2rem, 4.6vw, 3.4rem) !important; line-height: 1 !important; font-weight: 800 !important; letter-spacing: -.045em !important; margin: .5rem 0 .5rem !important; padding: 0 !important; overflow-wrap: anywhere; }
.rd-blurb { color: var(--mute); max-width: 46rem; font-size: 1rem; line-height: 1.55; }
.rd-band { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1px; margin: 0 0 1.8rem; background: var(--line); border: 1px solid var(--line); border-top: 3px solid var(--blue); }
.rd-tile { background: var(--bg); padding: 1rem 1.2rem .9rem; }
.rd-tile b { display: block; font: 800 clamp(1.6rem, 2.6vw, 2.3rem) var(--disp); letter-spacing: -.04em; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.rd-tile span { font-size: .66rem; letter-spacing: .16em; text-transform: uppercase; color: var(--mute); font-weight: 700; }
.rd-tile.hot b { color: var(--org); }
.rd-foot { color: var(--mute); font-size: .78rem; line-height: 1.7; margin-top: 3rem; padding-top: 1rem; border-top: 1px solid var(--line); }
.rd-risk { display: flex; align-items: center; gap: .7rem; padding: .5rem 0; border-bottom: 1px solid var(--line2); font-size: .94rem; }
.rd-risk .dot { width: 10px; height: 10px; flex: none; border-radius: 50%; background: var(--blue); }
.rd-risk .dot.High { background: var(--org); } .rd-risk .dot.Medium { background: var(--yel); }
.rd-risk em { margin-left: auto; font-style: normal; color: var(--mute); font-variant-numeric: tabular-nums; font-size: .84rem; }
.rd-tool { display: flex; align-items: center; gap: .6rem; margin: .1rem 0 .6rem; font-size: .7rem; letter-spacing: .12em; text-transform: uppercase; color: var(--mute); font-weight: 700; }
.rd-tool i { font-style: normal; padding: .12rem .5rem; background: var(--blue); color: #fff; letter-spacing: .14em; }
.rd-tool.act i { background: var(--org); }
.rd-analysis { margin: .7rem 0 .2rem; padding: .7rem .9rem; background: var(--bg); border: 1px solid var(--line); border-left: 3px solid var(--yel); }
.rd-an-h { font-size: .62rem; letter-spacing: .22em; text-transform: uppercase; font-weight: 700; color: var(--mute); margin-bottom: .3rem; }
.rd-analysis ul { margin: 0; padding-left: 1.1rem; } .rd-analysis li { font-size: .9rem; line-height: 1.5; margin: .15rem 0; }
.rd-handoff { margin: .4rem 0 .5rem; display: inline-block; padding: .25rem .7rem; border: 1px solid var(--org); color: var(--org); font-size: .68rem; letter-spacing: .16em; text-transform: uppercase; font-weight: 700; }
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 6px; border-color: var(--line); }
[data-testid="stMetric"] { border-left: 3px solid var(--blue); padding: .1rem 0 .1rem .9rem; }
[data-testid="stMetricLabel"] p { letter-spacing: .12em; text-transform: uppercase; font-size: .68rem; font-weight: 700; color: var(--mute); }
[data-testid="stMetricValue"] { font-family: var(--disp); font-weight: 800; letter-spacing: -.03em; }
[data-testid="stChatMessage"] { background: transparent; border: 0; border-left: 3px solid var(--line); border-radius: 0; padding: .35rem 0 .35rem 1rem; margin-bottom: .7rem; }
[data-testid="stChatMessageAvatarUser"], [data-testid="stChatMessageAvatarAssistant"] { display: none; }
[data-testid="stChatMessage"]::before { display: block; font-size: .62rem; letter-spacing: .22em; text-transform: uppercase; color: var(--mute); font-weight: 700; margin-bottom: .2rem; content: "You"; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) { border-left-color: var(--blue); background: var(--surf); }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"])::before { content: "Reade"; color: var(--blue); }
[data-testid="stSpinner"] svg, [data-testid="stSpinner"] i { display: none; }
[data-testid="stSpinner"] { display: flex; align-items: center; gap: .7rem; color: var(--blue); font-weight: 600; }
[data-testid="stSpinner"]::before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: var(--blue); flex: none; box-shadow: 12px 0 0 var(--blue), 24px 0 0 var(--blue); margin-right: 24px; animation: dots 1.2s ease-in-out infinite; }
.stTabs [data-baseweb="tab-list"] { gap: 1.6rem; border-bottom: 1px solid var(--line); flex-wrap: wrap; }
.stTabs [data-baseweb="tab"] { padding: .55rem 0; height: auto; }
.stTabs [data-baseweb="tab"] p { font: 600 .98rem var(--sans); color: var(--mute); }
.stTabs [aria-selected="true"] p { color: var(--blue); }
.stTabs [data-baseweb="tab-highlight"] { background: var(--blue); height: 3px; }
[data-testid="stMain"] .stButton > button, [data-testid="stFormSubmitButton"] > button, [data-testid="stDownloadButton"] > button {
  position: relative; overflow: hidden; isolation: isolate; border-radius: 4px; background: var(--bg); border: 1px solid var(--line); padding: .5rem 1.2rem; transition: border-color .3s, box-shadow .3s;
}
[data-testid="stMain"] .stButton > button p, [data-testid="stFormSubmitButton"] > button p, [data-testid="stDownloadButton"] > button p { font: 700 .8rem var(--sans); letter-spacing: .03em; color: var(--ink); transition: color .3s; }
[data-testid="stMain"] .stButton > button::before, [data-testid="stFormSubmitButton"] > button::before { content: ""; position: absolute; inset: 0; z-index: -1; transform: translateX(-102%); background: var(--blue); transition: transform .4s cubic-bezier(.2,.8,.2,1); }
[data-testid="stMain"] .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover { border-color: var(--blue); box-shadow: 0 6px 18px rgba(31,79,255,.22); }
[data-testid="stMain"] .stButton > button:hover::before, [data-testid="stFormSubmitButton"] > button:hover::before { transform: none; }
[data-testid="stMain"] .stButton > button:hover p, [data-testid="stFormSubmitButton"] > button:hover p { color: #fff; }
.st-key-open_chat { display: flex; justify-content: flex-end; }
.st-key-open_chat button { background: var(--blue) !important; border-color: var(--blue) !important; }
.st-key-open_chat button p { color: #fff !important; display: inline-flex; align-items: center; gap: .7rem; }
.st-key-open_chat button::before { background: var(--navy) !important; }
.st-key-open_chat button p::after { content: ""; width: 1.4rem; height: .55rem; background: currentColor; flex: none; transition: transform .45s cubic-bezier(.2,.8,.2,1);
  clip-path: polygon(0 44%, 88% 44%, 68% 0, 76% 0, 100% 50%, 76% 100%, 68% 100%, 88% 56%, 0 56%); }
.st-key-open_chat button:hover p::after { transform: translateX(.4rem); }
.rd-sec { display: flex; align-items: baseline; gap: .9rem; margin: 2.2rem 0 .9rem; padding-bottom: .5rem; border-bottom: 2px solid var(--ink); flex-wrap: wrap; }
.rd-sec h3 { margin: 0 !important; padding: 0 !important; font-size: 1.2rem !important; letter-spacing: -.02em !important; }
.rd-sec span { color: var(--mute); font-size: .84rem; }
.gg { margin: 0 0 1.1rem; }
.gg-top { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: .45rem; }
.gg-top b { font-size: .95rem; } .gg-top span { font: 700 .66rem var(--sans); letter-spacing: .14em; text-transform: uppercase; }
.gg.ok .gg-top span { color: var(--blue); } .gg.warn .gg-top span { color: #A87F00; } .gg.hot .gg-top span { color: var(--org); }
.gg-track { position: relative; height: 22px; background: var(--surf); border: 1px solid var(--line); }
.gg-track .z { position: absolute; top: 0; bottom: 0; }
.gg-track .z.ok { background: rgba(31,79,255,.08); } .gg-track .z.warn { background: rgba(245,183,0,.2); } .gg-track .z.hot { background: rgba(242,107,29,.16); }
.gg-fill { position: absolute; left: 0; top: 6px; bottom: 6px; background: var(--blue); transition: width .7s cubic-bezier(.2,.8,.2,1), background .4s; animation: gfill .9s cubic-bezier(.2,.8,.2,1) both; }
.gg.warn .gg-fill { background: var(--yel); } .gg.hot .gg-fill { background: var(--org); }
@keyframes gfill { from { width: 0; } }
.gg-limit { position: absolute; top: -5px; bottom: -5px; width: 2px; background: var(--ink); transform: translateX(-1px); }
.gg-limit u { position: absolute; top: 100%; left: 50%; transform: translateX(-50%); margin-top: 2px; font: 700 .6rem var(--sans); text-decoration: none; white-space: nowrap; color: var(--ink); }
.gg-before { position: absolute; top: -4px; width: 0; height: 0; border: 5px solid transparent; border-top-color: var(--mute); transform: translateX(-5px); }
.gg-nums { display: flex; flex-wrap: wrap; gap: .3rem 1.6rem; margin-top: 1.25rem; font-variant-numeric: tabular-nums; font-weight: 700; }
.gg-nums em { display: block; font: 700 .58rem var(--sans); letter-spacing: .16em; text-transform: uppercase; color: var(--mute); font-style: normal; }
.gg-nums .sub { margin-left: auto; color: var(--mute); font: 500 .78rem var(--sans); align-self: end; }
.ut { margin: .2rem 0 1rem; }
.ut-top b { font: 800 clamp(2.2rem, 4vw, 3.2rem) var(--disp); letter-spacing: -.04em; } .ut-top span { margin-left: .5rem; color: var(--mute); font-size: .8rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 700; }
.ut-track { position: relative; height: 16px; background: var(--surf2); margin: .6rem 0 1.4rem; }
.ut-fill { position: absolute; left: 0; top: 0; bottom: 0; background: var(--blue); animation: gfill .9s cubic-bezier(.2,.8,.2,1) both; transition: width .7s; }
.ut.warn .ut-fill { background: var(--yel); } .ut.hot .ut-fill { background: var(--org); }
.ut-mark { position: absolute; top: -4px; bottom: -4px; width: 1px; background: var(--ink); }
.ut-mark u { position: absolute; top: 100%; left: 50%; transform: translateX(-50%); font: 600 .6rem var(--sans); text-decoration: none; margin-top: 1px; color: var(--mute); }
.ut-nums { display: flex; gap: 2rem; font-weight: 700; } .ut-nums em { display: block; font: 700 .58rem var(--sans); letter-spacing: .16em; text-transform: uppercase; color: var(--mute); font-style: normal; }
.chip { display: inline-block; padding: .22rem .6rem; margin: 0 .35rem .35rem 0; font: 700 .72rem var(--sans); letter-spacing: .04em; border: 1px solid var(--line); }
.chip.ok { border-color: var(--blue); color: var(--blue); } .chip.warn { border-color: var(--yel); color: #7A5C00; background: rgba(245,183,0,.14); } .chip.hot { border-color: var(--org); color: var(--org); background: rgba(242,107,29,.1); }
.rd-label { display: inline-block; margin: .45rem 0 .2rem; padding: .18rem .6rem; font: 700 .62rem var(--sans); letter-spacing: .16em; text-transform: uppercase; }
.rd-label.ok { background: var(--blue); color: #fff; } .rd-label.warn { background: var(--yel); color: #1B1500; } .rd-label.hot { background: var(--org); color: #fff; }
.au-list { border-left: 2px solid var(--line); margin: .4rem 0 1rem .5rem; }
.au { position: relative; padding: 0 0 1.1rem 1.4rem; }
.au i { position: absolute; left: -7px; top: .2rem; width: 12px; height: 12px; background: var(--bg); border: 3px solid var(--blue); }
.au.warn i { border-color: var(--yel); } .au.hot i { border-color: var(--org); }
.au b { display: block; font-size: .95rem; } .au span { color: var(--mute); font-size: .82rem; } .au p { margin: .25rem 0 0; font-size: .9rem; }
.hm-head { font: 700 .62rem var(--sans); letter-spacing: .16em; text-transform: uppercase; color: var(--mute); padding: .2rem 0; }
.hm-legend { display: flex; flex-wrap: wrap; gap: .4rem 1.2rem; margin: .8rem 0 0; font-size: .82rem; color: var(--mute); }
.hm-legend i { display: inline-block; width: 12px; height: 12px; margin-right: .4rem; vertical-align: -1px; }
[data-testid="stHorizontalBlock"]:has([class*="st-key-hm_"]) { flex-wrap: nowrap !important; gap: .35rem !important; }
[data-testid="stHorizontalBlock"]:has([class*="st-key-hm_"]) > div { min-width: 0 !important; flex: 1 1 0 !important; }
[class*="st-key-hm_"] .stButton { margin: 0 !important; }
[class*="st-key-hm_"] button { width: 100%; min-height: 2.5rem; padding: .15rem .3rem; border-radius: 3px; overflow: hidden; transition: transform .2s, outline-color .2s; }
[class*="st-key-hm_"] button::before { display: none !important; }
[class*="st-key-hm_"] button p { font: 700 .74rem var(--sans) !important; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
[class*="st-key-hm_"] button:hover { outline: 2px solid var(--ink); outline-offset: -2px; transform: translateY(-1px); box-shadow: none !important; }
@media (max-width: 640px) { [class*="st-key-hm_"] button p { font-size: .62rem !important; } .gg-nums .sub { margin-left: 0; } }
</style>
"""

CURSOR_JS = r"""
(function () {
  var d = window.parent.document;
  var fn = function () {
    var w = window, doc = document;
    if (w.__readeDrawerStop) { w.__readeDrawerStop(); }
    var closeDrawer = function () {
      var x = doc.querySelector('details.rd-drawer');
      if (x) { x.removeAttribute('open'); }
    };
    var press = function (label, isPage) {
      var buttons = doc.querySelectorAll('[data-testid="stSidebar"] button');
      for (var i = 0; i < buttons.length; i++) {
        var text = buttons[i].textContent.trim();
        if (isPage) { text = text.replace(/^\d+\s+/, ''); }
        if (text === label) { buttons[i].click(); return true; }
      }
      return false;
    };
    var onTheme = function (e) {
      var t = e.target.closest && e.target.closest('a.rd-theme');
      if (t) {
        e.preventDefault();
        if (t.getAttribute('data-click')) { press(t.getAttribute('data-click'), false); }
        else { w.location.search = t.getAttribute('href'); }
        return;
      }
      var n = e.target.closest && e.target.closest('a[data-nav]');
      if (n) { e.preventDefault(); press(n.getAttribute('data-nav'), true); return; }
      var c = e.target.closest && e.target.closest('a[data-click]');
      if (c) { e.preventDefault(); press(c.getAttribute('data-click'), false); }
    };
    doc.addEventListener('click', onTheme);
    var onDrawerClick = function (e) {
      if (e.target.closest && (e.target.closest('.dr-in a') || e.target.closest('.dr-scrim'))) { closeDrawer(); }
    };
    var onKey = function (e) { if (e.key === 'Escape') { closeDrawer(); } };
    doc.addEventListener('click', onDrawerClick);
    doc.addEventListener('keydown', onKey);
    w.__readeDrawerStop = function () {
      doc.removeEventListener('click', onDrawerClick);
      doc.removeEventListener('click', onTheme);
      doc.removeEventListener('keydown', onKey);
    };
    if (w.__readeCpStop) { w.__readeCpStop(); }
    if (w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches) { return; }
    var tx = 0, ty = 0, cx = 0, cy = 0, raf = 0, alive = true;
    function point(x, y) {
      var h = doc.querySelector('.cp');
      if (!h) { return; }
      var r = h.getBoundingClientRect();
      tx = Math.max(-1, Math.min(1, ((x - r.left) / r.width - 0.5) * 2));
      ty = Math.max(-1, Math.min(1, ((y - r.top) / r.height - 0.5) * 2));
    }
    function onMouse(e) { point(e.clientX, e.clientY); }
    function onTouch(e) { if (e.touches && e.touches[0]) { point(e.touches[0].clientX, e.touches[0].clientY); } }
    function loop() {
      if (!alive) { return; }
      cx += (tx - cx) * 0.06;
      cy += (ty - cy) * 0.06;
      var h = doc.querySelector('.cp');
      if (h) {
        h.style.setProperty('--mx', cx.toFixed(4));
        h.style.setProperty('--my', cy.toFixed(4));
      }
      raf = w.requestAnimationFrame(loop);
    }
    doc.addEventListener('mousemove', onMouse, { passive: true });
    doc.addEventListener('touchmove', onTouch, { passive: true });
    w.__readeCpStop = function () {
      alive = false;
      doc.removeEventListener('mousemove', onMouse);
      doc.removeEventListener('touchmove', onTouch);
      w.cancelAnimationFrame(raf);
    };
    loop();
  };
  var s = d.createElement('script');
  s.textContent = '(' + fn.toString() + ')();';
  d.head.appendChild(s);
  d.head.removeChild(s);
})();
"""


def _h(text):
    """Make text safe for HTML. A $ becomes an entity so Streamlit does not read it as math."""
    return html.escape(str(text)).replace("$", "&#36;")


def money_short(amount):
    """Format a dollar amount in millions."""
    return f"${amount / 1_000_000:,.1f}M"


def apply_home_style(dark):
    """Add the public homepage styling. dark switches the whole app to the dark theme."""
    marker = '<div class="rd-dark"></div>' if dark else ""
    st.markdown(BASE_CSS + DRAWER_CSS + HOME_CSS + marker, unsafe_allow_html=True)


def apply_dash_style(dark):
    """Add the dashboard styling. dark switches the whole app to the dark theme."""
    marker = '<div class="rd-dark"></div>' if dark else ""
    st.markdown(BASE_CSS + DRAWER_CSS + DASH_CSS + marker, unsafe_allow_html=True)


def activate_cursor():
    """Let the centerpiece follow the cursor. Without this it still moves on its own."""
    try:
        import streamlit.components.v1 as components

        components.html("<script>" + CURSOR_JS + "</script>", height=0)
    except (ImportError, AttributeError, RuntimeError):
        return False
    return True


def nav_html(dark=False):
    """Return the brand, the light and dark switch and the layered drawer menu."""
    links = [
        ("01", "Problem", "#problem"),
        ("02", "How it works", "#how"),
        ("03", "The book", "#data"),
        ("04", "Ask the book", "#ask"),
    ]
    items = "".join(
        f'<a href="{h}"><b>{n}</b><span>{t}</span></a>' for n, t, h in links
    )
    return (
        '<div class="hm-progress" aria-hidden="true"></div>'
        '<div class="hm-nav"><div class="hm-left"><span class="hm-mark">R</span>'
        '<span class="hm-brand">Reade Intelligence</span></div>'
        f'<div class="hm-right"><a class="rd-theme" href="?theme={"light" if dark else "dark"}" target="_self">'
        f"{'Light' if dark else 'Dark'}</a>"
        '<details class="rd-drawer"><summary><span class="bars"></span>'
        '<span class="mo">Menu</span><span class="mc">Close</span></summary>'
        '<div class="dr-scrim"></div>'
        '<div class="dr-layer dr-l3"></div><div class="dr-layer dr-l2"></div>'
        f'<div class="dr-layer dr-l1"><div class="dr-in">{items}'
        '<div class="dr-note">Reade Intelligence. Sample data only.</div></div></div>'
        "</details></div></div>"
    )


def dash_nav_html(name, role, current, groups, dark):
    """Return the top bar and layered drawer menu for the signed-in pages."""
    parts = []
    number = 0
    for group, members in groups:
        parts.append(f'<div class="dr-head">{_h(group)}</div>')
        for page in members:
            number += 1
            cur = " cur" if page == current else ""
            parts.append(
                f'<a class="{cur.strip()}" href="#" data-nav="{_h(page)}">'
                f"<b>{number:02d}</b><span>{_h(page)}</span></a>"
            )
    parts.append('<div class="dr-head">Account</div>')
    parts.append(
        f'<a href="#" data-click="{"Light" if dark else "Dark"}"><b>VIEW</b>'
        f"<span>{'Light' if dark else 'Dark'} mode</span></a>"
    )
    parts.append(
        '<a href="#" data-click="Sign out"><b>EXIT</b><span>Sign out</span></a>'
    )
    note = f'<div class="dr-note">Signed in as {_h(name)} · {_h(role)}</div>'
    return (
        '<div class="hm-nav"><div class="hm-left"><span class="hm-mark">R</span>'
        '<span class="hm-brand">Reade Intelligence</span>'
        f'<span class="hm-crumb">/ {_h(current)}</span></div>'
        '<div class="hm-right"><details class="rd-drawer tall fixed"><summary>'
        '<span class="bars"></span><span class="mo">Menu</span><span class="mc">Close</span>'
        '</summary><div class="dr-scrim"></div>'
        '<div class="dr-layer dr-l3"></div><div class="dr-layer dr-l2"></div>'
        f'<div class="dr-layer dr-l1"><div class="dr-in compact">{"".join(parts)}{note}</div></div>'
        "</details></div></div>"
    )


def hero_copy_html():
    """Return the headline and the short explanation."""
    return (
        '<div class="hm-copy">'
        '<div class="hm-eyebrow">Private credit operations</div>'
        '<h1 class="hm-h1"><em>Reade</em> between<br>the lines<br>of credit.</h1>'
        '<div class="hm-lede">Reade reads your book so you can read the risk: every facility, '
        "covenant and deadline, with the math shown.</div></div>"
    )


def hero_link_html():
    """Return the secondary action next to the main button."""
    return '<a class="hm-sub" href="#how">How it works<span class="ar"></span></a>'


def _cuboid(x, y, w, h, kind, warn=False):
    """Return one 3D bar. Sizes are shares of the plate."""
    cls = f"cb {kind}" + (" warn" if warn else "")
    return (
        f'<div class="{cls}" style="--x:{x:.3f};--y:{y:.3f};--w:{w:.3f};--h:{h:.3f}">'
        "<i class='t'></i><i class='f'></i><i class='b'></i><i class='r'></i><i class='l'></i></div>"
    )


def _label(x, y, z, title, text, tone=""):
    """Return a label that always faces the viewer."""
    return (
        f'<div class="bb {tone}" style="--x:{x:.3f};--y:{y:.3f};--z:{z:.3f}">'
        f"<span><b>{_h(title)}</b>{_h(text)}</span></div>"
    )


def _leader(x, y, z0, hh):
    """Return a thin line from a bar up to its label."""
    return f'<div class="leader" style="--x:{x:.3f};--y:{y:.3f};--z0:{z0:.3f};--hh:{hh:.3f}"></div>'


def centerpiece_html(rows, covenants, waiting):
    """Return the 3D data scene. Rows, covenants and waiting come from the database."""
    biggest = max((r["commitment_amount"] for r in rows), default=1) or 1
    bars = []
    bar_labels = []
    xs = [0.16, 0.45, 0.72]
    for index, row in enumerate(rows[:3]):
        x, y, w = xs[index], 0.34, 0.15
        share = row["commitment_amount"] / biggest
        h = 0.07 + 0.15 * share
        drawn = (
            row["outstanding_balance"] / row["commitment_amount"]
            if row["commitment_amount"]
            else 0
        )
        bars.append(_cuboid(x, y, w, h, "out"))
        bars.append(_cuboid(x + 0.015, y + 0.015, w - 0.03, h * drawn, "in"))
        top = 0.40
        bars.append(_leader(x + w / 2, y + w / 2, h, top - h))
        bar_labels.append(
            _label(
                x + w / 2,
                y + w / 2,
                top,
                row["facility_id"],
                f" {money_short(row['commitment_amount'])} · {drawn:.0%} drawn",
            )
        )
    headroom = []
    flags = []
    for index, (name, pct, breach) in enumerate(covenants[:3]):
        top = 0.24 + index * 0.2
        span = min(abs(pct), 0.6) * 1.1 + 0.05
        left = 0.5 if not breach else 0.5 - span
        headroom.append(
            f'<div class="hb-track" style="top:calc(var(--s) * {top:.3f})"></div>'
        )
        headroom.append(
            f'<div class="hb{" neg" if breach else ""}" style="--x:{left:.3f};--y:{top:.3f};--w:{span:.3f}"></div>'
        )
        if breach:
            flags.append(_label(left, top, 0.05, name, " covenant breach", "o"))
    seal_class = "ring3 has" if waiting else "ring3"
    note = f"{waiting} awaiting staff" if waiting else "Staff approval"
    return (
        '<div class="cp" aria-hidden="true"><div class="cp-stage">'
        '<div class="ground"></div>'
        '<div class="plate pl1"><div class="scan"></div>'
        + "".join(headroom)
        + "".join(flags)
        + "</div>"
        '<div class="plate pl2">' + "".join(bars) + "".join(bar_labels) + "</div>"
        f'<div class="plate pl3"><div class="{seal_class}"></div>'
        + _label(0.66, 0.72, 0.05, "Seal", f" {note}", "y")
        + "</div>"
        '<div class="wire" style="--x:.06;--y:.06"></div><div class="wire y" style="--x:.94;--y:.06"></div>'
        '<div class="wire" style="--x:.06;--y:.94"></div><div class="wire y" style="--x:.94;--y:.94"></div>'
        "</div></div>"
    )


def problem_html():
    """Return the business problem section."""
    items = [
        (
            "01",
            "Facilities, covenant tests and reporting dates sit in different places, so a question takes a search.",
        ),
        (
            "02",
            "A covenant that is close to its limit looks the same as one that is far from it until someone calculates the headroom.",
        ),
        (
            "03",
            "A requested change needs a record and a person's approval, not a verbal yes.",
        ),
    ]
    rows = "".join(f"<div><b>{n}</b><span>{_h(t)}</span></div>" for n, t in items)
    return (
        '<div class="hm-section hm-reveal" id="problem"><div class="hm-problem"><div>'
        '<div class="hm-kick">The problem</div>'
        "<h2>The book is only useful if you can read it quickly.</h2>"
        '<p class="lead">Reade puts borrowers, facilities, covenant tests and '
        "change requests in one record, and answers from it.</p></div>"
        f'<div class="hm-list">{rows}</div></div></div>'
    )


def how_html():
    """Return the workflow and the real tool list."""
    steps = [
        (
            "1",
            "Ask",
            "An analyst asks Reade about a facility, a covenant or a reporting date.",
            "",
        ),
        (
            "2",
            "Look up",
            "Reade runs a tool against the database. It answers from the result, not from memory.",
            "",
        ),
        (
            "3",
            "Request",
            "If the analyst wants a date changed, Reade files a request. Nothing changes yet.",
            " act",
        ),
        (
            "4",
            "Approve",
            "A staff member approves or rejects it on the Staff page. Only then does the date change.",
            " act",
        ),
    ]
    step_html = "".join(
        f'<div class="hm-step{a}"><i>{n}</i><h3>{_h(t)}</h3><p>{_h(b)}</p></div>'
        for n, t, b, a in steps
    )
    tools = [
        ("look_up_facility", "Pulls a facility and its borrower.", ""),
        ("check_covenant_status", "Reads the latest recorded covenant test.", ""),
        ("list_reporting_deadlines", "Lists reports due in the next N days.", ""),
        (
            "request_reporting_date_update",
            "Files a date change for staff to review.",
            " act",
        ),
        ("check_request", "Reports what staff decided on a request.", ""),
    ]
    tool_html = "".join(
        f'<div class="hm-tool{a}"><code>{_h(n.replace("_", " ").capitalize())}</code><span>{_h(t)}</span></div>'
        for n, t, a in tools
    )
    return (
        '<div class="hm-section hm-reveal" id="how"><div class="hm-kick">How it works</div>'
        "<h2>Four steps from a question to a recorded decision.</h2>"
        f'<div class="hm-steps">{step_html}</div><div class="hm-tools">{tool_html}</div></div>'
    )


def data_html(rows, covenants):
    """Return a chart drawn from the real database."""
    biggest = max((r["commitment_amount"] for r in rows), default=1) or 1
    bars = []
    for index, row in enumerate(rows[:6]):
        x = 20 + index * 90
        full = 150 * row["commitment_amount"] / biggest
        drawn = full * (
            row["outstanding_balance"] / row["commitment_amount"]
            if row["commitment_amount"]
            else 0
        )
        bars.append(
            f'<rect x="{x}" y="{170 - full:.1f}" width="56" height="{full:.1f}" fill="none" stroke="#1F4FFF" stroke-width="1.5"/>'
            f'<rect x="{x}" y="{170 - drawn:.1f}" width="56" height="{drawn:.1f}" fill="#1F4FFF"/>'
            f'<text x="{x + 28}" y="190" text-anchor="middle" font-size="11" font-weight="700">{_h(row["facility_id"])}</text>'
            f'<text x="{x + 28}" y="{166 - full:.1f}" text-anchor="middle" font-size="11">{_h(money_short(row["commitment_amount"]))}</text>'
        )
    lines = []
    for index, (name, pct, breach) in enumerate(covenants[:6]):
        y = 28 + index * 34
        width = min(abs(pct), 0.5) * 360
        x = 290 + (-width if breach else 0)
        colour = "#F26B1D" if breach else "#1F4FFF"
        lines.append(
            f'<rect x="{x:.1f}" y="{y}" width="{width:.1f}" height="14" fill="{colour}"/>'
            f'<text x="20" y="{y + 11}" font-size="11" font-weight="700">{_h(name)}</text>'
            f'<text x="{x + width + 8 if not breach else x - 8:.1f}" y="{y + 11}" font-size="10" text-anchor="{"start" if not breach else "end"}">{pct:+.0%}</text>'
        )
    return (
        '<div class="hm-section hm-reveal" id="data"><div class="hm-data"><div>'
        '<div class="hm-kick">The book</div><h2>Every dollar, accounted for.</h2>'
        '<p class="lead">Hollow is what you have promised to lend. Solid is what has '
        "been borrowed. Orange is where a covenant has already cracked.</p></div>"
        '<div class="hm-chart"><div class="cap">Commitment and drawn balance</div>'
        f'<svg viewBox="0 0 560 205" role="img" aria-label="Commitment and drawn balance by facility">{"".join(bars)}</svg>'
        '<div class="cap" style="margin-top:1.4rem">Covenant headroom</div>'
        f'<svg viewBox="0 0 560 {40 + 34 * min(len(covenants), 6)}" role="img" aria-label="Covenant headroom">{"".join(lines)}'
        '<line x1="290" y1="14" x2="290" y2="100%" stroke="#566277" stroke-width="1" stroke-dasharray="3 3"/></svg>'
        "</div></div></div>"
    )


def staff_html():
    """Return the analysis section. It keeps its old name so app.py still works."""
    return (
        '<div class="hm-staff hm-reveal" id="ask"><div>'
        '<div class="hm-kick" style="color:#F5B700">Ask the book</div>'
        "<h2>Go ahead. Stress it.</h2>"
        "<p>Cut earnings by a fifth. Let a borrower draw every last dollar. Reade "
        "runs the scenario against the real book and hands back a table, not an "
        "opinion.</p></div>"
        '<div class="big">What if<small>the question every credit team asks</small></div></div>'
    )


def finale_html():
    """Return the closing call to action."""
    return (
        '<div class="hm-finale hm-reveal"><h2>Open the <span>book.</span></h2>'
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
    """Return a row of big numbers. Items are (label, value) or (label, value, hot)."""
    tiles = ""
    for item in items:
        label, value = item[0], item[1]
        hot = " hot" if len(item) > 2 and item[2] else ""
        tiles += f'<div class="rd-tile{hot}"><b>{_h(value)}</b><span>{_h(label)}</span></div>'
    return f'<div class="rd-band">{tiles}</div>'


def sidebar_brand(name, role):
    """Return the logo and who is signed in, for the sidebar."""
    return (
        '<div class="rd-brand"><span class="hm-mark">R</span><b>Reade Intelligence</b></div>'
        f'<div class="rd-user">{_h(name)} · {_h(role)}</div>'
    )


def dash_footer(email):
    """Return the business details for the bottom of every dashboard page."""
    return (
        '<div class="rd-foot">© 2026 Reade Intelligence · Student capstone project, '
        f"ISM3232 · Fictional sample data only · Contact: {_h(email)}</div>"
    )


def risk_row(facility_id, level, score):
    """Return one line of the risk ranking with a status dot."""
    return (
        f'<div class="rd-risk"><span class="dot {_h(level)}"></span><b>{_h(facility_id)}</b>'
        f"<span>{_h(level)}</span><em>{_h(score)} / 100</em></div>"
    )


def tool_note(tool_name):
    """Return a small line that shows which tool Reade used and whether it only read."""
    labels = {
        "look_up_facility": ("Information", "facility record"),
        "check_covenant_status": ("Information", "covenant test"),
        "list_reporting_deadlines": ("Information", "reporting dates"),
        "request_reporting_date_update": ("Action", "request filed, awaiting staff"),
        "check_request": ("Information", "request status"),
        "portfolio_analysis": ("Information", "portfolio analysis from the database"),
    }
    kind, text = labels.get(tool_name, ("Tool", str(tool_name)))
    act = " act" if kind == "Action" else ""
    return f'<div class="rd-tool{act}"><i>{_h(kind)}</i>{_h(text)}</div>'


def handoff_note():
    """Return the badge shown when Reade passes a conversation to a person."""
    return '<div class="rd-handoff">Handed to a person</div>'


def _room_state(room, breach):
    """Return hot for a breach, warn when under 15% of room is left, otherwise ok."""
    if breach:
        return "hot"
    return "warn" if room < 0.15 else "ok"


def gauge_html(label, actual, limit, minimum, sub="", before=None):
    """Return one horizontal covenant gauge. before marks where the value was earlier."""
    if minimum:
        breach = actual < limit
        room = (actual - limit) / limit if limit else 0.0
        used = limit / actual if actual else 9.99
        top = max(actual, limit, before or 0) * 1.5
        zones = [
            (0, limit, "hot"),
            (limit, limit * 1.15, "warn"),
            (limit * 1.15, top, "ok"),
        ]
        word = "Floor"
    else:
        breach = actual > limit
        room = (limit - actual) / limit if limit else 0.0
        used = actual / limit if limit else 9.99
        top = max(actual, limit, before or 0) * 1.35
        zones = [
            (0, limit * 0.85, "ok"),
            (limit * 0.85, limit, "warn"),
            (limit, top, "hot"),
        ]
        word = "Ceiling"
    top = top or 1.0

    def at(value):
        return min(max(value / top * 100, 0.0), 100.0)

    state = _room_state(room, breach)
    names = {"ok": "Healthy", "warn": "Approaching limit", "hot": "In breach"}
    bands = "".join(
        f'<i class="z {k}" style="left:{at(a):.2f}%;width:{at(b) - at(a):.2f}%"></i>'
        for a, b, k in zones
    )
    tick = ""
    if before is not None:
        tick = f'<i class="gg-before" style="left:{at(before):.2f}%" title="Before: {before:.2f}"></i>'
    short = "Room" if room >= 0 else "Short by"
    return (
        f'<div class="gg {state}"><div class="gg-top"><b>{_h(label)}</b>'
        f"<span>{names[state]}</span></div>"
        f'<div class="gg-track">{bands}<i class="gg-fill" style="width:{at(actual):.2f}%"></i>{tick}'
        f'<i class="gg-limit" style="left:{at(limit):.2f}%"><u>{word} {limit:.2f}</u></i></div>'
        f'<div class="gg-nums"><span><em>Actual</em>{actual:.2f}</span>'
        f"<span><em>{word}</em>{limit:.2f}</span>"
        f"<span><em>Limit used</em>{used:.0%}</span>"
        f"<span><em>{short}</em>{abs(room):.0%}</span>"
        f'<span class="sub">{_h(sub)}</span></div></div>'
    )


def util_html(used, drawn, undrawn):
    """Return a utilization bar with marks at 75% and 90%."""
    level = "hot" if used >= 0.9 else "warn" if used >= 0.75 else "ok"
    width = min(max(used, 0), 1) * 100
    return (
        f'<div class="ut {level}"><div class="ut-top"><b>{used:.0%}</b><span>drawn</span></div>'
        f'<div class="ut-track"><i class="ut-fill" style="width:{width:.1f}%"></i>'
        '<i class="ut-mark" style="left:75%"><u>75%</u></i><i class="ut-mark" style="left:90%"><u>90%</u></i></div>'
        f'<div class="ut-nums"><span><em>Outstanding</em>{_h(drawn)}</span>'
        f"<span><em>Undrawn</em>{_h(undrawn)}</span></div></div>"
    )


def chip_html(text, tone="ok"):
    """Return a small status chip. Tone is ok, warn or hot."""
    return f'<span class="chip {tone}">{_h(text)}</span>'


def section_head(title, note=""):
    """Return a section heading with an optional short note."""
    extra = f"<span>{_h(note)}</span>" if note else ""
    return f'<div class="rd-sec"><h3>{_h(title)}</h3>{extra}</div>'


def label_html(kind):
    """Return the label that says where an answer came from."""
    tone = {
        "From database": "ok",
        "Calculated": "warn",
        "Needs human review": "hot",
    }.get(kind, "ok")
    return f'<span class="rd-label {tone}">{_h(kind)}</span>'


def audit_html(events):
    """Return the audit timeline. Each event is a dict of real recorded activity."""
    if not events:
        return '<div class="rd-blurb">No activity has been recorded yet.</div>'
    tone = {"submitted": "warn", "approved": "ok", "rejected": "hot"}
    items = ""
    for item in events:
        note = f"<p>{_h(item['note'])}</p>" if item.get("note") else ""
        items += (
            f'<div class="au {tone.get(item["event"], "ok")}"><i></i><div>'
            f"<b>Request {_h(item['request_number'])} {_h(item['event'])}</b>"
            f"<span>{_h(item['facility'])} · {_h(item['actor'])} ({_h(item['role'])}) · {_h(item['at'])}</span>"
            f"{note}</div></div>"
        )
    return f'<div class="au-list">{items}</div>'
