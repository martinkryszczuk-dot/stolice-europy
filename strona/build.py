"""Buduje index.html ze wszystkich notatek *.md w katalogu nadrzędnym.
Herby: nazwy plików z Wikimedia Commons zapisane w herby.json.
Uruchomienie: python build.py
"""
import html, json, os, re, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.dirname(HERE)

REGIONS = [
    ("polnoc", "Europa Północna", "Fiordy, wyspy i hanzeatyckie miasta – od Islandii po Bałtyk i Wyspy Brytyjskie.",
     "#2f6f9f", ["Islandia", "Norwegia", "Szwecja", "Finlandia", "Dania", "Estonia", "Łotwa", "Litwa", "Irlandia", "Wielka Brytania"]),
    ("zachod", "Europa Zachodnia", "Pałace, muzea i kawiarnie – serce kontynentu od Paryża po Alpy.",
     "#8a5a2b", ["Francja", "Belgia", "Holandia", "Luksemburg", "Monako", "Niemcy", "Austria", "Szwajcaria", "Liechtenstein"]),
    ("wschod", "Europa Środkowa i Wschodnia", "Odbudowane starówki, termy i monumentalne aleje – od Wisły po Dniepr.",
     "#7a3b5e", ["Polska", "Czechy", "Słowacja", "Węgry", "Rumunia", "Bułgaria", "Mołdawia", "Ukraina", "Białoruś", "Rosja"]),
    ("poludnie", "Europa Południowa", "Słońce, antyk i śródziemnomorska kuchnia – od Lizbony po Cypr.",
     "#b0552c", ["Portugalia", "Hiszpania", "Andora", "Włochy", "Watykan", "San Marino", "Malta", "Grecja", "Cypr"]),
    ("balkany", "Bałkany", "Gdzie Wschód spotyka Zachód – bazary, twierdze i górskie widoki.",
     "#3e7a55", ["Słowenia", "Chorwacja", "Bośnia i Hercegowina", "Serbia", "Czarnogóra", "Kosowo", "Macedonia Północna", "Albania"]),
]

with open(os.path.join(HERE, "herby.json"), encoding="utf-8") as f:
    ARMS = json.load(f)

entries = {}
for name in os.listdir(NOTES):
    if not name.endswith(".md") or name == "README.md":
        continue
    with open(os.path.join(NOTES, name), encoding="utf-8") as f:
        text = f.read()
    city = re.search(r"^# (.+)$", text, re.M).group(1).strip()
    m = re.search(r"\*\*Państwo:\*\* (.+)$", text, re.M)
    country = m.group(1).strip()
    entries[country] = {"city": city, "country": country, "text": text[m.end():].strip()}

assigned = {c for r in REGIONS for c in r[4]}
missing = set(entries) - assigned
if missing:
    raise SystemExit(f"Państwa bez regionu: {missing}")


def arms_url(city, width=240):
    f = ARMS.get(city)
    if not f:
        return None
    return "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(f.replace(" ", "_")) + f"?width={width}"


def first_sentence(t):
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    return m.group(1) if m else t


e = html.escape
sections, nav = [], []
for rid, rname, rdesc, color, countries in REGIONS:
    items = sorted((entries[c] for c in countries if c in entries), key=lambda x: x["city"].casefold())
    cards = []
    for x in items:
        url = arms_url(x["city"])
        img = (f'<img src="{e(url)}" alt="Herb: {e(x["city"])}" loading="lazy">' if url
               else f'<span class="noarms">{e(x["city"][0])}</span>')
        cards.append(
            f'<button class="card" type="button" data-city="{e(x["city"])}" data-country="{e(x["country"])}" '
            f'data-text="{e(x["text"])}" data-arms="{e(arms_url(x["city"], 400) or "")}" '
            f'data-search="{e((x["city"] + " " + x["country"]).casefold())}">'
            f'<span class="arms">{img}</span>'
            f'<span class="meta"><span class="country">{e(x["country"])}</span>'
            f'<span class="city">{e(x["city"])}</span>'
            f'<span class="teaser">{e(first_sentence(x["text"]))}</span>'
            f'<span class="more">Czytaj więcej →</span></span>'
            f"</button>"
        )
    nav.append(f'<a href="#{rid}" style="--c:{color}">{e(rname)}<small>{len(items)}</small></a>')
    sections.append(
        f'<section class="region" id="{rid}" style="--c:{color}">'
        f'<div class="region-head"><h2>{e(rname)}</h2><p>{e(rdesc)}</p></div>'
        f'<div class="grid">{"".join(cards)}</div></section>'
    )

total = len(entries)
page = f"""<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stolice Europy – przewodnik z herbami</title>
<style>
  :root {{
    --paper: #f5f1e8; --ink: #1f2430; --muted: #6c6658; --card: #fffdf8; --line: #e3dccb;
    --hero: #172033; --gold: #c9a24a;
  }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; scroll-padding-top: 84px; }}
  body {{ margin: 0; background: var(--paper); color: var(--ink);
         font: 16px/1.6 "Segoe UI", system-ui, -apple-system, sans-serif; }}
  .serif {{ font-family: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif; }}

  /* HERO */
  .hero {{ background: radial-gradient(1200px 400px at 80% -10%, #2b3a5a 0%, transparent 60%), var(--hero);
          color: #f3eee2; padding: 72px 24px 64px; text-align: center; position: relative; overflow: hidden; }}
  .hero::after {{ content: ""; position: absolute; inset: auto 0 0 0; height: 4px;
                 background: linear-gradient(90deg, #2f6f9f, #8a5a2b, #7a3b5e, #b0552c, #3e7a55); }}
  .eyebrow {{ letter-spacing: .3em; text-transform: uppercase; font-size: .75rem; color: var(--gold); margin: 0 0 14px; }}
  .hero h1 {{ font-size: clamp(2.6rem, 7vw, 4.6rem); line-height: 1.05; margin: 0 0 16px; font-weight: 600; }}
  .hero p.lead {{ max-width: 560px; margin: 0 auto 32px; color: #c9c3b4; font-size: 1.05rem; }}
  .stats {{ display: flex; gap: 40px; justify-content: center; flex-wrap: wrap; }}
  .stats div {{ text-align: center; }}
  .stats b {{ display: block; font-size: 2rem; color: var(--gold); font-weight: 600; }}
  .stats span {{ font-size: .8rem; color: #a9a392; text-transform: uppercase; letter-spacing: .12em; }}

  /* NAV */
  .bar {{ position: sticky; top: 0; z-index: 10; background: rgba(245,241,232,.92);
         backdrop-filter: blur(8px); border-bottom: 1px solid var(--line); }}
  .bar-in {{ max-width: 1180px; margin: 0 auto; padding: 12px 24px; display: flex; gap: 10px;
            align-items: center; flex-wrap: wrap; }}
  .bar nav {{ display: flex; gap: 8px; flex-wrap: wrap; flex: 1; }}
  .bar nav a {{ text-decoration: none; color: var(--ink); font-size: .88rem; padding: 6px 12px;
               border-radius: 999px; border: 1px solid var(--line); background: var(--card);
               display: inline-flex; gap: 8px; align-items: center; transition: .15s; }}
  .bar nav a::before {{ content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--c); }}
  .bar nav a small {{ color: var(--muted); }}
  .bar nav a:hover {{ border-color: var(--c); }}
  .search {{ padding: 9px 14px; font: inherit; font-size: .92rem; border: 1px solid var(--line);
            border-radius: 999px; background: var(--card); color: var(--ink); width: 240px; }}
  .search:focus {{ outline: 2px solid var(--gold); outline-offset: 1px; }}

  /* SECTIONS */
  main {{ max-width: 1180px; margin: 0 auto; padding: 24px 24px 64px; }}
  .region {{ margin-top: 48px; }}
  .region-head {{ border-left: 5px solid var(--c); padding: 2px 0 2px 18px; margin-bottom: 22px; }}
  .region-head h2 {{ margin: 0; font-size: 1.9rem; font-family: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif; }}
  .region-head p {{ margin: 2px 0 0; color: var(--muted); }}
  .grid {{ display: grid; gap: 16px; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); }}

  .card {{ all: unset; box-sizing: border-box; cursor: pointer; display: flex; gap: 18px; align-items: flex-start;
          background: var(--card); border: 1px solid var(--line); border-radius: 16px; padding: 18px;
          transition: transform .18s, box-shadow .18s, border-color .18s; position: relative; }}
  .card:hover, .card:focus-visible {{ transform: translateY(-3px); border-color: var(--c);
          box-shadow: 0 12px 28px -14px rgba(31,36,48,.35); }}
  .card:focus-visible {{ outline: 2px solid var(--c); outline-offset: 2px; }}
  .arms {{ flex: none; width: 84px; height: 96px; display: grid; place-items: center;
          background: linear-gradient(180deg, #faf6ec, #f1ead9); border-radius: 12px; padding: 8px; }}
  .arms img {{ max-width: 100%; max-height: 100%; object-fit: contain;
              filter: drop-shadow(0 2px 3px rgba(0,0,0,.18)); }}
  .noarms {{ font: 600 2rem Georgia, serif; color: var(--c); }}
  .meta {{ display: flex; flex-direction: column; min-width: 0; }}
  .country {{ font-size: .72rem; text-transform: uppercase; letter-spacing: .12em; color: var(--c); font-weight: 700; }}
  .city {{ font: 600 1.45rem/1.2 "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif; margin: 2px 0 6px; }}
  .teaser {{ font-size: .9rem; color: #4a4639; display: -webkit-box; -webkit-line-clamp: 3;
            -webkit-box-orient: vertical; overflow: hidden; }}
  .more {{ margin-top: 8px; font-size: .82rem; font-weight: 600; color: var(--c); }}
  .empty {{ text-align: center; color: var(--muted); padding: 60px 0; }}

  /* MODAL */
  dialog {{ border: none; border-radius: 20px; padding: 0; max-width: 640px; width: calc(100% - 32px);
           background: var(--card); color: var(--ink); box-shadow: 0 30px 80px -20px rgba(0,0,0,.5); }}
  dialog::backdrop {{ background: rgba(23,32,51,.6); backdrop-filter: blur(3px); }}
  .dlg-top {{ display: flex; gap: 24px; align-items: center; padding: 28px 28px 8px; border-top: 6px solid var(--c); }}
  .dlg-top .arms {{ width: 120px; height: 140px; }}
  .dlg-top h3 {{ margin: 0; font: 600 2.2rem/1.1 "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif; }}
  .dlg-body {{ padding: 12px 28px 28px; font-size: 1.02rem; }}
  .close {{ position: absolute; top: 14px; right: 14px; border: none; background: transparent; font-size: 1.6rem;
           cursor: pointer; color: var(--muted); line-height: 1; }}

  footer {{ text-align: center; color: var(--muted); font-size: .82rem; padding: 0 24px 48px; }}
  footer a {{ color: inherit; }}
  @media (max-width: 640px) {{
    .search {{ width: 100%; }}
    .grid {{ grid-template-columns: 1fr; }}
    .dlg-top {{ flex-direction: column; text-align: center; }}
  }}
</style>
</head>
<body>
<header class="hero">
  <p class="eyebrow">Przewodnik dla podróżnych</p>
  <h1 class="serif">Stolice Europy</h1>
  <p class="lead">Herby, zabytki i lokalne smaki – krótki przewodnik po stolicach wszystkich państw europejskich.</p>
  <div class="stats">
    <div><b class="serif">{total}</b><span>stolic</span></div>
    <div><b class="serif">{len(REGIONS)}</b><span>regionów</span></div>
    <div><b class="serif">{total}</b><span>herbów</span></div>
  </div>
</header>

<div class="bar"><div class="bar-in">
  <nav>{"".join(nav)}</nav>
  <input class="search" id="q" type="search" placeholder="Szukaj stolicy lub państwa…" aria-label="Szukaj">
</div></div>

<main>
{"".join(sections)}
<p class="empty" id="empty" hidden>Nic nie znaleziono.</p>
</main>

<dialog id="dlg">
  <button class="close" aria-label="Zamknij">×</button>
  <div class="dlg-top"><span class="arms"><img id="d-img" alt=""></span>
    <div><span class="country" id="d-country"></span><h3 id="d-city"></h3></div></div>
  <div class="dlg-body" id="d-text"></div>
</dialog>

<footer>Herby: <a href="https://commons.wikimedia.org" target="_blank" rel="noopener">Wikimedia Commons</a>.
Przed podróżą sprawdź aktualne komunikaty MSZ i zasady wstępu do atrakcji.</footer>

<script>
  const q = document.getElementById('q'), empty = document.getElementById('empty');
  const cards = [...document.querySelectorAll('.card')];
  q.addEventListener('input', () => {{
    const t = q.value.trim().toLocaleLowerCase('pl');
    let n = 0;
    cards.forEach(c => {{ const s = !t || c.dataset.search.includes(t); c.hidden = !s; if (s) n++; }});
    document.querySelectorAll('.region').forEach(r =>
      r.hidden = ![...r.querySelectorAll('.card')].some(c => !c.hidden));
    empty.hidden = n > 0;
  }});
  const dlg = document.getElementById('dlg');
  cards.forEach(c => c.addEventListener('click', () => {{
    const region = c.closest('.region');
    dlg.style.setProperty('--c', getComputedStyle(region).getPropertyValue('--c'));
    document.getElementById('d-city').textContent = c.dataset.city;
    document.getElementById('d-country').textContent = c.dataset.country;
    document.getElementById('d-text').textContent = c.dataset.text;
    const img = document.getElementById('d-img');
    img.src = c.dataset.arms; img.alt = 'Herb: ' + c.dataset.city;
    dlg.showModal();
  }}));
  dlg.querySelector('.close').onclick = () => dlg.close();
  dlg.addEventListener('click', e => {{ if (e.target === dlg) dlg.close(); }});
</script>
</body>
</html>
"""

with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
    f.write(page)
print("Zbudowano index.html:", total, "stolic")
