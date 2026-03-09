import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://www.aziende.it/lombardia/como/41"

def estrai_pagina(url: str):
    resp = httpx.get(url, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    aziende = []

    cards = soup.select(".scheda, .card, .azienda")
    for c in cards:
        def get(sel):
            el = c.select_one(sel)
            return el.get_text(strip=True) if el else ""

        ragione = get(".nome, .title, h2")
        piva = get(".piva, .partita-iva")
        tel = get(".tel, .telefono")
        indirizzo = get(".indirizzo, .address")
        comune = get(".comune, .city")
        provincia = "CO"

        link = c.select_one("a")
        url_scheda = urljoin(url, link["href"]) if link and link.has_attr("href") else ""

        aziende.append({
            "ragione_sociale": ragione,
            "piva": piva,
            "telefono": tel,
            "provincia": provincia,
            "comune": comune,
            "indirizzo": indirizzo,
            "url": url_scheda,
        })

    next_link = soup.select_one("a.next, a[rel='next']")
    next_url = urljoin(url, next_link["href"]) if next_link and next_link.has_attr("href") else None

    return aziende, next_url


def estrai_tutte_le_pagine():
    url = BASE_URL
    tutte = []
    visti = set()

    while url:
        aziende, next_url = estrai_pagina(url)
        for a in aziende:
            key = (a["ragione_sociale"], a["piva"], a["telefono"])
            if key not in visti:
                visti.add(key)
                tutte.append(a)
        url = next_url

    return tutte


def to_csv(aziende):
    righe = ["ragione_sociale,piva,telefono,provincia,comune,indirizzo,url"]

    def clean(s: str) -> str:
        s = (s or "").replace('"', '""')
        if "," in s or '"' in s:
            return f'"{s}"'
        return s

    for a in aziende:
        riga = ",".join([
            clean(a["ragione_sociale"]),
            clean(a["piva"]),
            clean(a["telefono"]),
            clean(a["provincia"]),
            clean(a["comune"]),
            clean(a["indirizzo"]),
            clean(a["url"]),
        ])
        righe.append(riga)

    return "\n".join(righe)
