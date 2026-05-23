# -*- coding: utf-8 -*-
"""
Baixa splash arts BASE (não-skin) de cada região:
  1. Splash atual (Community Dragon - splash_uncentered_0)
  2. Loading screen art atual (Community Dragon - LoadScreen)
  3. Splash legacy (pre-VGU) via Fandom Wiki API
  4. Loading screen legacy (pre-VGU) via Fandom Wiki API

Uso:
    python scrape_splashes.py
"""
import json
import os
import urllib.parse
import urllib.request
import urllib.error


DATASET = "splasharts"

CDRAGON = "https://raw.communitydragon.org/latest/plugins/rcp-be-lol-game-data/global/default"
CHAMPION_SUMMARY = f"{CDRAGON}/v1/champion-summary.json"

SPLASH_URL = (
    f"{CDRAGON}/assets/characters/{{alias_lower}}/skins/base/images/"
    f"{{alias_lower}}_splash_uncentered_0.jpg"
)
LOADSCREEN_URL = (
    f"{CDRAGON}/assets/characters/{{alias_lower}}/skins/base/"
    f"{{alias_lower}}loadscreen.jpg"
)

WIKI_API = "https://leagueoflegends.fandom.com/api.php"


# Mapeamento de campeões -> região primária (lore-based).
CHAMPION_REGIONS = {
    "bandle-city": [
        "Corki", "Heimerdinger", "Kled", "Lulu", "Poppy",
        "Rumble", "Teemo", "Tristana", "Veigar", "Vex", "Yuumi"
    ],
    "bilgewater": [
        "Fizz", "Gangplank", "Graves", "Illaoi", "MissFortune",
        "Nautilus", "Nilah", "Pyke", "TahmKench", "TwistedFate"
    ],
    "demacia": [
        "Fiora", "Galio", "Garen", "JarvanIV", "Kayle", "Lucian",
        "Lux", "Morgana", "Quinn", "Shyvana", "Sona", "Sylas",
        "Vayne", "XinZhao"
    ],
    "freljord": [
        "Anivia", "Ashe", "Braum", "Gnar", "Gragas", "Lissandra",
        "Nunu", "Olaf", "Ornn", "Sejuani", "Trundle", "Tryndamere",
        "Udyr", "Volibear"
    ],
    "ionia": [
        "Ahri", "Akali", "Hwei", "Irelia", "Jhin", "Karma", "Kayn",
        "Kennen", "LeeSin", "Lillia", "MasterYi", "MonkeyKing",
        "Rakan", "Sett", "Shen", "Syndra", "Varus", "Xayah",
        "Yasuo", "Yone", "Zed"
    ],
    "ixtal": [
        "Malphite", "Milio", "Neeko", "Nidalee", "Qiyana", "Rengar",
        "Zyra"
    ],
    "mount-targon": [
        "Aphelios", "AurelionSol", "Diana", "Leona", "Pantheon",
        "Soraka", "Taric", "Zoe"
    ],
    "noxus": [
        "Ambessa", "Briar", "Cassiopeia", "Darius", "Draven",
        "Katarina", "Leblanc", "Mordekaiser", "Rell", "Riven",
        "Samira", "Sion", "Swain", "Talon", "Vladimir"
    ],
    "piltover": [
        "Caitlyn", "Camille", "Ezreal", "Jayce", "Orianna",
        "Seraphine", "Vi"
    ],
    "shadow-isles": [
        "Elise", "Evelynn", "Gwen", "Hecarim", "Kalista", "Karthus",
        "Maokai", "Senna", "Thresh", "Viego", "Yorick"
    ],
    "shurima": [
        "Akshan", "Amumu", "Azir", "KSante", "Naafiri", "Nasus",
        "Rammus", "Renekton", "Sivir", "Skarner", "Taliyah", "Xerath"
    ],
    "void": [
        "Belveth", "Chogath", "Kaisa", "Kassadin", "Khazix",
        "KogMaw", "Malzahar", "RekSai", "Velkoz"
    ],
    "zaun": [
        "Blitzcrank", "DrMundo", "Ekko", "Janna", "Jinx", "Renata",
        "Singed", "Twitch", "Urgot", "Viktor", "Warwick", "Zac",
        "Zeri", "Ziggs"
    ]
}


# Override: alias -> nome no Wiki Fandom (com underscores).
# Vazios sao deduzidos automaticamente a partir do `name` do CDragon.
WIKI_NAME_OVERRIDES = {
    "MonkeyKing": "Wukong"
}


HEADERS = {"User-Agent": "Mozilla/5.0"}


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def fetch_json(url):
    return json.loads(fetch(url))


def build_alias_index():
    """{alias_lower: (alias_canonico, name)} a partir do champion-summary."""
    data = fetch_json(CHAMPION_SUMMARY)
    index = {}
    for c in data:
        alias = c.get("alias")
        name = c.get("name")
        if alias and alias != "None":
            index[alias.lower()] = (alias, name)
    return index


def wiki_prefix(alias, name):
    if alias in WIKI_NAME_OVERRIDES:
        return WIKI_NAME_OVERRIDES[alias].replace(" ", "_")
    # Wiki convention: nome com espacos virando underscores
    return name.replace(" ", "_")


def find_legacy_files(wiki_name):
    """Procura no Wiki os arquivos *_OriginalSkin_old.jpg e *_OriginalLoading_old.jpg."""
    params = {
        "action": "query",
        "list": "allimages",
        "aiprefix": f"{wiki_name}_Original",
        "format": "json",
        "ailimit": "50"
    }
    url = f"{WIKI_API}?{urllib.parse.urlencode(params)}"
    try:
        data = fetch_json(url)
    except Exception:
        return {}

    found = {}
    for img in data.get("query", {}).get("allimages", []):
        fname = img["name"]
        if fname == f"{wiki_name}_OriginalSkin_old.jpg":
            found["legacy_splash"] = img["url"]
        elif fname == f"{wiki_name}_OriginalLoading_old.jpg":
            found["legacy_loading"] = img["url"]
    return found


def download(url, dest):
    blob = fetch(url)
    if len(blob) < 1000:  # Provavel placeholder/erro silencioso
        raise ValueError(f"resposta pequena demais ({len(blob)} bytes)")
    with open(dest, "wb") as f:
        f.write(blob)


def main():
    print("Buscando lista canonica de campeoes no Community Dragon...")
    alias_index = build_alias_index()
    print(f"Total de campeoes: {len(alias_index)}\n")

    added = {"splash": 0, "loading": 0, "legacy_splash": 0, "legacy_loading": 0}
    skipped = 0
    failed = []

    for region, champs in CHAMPION_REGIONS.items():
        region_dir = os.path.join(DATASET, region)
        os.makedirs(region_dir, exist_ok=True)

        existing = {f.lower() for f in os.listdir(region_dir)}

        for champ in champs:
            entry = alias_index.get(champ.lower())
            if entry is None:
                failed.append((region, champ, "alias-nao-encontrado"))
                continue
            alias, name = entry

            # 1. Splash base
            fname = f"{alias}.jpg"
            if fname.lower() not in existing:
                try:
                    download(SPLASH_URL.format(alias_lower=alias.lower()),
                             os.path.join(region_dir, fname))
                    print(f"  + splash       {region}/{fname}")
                    added["splash"] += 1
                except Exception as e:
                    failed.append((region, fname, f"splash: {e}"))
            else:
                skipped += 1

            # 2. Loading screen atual
            fname = f"{alias}_loading.jpg"
            if fname.lower() not in existing:
                try:
                    download(LOADSCREEN_URL.format(alias_lower=alias.lower()),
                             os.path.join(region_dir, fname))
                    print(f"  + loading      {region}/{fname}")
                    added["loading"] += 1
                except Exception as e:
                    failed.append((region, fname, f"loading: {e}"))
            else:
                skipped += 1

            # 3/4. VGU legacy
            wname = wiki_prefix(alias, name)
            legacy = find_legacy_files(wname)

            if "legacy_splash" in legacy:
                fname = f"{alias}_old.jpg"
                if fname.lower() not in existing:
                    try:
                        download(legacy["legacy_splash"],
                                 os.path.join(region_dir, fname))
                        print(f"  + legacy-spl   {region}/{fname}")
                        added["legacy_splash"] += 1
                    except Exception as e:
                        failed.append((region, fname, f"legacy splash: {e}"))

            if "legacy_loading" in legacy:
                fname = f"{alias}_loading_old.jpg"
                if fname.lower() not in existing:
                    try:
                        download(legacy["legacy_loading"],
                                 os.path.join(region_dir, fname))
                        print(f"  + legacy-load  {region}/{fname}")
                        added["legacy_loading"] += 1
                    except Exception as e:
                        failed.append((region, fname, f"legacy loading: {e}"))

    print(f"\nResumo:")
    for k, v in added.items():
        print(f"  {k}: {v}")
    print(f"  ja existentes: {skipped}")
    print(f"  falhas: {len(failed)}")
    for region, fname, why in failed:
        print(f"    - {region}/{fname}: {why}")


if __name__ == "__main__":
    main()
