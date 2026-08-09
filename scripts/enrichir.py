#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Seconde passe : visite la page de chaque episode pour recuperer
le resume long, les invites (avec leur qualite) et les references.

Usage :
    python enrichir.py                # tout (~45 min, reprend ou il s'est arrete)
    python enrichir.py --limite 10   # test sur 10 episodes

Entree : classification_v1.csv   (dans le meme dossier)
Sortie : episodes_enrichis.csv   + cache_episodes/ (HTML bruts)
Interrompable sans risque : le cache permet de reprendre.
"""
import argparse, csv, re, sys, time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ENTREE = Path("classification_v1.csv")
SORTIE = Path("episodes_enrichis.csv")
CACHE = Path("cache_episodes")
DELAY = 1.2
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0 Safari/537.36",
    "Accept-Language": "fr-FR,fr;q=0.9",
}


def slug(url: str) -> str:
    return url.rstrip("/").split("/")[-1][:120]


def fetch(url: str) -> str | None:
    CACHE.mkdir(exist_ok=True)
    path = CACHE / (slug(url) + ".html")
    if path.exists():
        return path.read_text(encoding="utf-8")
    for tentative in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.status_code == 404:
                path.write_text("", encoding="utf-8")   # marque le 404
                return ""
            r.raise_for_status()
            r.encoding = "utf-8"
            path.write_text(r.text, encoding="utf-8")
            time.sleep(DELAY)
            return r.text
        except requests.RequestException as e:
            print(f"  ! {slug(url)} tentative {tentative+1}/3 : {e}", file=sys.stderr)
            time.sleep(3 * (tentative + 1))
    return None


def section_apres_h2(soup, mot):
    """Renvoie le bloc qui suit le <h2> dont le texte contient `mot`."""
    for h2 in soup.find_all("h2"):
        if mot.lower() in h2.get_text(" ", strip=True).lower():
            return h2
    return None


def parse_episode(html: str) -> dict:
    out = {"resume_long": "", "invites": "", "references": ""}
    if not html:
        return out
    soup = BeautifulSoup(html, "html.parser")

    # --- resume long : paragraphes du corps d'article
    paras = []
    for p in soup.find_all("p", class_=re.compile(r"typo-paragraph")):
        txt = p.get_text(" ", strip=True)
        if len(txt) >= 80 and txt not in paras:
            paras.append(txt)
    out["resume_long"] = "\n\n".join(paras)[:4000]

    # --- invites : cartes CardSide sous le h2 "Avec"
    h2 = section_apres_h2(soup, "Avec")
    invites = []
    if h2 is not None:
        zone = h2
        for _ in range(5):                      # remonte pour englober la mosaique
            zone = zone.parent
            if zone is None:
                break
            cartes = zone.find_next("ul")
            if cartes:
                for carte in cartes.select("div.CardSide"):
                    nom_el = carte.select_one("p.title")
                    if not nom_el:
                        continue
                    nom = nom_el.get_text(" ", strip=True)
                    qual = carte.select_one("p.subtext")
                    qualite = qual.get_text(" ", strip=True) if qual else ""
                    if nom and (nom, qualite) not in [(i[0], i[1]) for i in invites]:
                        invites.append((nom, qualite))
                break
    out["invites"] = " | ".join(f"{n} ({q})" if q else n for n, q in invites)

    # --- references (sonores / bibliographiques) : listes sous les h2 "Référence"
    refs = []
    for h2 in soup.find_all("h2"):
        if "référence" in h2.get_text(" ", strip=True).lower():
            ul = h2.find_next("ul")
            if ul:
                for li in ul.find_all("li"):
                    t = li.get_text(" ", strip=True)
                    if t and t not in refs:
                        refs.append(t)
    out["references"] = " | ".join(refs)[:2000]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=int, default=None)
    args = ap.parse_args()

    rows = list(csv.DictReader(ENTREE.open(encoding="utf-8-sig")))
    if args.limite:
        rows = rows[: args.limite]

    total = len(rows)
    deja = sum(1 for r in rows if (CACHE / (slug(r["url"]) + ".html")).exists())
    print(f"{total} episodes a traiter ({deja} deja en cache)")

    enrichis, echecs = [], 0
    for i, r in enumerate(rows, 1):
        html = fetch(r["url"])
        if html is None:
            echecs += 1
            data = {"resume_long": "", "invites": "", "references": ""}
        else:
            data = parse_episode(html)
        enrichis.append({**r, **data})
        if i % 25 == 0 or i == total:
            ok = sum(1 for e in enrichis if e["resume_long"])
            inv = sum(1 for e in enrichis if e["invites"])
            print(f"  {i}/{total} — resumes longs: {ok}, avec invites: {inv}, echecs: {echecs}")

    champs = list(enrichis[0].keys())
    with SORTIE.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=champs)
        w.writeheader()
        w.writerows(enrichis)
    print(f"\n{len(enrichis)} lignes -> {SORTIE.resolve()}")
    if echecs:
        print(f"ATTENTION : {echecs} episodes inaccessibles (relance le script pour reessayer)")


if __name__ == "__main__":
    main()
