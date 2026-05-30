#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Co kde je — generátor statické stránky z `data.txt`.

Formát řádku v data.txt:
    Název | Místo | Detail | Štítky(čárkami)
(Místo, Detail i Štítky jsou volitelné. # = poznámka.)

Použití:
    python3 co_kde.py                      # vypíše HTML na stdout
    python3 co_kde.py --out public/index.html
    python3 co_kde.py --data data.txt --out public/index.html
"""

import argparse
import html as _html
import os
import re
import sys
from datetime import datetime


def nacti(cesta):
    with open(cesta, encoding="utf-8") as f:
        text = f.read()
    polozky = []
    for radek in text.splitlines():
        r = radek.strip()
        if not r or r.startswith("#"):
            continue
        casti = [c.strip() for c in r.split("|")]
        nazev = casti[0]
        if not nazev:
            continue
        misto = casti[1] if len(casti) > 1 and casti[1] else "Nezařazeno"
        detail = casti[2] if len(casti) > 2 else ""
        stitky = []
        if len(casti) > 3 and casti[3]:
            stitky = [s.strip() for s in casti[3].split(",") if s.strip()]
        m = re.search(r"(\d+)\s*krab", detail, re.I)
        krabice = int(m.group(1)) if m else None
        polozky.append({"nazev": nazev, "misto": misto, "detail": detail,
                        "stitky": stitky, "krabice": krabice})
    return polozky


# --- HTML ------------------------------------------------------------------

PAGE = """<!DOCTYPE html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#efe6d4">
<title>Co kde je?</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Hanken+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
<style>
  :root{
    --paper:#f3ebdd; --paper2:#fbf6ec; --ink:#2c2620; --muted:#90856f;
    --line:rgba(58,46,30,.16); --rust:#b8482c; --rust-soft:rgba(184,72,44,.12);
    --green:#3f6b4f;
  }
  *{box-sizing:border-box;}
  html{-webkit-text-size-adjust:100%;}
  body{
    margin:0; color:var(--ink); background:var(--paper);
    font-family:"Hanken Grotesk",system-ui,sans-serif; line-height:1.45;
    padding:0 16px 64px;
    background-image:
      repeating-linear-gradient(0deg, transparent 0 33px, rgba(58,46,30,.035) 33px 34px),
      radial-gradient(120% 50% at 50% -10%, rgba(184,72,44,.07), transparent 60%);
  }
  body::before{
    content:""; position:fixed; inset:0; z-index:0; pointer-events:none; opacity:.05;
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    mix-blend-mode:multiply;
  }
  .wrap{position:relative; z-index:1; max-width:720px; margin:0 auto;}

  header{padding:34px 2px 6px;}
  .kicker{font-family:"JetBrains Mono",monospace; font-size:.7rem; letter-spacing:.32em;
    text-transform:uppercase; color:var(--rust);}
  h1{font-family:"Fraunces",Georgia,serif; font-weight:600; font-optical-sizing:auto;
    font-size:clamp(2.6rem,12vw,4.1rem); line-height:.94; letter-spacing:-.02em;
    margin:.1em 0 .12em; font-style:italic;}
  .lead{font-family:"JetBrains Mono",monospace; font-size:.78rem; color:var(--muted);}

  .search{position:sticky; top:0; z-index:5; padding:14px 0 10px;
    background:linear-gradient(180deg, var(--paper) 72%, transparent);}
  .search input{width:100%; appearance:none; border:1.5px solid var(--line);
    background:var(--paper2); color:var(--ink); border-radius:14px;
    padding:14px 16px; font-family:"Hanken Grotesk",sans-serif; font-size:1.05rem;
    transition:border-color .2s, box-shadow .2s;}
  .search input::placeholder{color:var(--muted);}
  .search input:focus{outline:none; border-color:var(--rust);
    box-shadow:0 0 0 4px var(--rust-soft);}

  .chips{display:flex; flex-wrap:wrap; gap:7px; margin:4px 0 6px;}
  .chip{appearance:none; cursor:pointer; font-family:"JetBrains Mono",monospace;
    font-size:.74rem; font-weight:600; color:var(--muted);
    background:transparent; border:1px solid var(--line); border-radius:999px;
    padding:6px 13px; transition:.18s; white-space:nowrap;}
  .chip:hover{color:var(--ink);}
  .chip.on{color:var(--paper2); background:var(--ink); border-color:var(--ink);}

  .count{font-family:"JetBrains Mono",monospace; font-size:.74rem; color:var(--muted);
    margin:6px 2px 4px;}

  .group{margin:18px 0 4px;}
  .group[hidden]{display:none;}
  .ghead{display:flex; align-items:baseline; gap:10px; margin:14px 2px 8px;
    border-bottom:1.5px solid var(--line); padding-bottom:6px;}
  .ghead h2{font-family:"Fraunces",serif; font-weight:600; font-size:1.5rem;
    letter-spacing:-.01em; margin:0;}
  .gcount{font-family:"JetBrains Mono",monospace; font-size:.72rem; color:var(--rust);}

  .item{position:relative; background:var(--paper2); border:1px solid var(--line);
    border-radius:13px; padding:13px 15px; margin:9px 0;
    box-shadow:0 1px 0 rgba(58,46,30,.05), 0 6px 16px -12px rgba(58,46,30,.5);
    animation:rise .45s cubic-bezier(.2,.7,.2,1) both; animation-delay:calc(var(--i)*30ms);}
  @keyframes rise{from{opacity:0; transform:translateY(8px);} to{opacity:1; transform:none;}}
  .item[hidden]{display:none;}
  .top{display:flex; align-items:flex-start; gap:10px;}
  .nazev{font-family:"Fraunces",serif; font-weight:600; font-size:1.18rem;
    line-height:1.2; flex:1; min-width:0;}
  .qty{flex:none; font-family:"JetBrains Mono",monospace; font-size:.7rem; font-weight:600;
    color:var(--rust); background:var(--rust-soft); border-radius:8px; padding:3px 8px;
    white-space:nowrap;}
  .detail{font-family:"JetBrains Mono",monospace; font-size:.82rem; color:var(--muted);
    margin-top:5px;}
  .meta{display:flex; flex-wrap:wrap; gap:6px; margin-top:9px; align-items:center;}
  .loc{font-family:"JetBrains Mono",monospace; font-size:.72rem; font-weight:600;
    color:var(--ink); background:rgba(63,107,79,.13); border:1px solid rgba(63,107,79,.28);
    border-radius:7px; padding:2px 8px;}
  .stitek{font-family:"JetBrains Mono",monospace; font-size:.7rem; color:var(--green);
    border:1px dashed rgba(63,107,79,.4); border-radius:999px; padding:1px 9px;}

  .empty{display:none; text-align:center; color:var(--muted);
    font-family:"JetBrains Mono",monospace; font-size:.86rem; padding:40px 0;}
  .empty.show{display:block;}

  footer{margin-top:34px; padding-top:14px; border-top:1.5px solid var(--line);
    font-family:"JetBrains Mono",monospace; font-size:.7rem; color:var(--muted);
    display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px;}
  footer a{color:var(--rust); text-decoration:none; font-weight:600;}

  @media (prefers-reduced-motion:reduce){ *{animation:none !important;} }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="kicker">Domácí archiv · inventář</div>
    <h1>Co kde je?</h1>
    <div class="lead">__POCET__ věcí · __MIST__ míst · aktualizováno __CAS__</div>
  </header>

  <div class="search">
    <input id="q" type="search" inputmode="search" autocomplete="off"
           placeholder="Hledat věc… (např. stativ, lyže, krabice)">
  </div>
  <nav class="chips">__CHIPS__</nav>
  <div class="count"><span id="count">0</span> nalezeno</div>

  <main>__GROUPS__</main>
  <div class="empty" id="empty">Nic nenalezeno. Zkus jiné slovo.</div>

  <footer>
    <a href="https://dinkotom.github.io/domov-60de93c6/">← Doma</a>
    __EDIT__
  </footer>
</div>

<script>
  function norm(s){ return (s||"").toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g,""); }
  var q="", place="";
  function filtr(){
    var nq = norm(q);
    var items = document.querySelectorAll(".item");
    items.forEach(function(it){
      var okText = !nq || norm(it.dataset.search).indexOf(nq) !== -1;
      var okPlace = !place || it.dataset.place === place;
      it.hidden = !(okText && okPlace);
    });
    var total = 0;
    document.querySelectorAll(".group").forEach(function(g){
      var vis = g.querySelectorAll(".item:not([hidden])").length;
      g.hidden = vis === 0;
      var c = g.querySelector(".gcount"); if(c) c.textContent = vis + "×";
      total += vis;
    });
    document.getElementById("count").textContent = total;
    document.getElementById("empty").classList.toggle("show", total === 0);
  }
  document.getElementById("q").addEventListener("input", function(e){ q = e.target.value; filtr(); });
  document.querySelectorAll(".chip").forEach(function(b){
    b.addEventListener("click", function(){
      place = (place === b.dataset.place) ? "" : b.dataset.place;
      document.querySelectorAll(".chip").forEach(function(x){ x.classList.toggle("on", x.dataset.place===place); });
      filtr();
    });
  });
  filtr();
</script>
</body>
</html>
"""


def _item_html(p, i):
    search = " ".join([p["nazev"], p["misto"], p["detail"]] + p["stitky"])
    qty = f'<span class="qty">{p["krabice"]}× krabice</span>' if p["krabice"] else ""
    detail = f'<div class="detail">{_html.escape(p["detail"])}</div>' if p["detail"] else ""
    stitky = "".join(f'<span class="stitek">{_html.escape(s)}</span>' for s in p["stitky"])
    return (
        f'<article class="item" data-place="{_html.escape(p["misto"])}" '
        f'data-search="{_html.escape(search)}" style="--i:{i}">'
        f'<div class="top"><div class="nazev">{_html.escape(p["nazev"])}</div>{qty}</div>'
        f'{detail}'
        f'<div class="meta"><span class="loc">📍 {_html.escape(p["misto"])}</span>{stitky}</div>'
        f'</article>'
    )


def vytvor_html(polozky):
    # seskup podle místa, pořadí dle prvního výskytu
    poradi = []
    skupiny = {}
    for p in polozky:
        if p["misto"] not in skupiny:
            skupiny[p["misto"]] = []
            poradi.append(p["misto"])
        skupiny[p["misto"]].append(p)

    i = 0
    groups_html = []
    for misto in poradi:
        karty = []
        for p in skupiny[misto]:
            karty.append(_item_html(p, i))
            i += 1
        groups_html.append(
            f'<section class="group" data-place="{_html.escape(misto)}">'
            f'<div class="ghead"><h2>{_html.escape(misto)}</h2>'
            f'<span class="gcount">{len(skupiny[misto])}×</span></div>'
            + "\n".join(karty) + "</section>")

    chips = ['<button class="chip on" data-place="">Vše</button>']
    for misto in poradi:
        chips.append(f'<button class="chip" data-place="{_html.escape(misto)}">{_html.escape(misto)}</button>')

    edit_html = ""
    repo = os.environ.get("GITHUB_REPOSITORY")
    if repo:
        url = f"https://github.com/{repo}/edit/main/data.txt"
        edit_html = f'<a href="{url}">✎ Přidat / upravit věc</a>'

    cas = datetime.now().strftime("%-d.%-m.%Y %H:%M")
    return (PAGE
            .replace("__POCET__", str(len(polozky)))
            .replace("__MIST__", str(len(poradi)))
            .replace("__CAS__", _html.escape(cas))
            .replace("__CHIPS__", "\n".join(chips))
            .replace("__GROUPS__", "\n".join(groups_html))
            .replace("__EDIT__", edit_html))


def main():
    ap = argparse.ArgumentParser(description="Generátor stránky 'Co kde je?'")
    ap.add_argument("--data", default="data.txt", help="vstupní soubor (výchozí data.txt)")
    ap.add_argument("--out", help="výstupní HTML (výchozí: stdout)")
    args = ap.parse_args()

    polozky = nacti(args.data)
    out = vytvor_html(polozky)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"HTML zapsáno do {args.out} ({len(polozky)} věcí).", file=sys.stderr)
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
