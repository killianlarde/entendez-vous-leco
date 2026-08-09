#!/usr/bin/env python3
"""
Extraction des episodes d'une emission Radio France.

Parseur exact base sur la structure reelle des cartes du site :
    <div class="CardSide" type="episode" duration="2015" startdate="1785758404">
      <p class="title"><a href="...">TITRE</a></p>
      <p class="subtext">RESUME</p>

Usage :
    pip install requests beautifulsoup4
    python extract_radiofrance.py --pages 1 3     # test
    python extract_radiofrance.py                 # tout

Sortie : episodes.csv  +  cache/ (HTML brut, reparsable hors ligne)
"""

import argparse
import csv
import datetime as dt
import sys
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE = "https://www.radiofrance.fr/franceculture/podcasts/entendez-vous-l-eco"
CACHE = Path("cache")
OUT = Path("episodes.csv")
DELAY = 1.2
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0 Safari/537.36",
    "Accept-Language": "fr-FR,fr;q=0.9",
}


# --------------------------------------------------------------------------

def repare_encodage(txt: str) -> str:
    """Repare le mojibake type 'marchÃ©' -> 'marché' (UTF-8 lu comme latin-1)."""
    if "Ã©" in txt or "Ã¨" in txt or "Ã " in txt:
        try:
            return txt.encode("latin-1", errors="ignore").decode("utf-8", errors="replace")
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    return txt


def fetch(page: int) -> str | None:
    """Recupere une page, avec cache disque."""
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"page_{page:03d}.html"
    if path.exists():
        return repare_encodage(path.read_text(encoding="utf-8"))

    url = BASE if page == 1 else f"{BASE}?p={page}"
    for tentative in range(3):
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            r.encoding = "utf-8"          # <- corrige le mojibake a la source
            path.write_text(r.text, encoding="utf-8")
            time.sleep(DELAY)
            return r.text
        except requests.RequestException as e:
            print(f"  ! tentative {tentative + 1}/3 : {e}", file=sys.stderr)
            time.sleep(3 * (tentative + 1))
    return None


# --------------------------------------------------------------------------

TYPES_EPISODE = {"episode", "redistribution"}


def hhmmss(secondes) -> str:
    try:
        s = int(secondes)
    except (TypeError, ValueError):
        return ""
    return (f"{s // 3600:d}:{(s % 3600) // 60:02d}:{s % 60:02d}"
            if s >= 3600 else f"{s // 60:d}:{s % 60:02d}")


def parse_page(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    episodes = []

    for carte in soup.select("div.CardSide"):
        type_ = (carte.get("type") or "").strip()
        if type_ not in TYPES_EPISODE:
            continue                      # ecarte les cartes "serie" et "personne"

        lien = carte.select_one("p.title a")
        if not lien or not lien.get("href"):
            continue

        sub = carte.select_one("p.subtext")
        ts = carte.get("startdate")
        date_iso = ""
        if ts and str(ts).isdigit():
            date_iso = dt.datetime.fromtimestamp(
                int(ts), dt.timezone.utc).strftime("%Y-%m-%d")

        href = lien["href"]
        episodes.append({
            "date": date_iso,
            "titre": lien.get("aria-label") or lien.get_text(" ", strip=True),
            "resume": sub.get_text(" ", strip=True) if sub else "",
            "type": type_,
            "duree": hhmmss(carte.get("duration")),
            "duree_sec": carte.get("duration") or "",
            "url": href if href.startswith("http")
                   else "https://www.radiofrance.fr" + href,
        })
    return episodes


def parse_series(html: str) -> list[dict]:
    """Bonus : recense les series (cycles d'episodes) reperees au passage."""
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for a in soup.select("div.CardSide p.title a[href*='/serie-']"):
        out.append({
            "titre": a.get("aria-label") or a.get_text(" ", strip=True),
            "url": "https://www.radiofrance.fr" + a["href"],
        })
    return out


# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", nargs=2, type=int, metavar=("DEB", "FIN"),
                    default=[1, 200])
    args = ap.parse_args()

    par_url: dict[str, dict] = {}
    series: dict[str, dict] = {}
    vides = 0

    for page in range(args.pages[0], args.pages[1] + 1):
        html = fetch(page)
        if html is None:
            print(f"Page {page} : inaccessible, arret.")
            break

        eps = parse_page(html)
        for s in parse_series(html):
            series[s["url"]] = s

        nouveaux = 0
        for e in eps:
            ancien = par_url.get(e["url"])
            if ancien is None:
                par_url[e["url"]] = e
                nouveaux += 1
            else:
                # on garde la diffusion originale plutot que la rediffusion,
                # et a defaut la date la plus ancienne
                if (ancien["type"] == "redistribution" and e["type"] == "episode") \
                   or (e["date"] and (not ancien["date"] or e["date"] < ancien["date"])):
                    par_url[e["url"]] = e

        print(f"Page {page:3d} : {len(eps):3d} cartes, {nouveaux:3d} nouveaux "
              f"— total {len(par_url)}")

        if not eps:
            vides += 1
            if vides >= 2:
                print("Deux pages sans episode : fin de la pagination.")
                break
        else:
            vides = 0

    if not par_url:
        print("\nAucun episode extrait. Verifie BASE et le contenu de cache/.")
        return

    lignes = sorted(par_url.values(), key=lambda e: e["date"] or "0000", reverse=True)
    champs = ["date", "titre", "resume", "type", "duree", "duree_sec", "url"]
    with OUT.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=champs, extrasaction="ignore")
        w.writeheader()
        w.writerows(lignes)

    if series:
        with Path("series.csv").open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["titre", "url"])
            w.writeheader()
            w.writerows(sorted(series.values(), key=lambda s: s["titre"]))

    avec_resume = sum(1 for e in lignes if e["resume"])
    orig = sum(1 for e in lignes if e["type"] == "episode")
    print(f"\n{len(lignes)} episodes -> {OUT.resolve()}")
    print(f"   dont {avec_resume} avec resume, {orig} diffusions originales")
    print(f"   periode : {lignes[-1]['date']} -> {lignes[0]['date']}")
    if series:
        print(f"{len(series)} series -> series.csv")


if __name__ == "__main__":
    main()
