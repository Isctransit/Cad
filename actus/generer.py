#!/usr/bin/env python3
"""Génère actualites.html (page du site) et l'e-mail à partir de actus/actualites.json.
Usage, depuis la racine du dépôt : python3 actus/generer.py [chemin_email.html]
L'e-mail n'est PAS à commiter : il sert à créer un brouillon Gmail."""
import json, re, sys, datetime
from html import escape
from pathlib import Path

def e(t):
    """Échappe le HTML et pose les espaces insécables françaises."""
    t = re.sub(r"(?<=\d) (?=\d{3}\b)", "\u202f", t)
    t = re.sub(r" (?=[$%:;?!»])", "\u00a0", t)
    t = re.sub(r"« ", "«\u00a0", t)
    t = re.sub(r"\b(\d+|1er) (?=(?:jan|fév|mar|avr|mai|jui|aoû|sep|oct|nov|déc|pieds|jours|millions))", "\\1\u00a0", t)
    return escape(t)

R = Path(__file__).resolve().parent.parent
D = json.loads((R / "actus/actualites.json").read_text(encoding="utf-8"))
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
JOURS = "lundi mardi mercredi jeudi vendredi samedi dimanche".split()
d = datetime.date.fromisoformat(D["edition"])
DATE = f"{JOURS[d.weekday()]} {'1er' if d.day == 1 else d.day} {MOIS[d.month-1]} {d.year}"
URL = "https://www.stt.tn/actualites.html"
S = D["sources"]
for k, v in S.items():
    assert v["url"].startswith("https://"), k
ordre = []

def refs(cles):
    out = []
    for k in cles:
        assert k in S, f"source inconnue : {k}"
        if k not in ordre: ordre.append(k)
        n = ordre.index(k) + 1
        out.append(f'<a class="ref" href="{e(S[k]["url"])}" target="_blank" rel="noopener" aria-label="Source {n} : {e(S[k]["nom"])}">{n}</a>')
    return f'<span class="refs">{"".join(out)}</span>' if out else ""

def usd(n): return f"{n:,}".replace(",", "\u202f") + "\u00a0$"
def pct(x): return "+" + f"{x:g}".replace(".", ",") + "\u00a0%"

u = D["une"]; g = u.get("graphique")
graph = ""
if g:
    m = max(p["valeur"] for p in g["points"])
    bars = "".join(f'<li><span class="val">{usd(p["valeur"])}</span><span class="bar{" now" if i == len(g["points"])-1 else ""}" style="height:{p["valeur"]/m*150:.0f}px"></span><span class="lab">{e(p["label"])}</span></li>' for i, p in enumerate(g["points"]))
    graph = f'<figure class="graph"><figcaption>{e(g["titre"])}</figcaption><ol>{bars}</ol></figure>'

frets = sorted(D["frets"], key=lambda f: -f["pct"])  # de la plus forte hausse à la plus faible
une = f'''<section class="une"><div><h1>{e(u["titre"])}</h1><p>{e(u["texte"])} {refs(u["sources"])}</p>
<p class="conseil"><strong>À retenir.</strong> {e(u["conseil"])}</p></div>{graph}</section>'''
lignes = "".join(f'''<li class="fret"><div class="f-t"><h3>{e(f["trajet"])}</h3><p>{e(f["compagnie"])}. {e(f["detail"])} {refs(f["sources"])}</p></div>
<dl><div><dt>20 pieds</dt><dd>{usd(f["v20"])}</dd></div><div><dt>40 pieds</dt><dd>{usd(f["v40"])}</dd></div></dl>
<div class="f-h"><b>{pct(f["pct"])}</b><span>{e(f["hausse"])}, au {e(f["date"])}</span></div></li>''' for f in frets)
autres = "".join(f'<li class="{e(a["etat"])}"><h3>{e(a["zone"])}</h3><p>{e(a["texte"])} {refs(a["sources"])}</p></li>' for a in D["autres"])
portrefs = refs(D["ports"]["sources"])
comp = "".join(f'<li><span class="qui">{e(c["nom"])}</span><h3>{e(c["titre"])}</h3><p>{e(c["texte"])} {refs(c["sources"])}</p></li>' for c in D["compagnies"])
L = D["legislation"]
mes = "".join(f'<li><b>{e(m["valeur"])}</b><span>{e(m["texte"])} {refs(m["sources"])}</span></li>' for m in L["mesures"])
note = f'<p class="petit">{e(L["note"])} {refs(L.get("note_sources", []))}</p>' if L.get("note") else ""
P = D["ports"]
def nb(n): return f"{n:,}".replace(",", "\u202f")
rang = "".join(f'''<li><h3>{e(x["port"])}</h3><dl class="jour"><div><dt>À quai</dt><dd>{x["quai"]}</dd></div><div><dt>Attendus</dt><dd>{x["attendus"]}</dd></div></dl>
<dl class="stat"><div><dt>Marchandises débarquées</dt><dd>{nb(x["tonnes"])} t</dd></div><div><dt>Conteneurs débarqués</dt><dd>{nb(x["evp"])} EVP</dd></div><div><dt>Évolution du trafic conteneurs</dt><dd>{e(x["evolution"])}</dd></div><div><dt>Escales de navires</dt><dd>{nb(x["navires"])}</dd></div></dl></li>''' for x in P["tableau"])
ports = "".join(f'<li><h3>{e(p["titre"])}</h3><p>{e(p["texte"])} {refs(p["sources"])}</p></li>' for p in D["stam"])
src = "".join(f'<li><a href="{e(S[k]["url"])}" target="_blank" rel="noopener">{e(S[k]["nom"])}</a></li>' for k in ordre)

page = f'''<!DOCTYPE html>
<!-- Page générée par actus/generer.py : modifier actus/actualites.json, pas ce fichier. -->
<html lang="fr">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Breaking News Shipping Tunisie | International Shipping Company</title>
<meta name="description" content="{e(u["titre"])}. Coûts du fret maritime, compagnies et législation douanière pour la Tunisie." />
<meta property="og:title" content="Breaking News Shipping Tunisie" />
<meta property="og:description" content="{e(u["titre"])}" />
<meta property="og:url" content="{URL}" />
<link rel="icon" href="assets/img/logo-isc.jpg" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="assets/css/actualites.css?v=4" />
</head>
<body>
<header><div class="wrap head"><a class="brand" href="index.html"><img src="assets/img/logo-isc.jpg" alt="" /><span>International Shipping Company</span></a><a class="retour" href="index.html">Retour au site</a></div></header>
<div class="bandeau"><div class="wrap"><strong>Breaking News Shipping</strong><span>Tunisie, édition du <time datetime="{e(D["edition"])}">{DATE}</time></span></div></div>
<main class="wrap">
{une}
<section><h2>Hausses du fret, de la plus forte à la plus faible</h2><ol class="frets">{lignes}</ol>
<p class="petit">Tarifs publics « FAK » en dollars, hors surcharges et frais locaux éventuels. « Afrique du Nord » : tarif régional de la compagnie, à confirmer pour Radès.</p>
<ul class="zones">{autres}</ul></section>
<section><h2>Situation des ports</h2><p>Navires au {e(P["releve"])}, débarquements du {e(P["periode"])}. {portrefs}</p><ul class="quais">{rang}</ul><p class="petit">{e(P["note"])}</p></section>
<section><h2>Compagnies maritimes</h2><ul class="cartes">{comp}</ul></section>
<div class="deux"><section><h2>Législation douanière</h2><p>{e(L["intro"])}</p><ul class="mesures">{mes}</ul>{note}</section>
<section><h2>STAM</h2><ul class="ports">{ports}</ul></section></div>
<section class="devis"><div><h2>Une expédition en préparation ?</h2><p>Recevez une cotation à jour avant la prochaine hausse.</p></div><a href="index.html#contact">Demander un devis</a></section>
<section class="sources"><h2>Sources</h2><ol>{src}</ol><p class="petit">Informations publiques données à titre indicatif. Elles ne valent ni cotation ni avis juridique : seuls font foi l’offre écrite de la compagnie et le texte publié au JORT.</p></section>
</main>
<footer><div class="wrap">International Shipping Company, 24 Rue Daghbagi, 1000 Tunis. <a href="mailto:ops@isc-shipping.tn">ops@isc-shipping.tn</a></div></footer>
</body>
</html>
'''
(R / "actualites.html").write_text(page, encoding="utf-8")

# Gmail retire les fonds de couleur des brouillons : texte toujours foncé, jamais blanc.
# ---------- E-mail (styles en ligne, tableaux, sans image) ----------
F = "font-family:Arial,Helvetica,sans-serif;"
def h(t): return f'<h2 style="{F}font-size:18px;color:#15407a;margin:28px 0 10px;border-bottom:2px solid #b0832e;padding-bottom:6px;">{t}</h2>'
def p(t): return f'<p style="{F}font-size:15px;line-height:1.55;color:#26324a;margin:0 0 12px;">{t}</p>'
td = f"{F}font-size:14px;color:#26324a;padding:10px 6px;border-bottom:1px solid #d9e3ef;vertical-align:top;"
tf = "".join(f'<tr><td style="{td}"><b>{e(f["trajet"])}</b><br>{e(f["compagnie"])}, au {e(f["date"])}</td><td style="{td}text-align:right;white-space:nowrap;">{usd(f["v20"])}</td><td style="{td}text-align:right;white-space:nowrap;"><b>{usd(f["v40"])}</b></td><td style="{td}text-align:right;white-space:nowrap;color:#a3261f;"><b>{pct(f["pct"])}</b></td></tr>' for f in frets)
th = f"{F}font-size:12px;color:#5a6780;padding:6px;text-align:right;"
mail = f'''<div style="padding:12px 6px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:620px;margin:0 auto;border:1px solid #d9e3ef;">
<tr><td style="padding:20px 24px;border-bottom:4px solid #b0832e;"><div style="{F}font-size:24px;font-weight:bold;color:#15407a;">Breaking News Shipping</div><div style="{F}font-size:14px;color:#5a6780;margin-top:4px;">Tunisie, édition du {DATE}</div></td></tr>
<tr><td style="padding:24px;">
{p("Bonjour,")}{p("Le fret vers la Tunisie bouge vite en ce moment. Voici l’essentiel pour préparer vos prochaines expéditions.") if not D.get("intro_mail") else p(e(D["intro_mail"]))}
<h1 style="{F}font-size:22px;line-height:1.3;color:#15407a;margin:18px 0 10px;">{e(u["titre"])}</h1>{p(e(u["texte"]))}{p("<b>À retenir.</b> " + e(u["conseil"]))}
{h("Hausses du fret")}<table width="100%" cellpadding="0" cellspacing="0"><tr><th style="{th}text-align:left;">Trajet</th><th style="{th}">20 pieds</th><th style="{th}">40 pieds</th><th style="{th}">Hausse</th></tr>{tf}</table>
<div style="height:14px;"></div>{"".join(p(f"<b>{e(a['zone'])}.</b> {e(a['texte'])}") for a in D["autres"] if a["etat"] == "hausse")}
{h("Situation des ports")}{p("Navires au " + e(P["releve"]) + ", débarquements du " + e(P["periode"]) + ".")}<table width="100%" cellpadding="0" cellspacing="0"><tr><th style="{th}text-align:left;">Port</th><th style="{th}">À quai</th><th style="{th}">Attendus</th><th style="{th}">Tonnes</th><th style="{th}">EVP</th></tr>{"".join(f'<tr><td style="{td}"><b>{e(x["port"])}</b></td>' + "".join(f'<td style="{td}text-align:right;white-space:nowrap;">{nb(x[k])}</td>' for k in ("quai", "attendus", "tonnes", "evp")) + "</tr>" for x in P["tableau"])}</table><div style="height:14px;"></div>{p(e(P["note"]))}
{h("Compagnies maritimes")}{"".join(p(f"<b>{e(c['nom'])} : {e(c['titre'][0].lower() + c['titre'][1:] if not c['titre'].startswith(('Bizerte', 'Radès', 'Tunis')) else c['titre'])}.</b> {e(c['texte'])}") for c in D["compagnies"])}
{h("Législation douanière")}{p(e(L["intro"]))}{"".join(p(f"<b>{e(m['valeur'])}</b> : {e(m['texte'][0].lower() + m['texte'][1:])}") for m in L["mesures"])}
{h("STAM")}{"".join(p(f"<b>{e(x['titre'])}.</b> {e(x['texte'])}") for x in D["stam"])}
<p style="margin:26px 0 8px;"><a href="{URL}" style="{F}border:2px solid #b0832e;color:#15407a;font-size:16px;font-weight:bold;text-decoration:none;padding:14px 24px;display:inline-block;">Lire la page complète et les sources</a></p>
{p("Pour une cotation à jour, il suffit de répondre à ce message.")}{p("Reguigui Mokhtar<br>International Shipping Company")}
</td></tr><tr><td style="{F}font-size:12px;line-height:1.5;color:#5a6780;padding:16px 24px;border-top:1px solid #d9e3ef;">Tarifs publics donnés à titre indicatif, hors surcharges et frais locaux éventuels.<br>24 Rue Daghbagi, 1000 Tunis. Pour ne plus recevoir ces nouvelles, répondez « STOP ».</td></tr></table></div>'''
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(mail, encoding="utf-8")
print("OK", DATE, len(ordre), "sources ; non citées :", [k for k in S if k not in ordre])
