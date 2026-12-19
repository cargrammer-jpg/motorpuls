# Motorpuls

Motorpuls är en svensk bilnyhetssajt: https://motorpuls.se

Sajten är statisk HTML, CSS och JavaScript och publiceras med GitHub Pages från `main`.

## Bygga

Artiklar ligger som markdown med YAML-front matter i `content/articles/`. `build.py` genererar:

- `index.html` (startsidan, de 36 nyaste artiklarna, nyast först)
- `arkiv/index.html` (hela arkivet på `/arkiv/`, alla publicerade artiklar)
- `artikel/<slug>/index.html` (en sida per artikel, URL `/artikel/<slug>/`)
- `404.html`, `sitemap.xml`, `robots.txt`, `feed.xml` (RSS)
- `feed/<kategori>.xml` (RSS per kategori, plus `feed/sverige.xml` när någon artikel har `sweden: true`)
- `img/og/<slug>.jpg` (delningsbild 1200×630, checka in den tillsammans med artikeln)
- `sitemap-news.xml` (Google News-sitemap, bara artiklar från de senaste två dygnen räknat vid bygget; GitHub Actions bygger om sajten var sjätte timme)
- `om/`, `om/lukas/` och `kontakt/` ur `content/pages/*.md` (om-sidan, författarsidan för Lukas och kontaktsidan)
- `img/ld/<slug>-16x9.jpg`, `-4x3.jpg`, `-1x1.jpg` (bilder för NewsArticle-JSON-LD, checka in dem som `img/og/`; skapas inte om huvudbildens licens förbjuder beskärning)

### Google Nyheter och Discover

Artiklarna har NewsArticle-JSON-LD (författare med länk till `/om/lukas/`, utgivare med logotyp, bilder i 16:9, 4:3 och 1:1),
`<meta name="robots" content="max-image-preview:large">` och en synlig byline med publiceringsdatum och, om fältet `updated`
finns, "Uppdaterad <datum>". För Search Console-verifiering med HTML-tagg: sätt `GOOGLE_SITE_VERIFICATION` i `build.py`
till koden från Search Console, då hamnar taggen på startsidan.

Kräver Python 3.12 eller senare (build.py använder bland annat nästlade citattecken i f-strängar).

```
python3 -m venv .venv && .venv/bin/pip install markdown pyyaml pillow
.venv/bin/python build.py
```

### Populärt just nu

Startsidans "Populärt just nu" läser `data/popular.json` (artiklar i ordning efter sidvisningar). Uppdatera den med
`.venv/bin/python tools/update_popular.py` (senaste 7 dygnen, dygnsgränser i Europe/Stockholm).

`--source auto` (standard) frågar självhostad Umami när `UMAMI_URL`, `UMAMI_USERNAME` och `UMAMI_PASSWORD` är satta,
fönstret börjar 2026-11-07 eller senare och minst två `/artikel/`-sidor kommer tillbaka. Annars används Cloudflare
Web Analytics (`CLOUDFLARE_ANALYTICS_TOKEN`, Account Analytics: Read). `--source umami` och `--source cloudflare`
tvingar respektive källa. Lösenord och token skrivs aldrig ut. Saknas filen fylls rutan med de senaste artiklarna.

### RSS

`feed.xml` har alla artiklar, `feed/<kategori>.xml` bara en kategori (RSS 2.0, samma ordning som startsidan). Alla sidor har
`<link rel="alternate" type="application/rss+xml">` till `feed.xml`. Startsidan listar även kategoriflödena och varje artikel sitt
kategoriflöde. Sidfoten har länken RSS (ikon + text) och RSS per kategori. Artiklar slutar med raden "Prenumerera via RSS".
Varje item har delningsbilden (1200×630 JPEG) som `<enclosure>` och `<media:content>` (namnrymden Media RSS).
Ämnessidorna (`/elbil/`, `/sportbil/`, `/motorsport/`, `/bransle/`, `/tesla/`) och `/sverige/` (artiklar med `sweden: true`)
har raden "Prenumerera via RSS" med sitt eget flöde. Ämnesraden under sidhuvudet länkar till ämnessidorna och nyhetsbrevsrutan
(`SECTION_NAV` i build.py).

### Push-rutan (förhandsvisning, av i produktion)

Feature-flaggan `PUSH_BOX` i build.py är av. Förhandsbygge med rutan: `MOTORPULS_PUSH=1 .venv/bin/python build.py --out _preview`
(fungerar bara med `--out`; projektroten byggs om utan rutan efteråt). Visa rutan direkt med `?push=visa`, iPhone-tipset med `?push=ios`.
Källor i `push/` (push.js, push.css, sw.js), backend-utkast i `supabase/` (inte kört). Med flaggan av stoppar bygget om något av
push finns i utdata. Se `DESIGN.md` (Push-rutan) och `supabase/README.md`.

### Publicering

GitHub Pages byggs av GitHub Actions (`.github/workflows/pages.yml`). Vid varje push till `main`, och var sjätte timme, körs
`python build.py --out _site`, och bara den publika delen publiceras: genererade sidor, `css/`, `js/`, `fonts/`, `img/`, `favicon/` och `CNAME`.
`build.py`, `content/`, `DESIGN.md`, `brand/` och `drafts/` hamnar inte på sajten. Bygget skapar också bilder som saknas
(WebP-varianter, `img/og/<slug>.jpg`) och kontrollerar att alla lokala länkar finns. Pull requests byggs och kontrolleras men publiceras inte.
Det genererade resultatet i roten checkas fortfarande in som förut (`.venv/bin/python build.py`), så det går att granska i diffar.
Beroenden med fasta versioner finns i `requirements.txt`.

Valfria fält i front matter (se kommentaren överst i `build.py` och `DESIGN.md`, Artikelmall v2):

```yaml
summary:
  - "Valhalla Spider har samma drivlina som kupén: 1 079 hk."
  - "Leveranserna börjar tredje kvartalet 2027."
images:
  - src: valhalla-spider-fram.jpg        # letas i drafts/img/<slug>/, eller relativ/absolut sökväg
    alt: "Valhalla Spider snett framifrån med taket av"
    credit: "Foto: Aston Martin"
    license: "Pressbild, endast redaktionell användning"
    caption: "Valfri bildtext"           # valfritt
sweden: true                           # valfritt: nyheten gäller Sverige (tas med i feed/sverige.xml)
seo_title: "Kort titel för fliken och Google"  # valfritt: <title> när rubriken är längre än ca 48 tecken
```

`<title>` kapas aldrig med "…". Ryms inte rubriken med " · Motorpuls" inom 60 tecken används `seo_title` (eller delen före
": " om den räcker), annars varnar bygget. Rubriken på sidan (h1), og:title och RSS är oförändrade. Skriv `date` med klockslag
(`2026-10-31T07:30:00+01:00`); ett datum utan tid blir 00:00 svensk tid i JSON-LD och sitemaps.

`css/site.css` bäddas in i varje sida (`<style>` i `<head>`, se `inline_css` i build.py) så att sidan inte väntar på en css-fil.
Filen är fortfarande källan och publiceras som förut.

`sweden: true` tar med artikeln i `feed/sverige.xml`. Ingen flagga ritas på bilderna. Utelämnat eller `false`
betyder att artikeln inte ingår i det flödet. Sidhuvudets flagga bredvid logotypen är oförändrad.

Bilderna kopieras till `img/articles/<slug>/` och får WebP-versioner (1600, 1200, 800 och 400 px bred, kvalitet 76, ingen beskärning).
Den första blir huvudbild (och beskärs till delningsbilden `img/og/<slug>.jpg`), fler bilder blir ett bildspel. En rad med bara `{{bild 2}}`
(eller 3, 4 ...) i brödtexten visar den bilden just där i texten i stället för i bildspelet. Fria licenser visas i bildtexten:
krediten länkar till `credit_url` och `license_name` länkar till `license_url` (t.ex. https://creativecommons.org/licenses/by-sa/4.0/).
Checka in `img/articles/<slug>/` tillsammans med artikeln.
Det äldre fältet `image` (en URL, med `image_credit`) laddas ned till `img/articles/<slug>.webp` som förut.

## Nyhetsbrev i sidfoten (förhandsvisning)

Feature-flaggan `NEWSLETTER_BOX` i build.py är av. Förhandsbygge med rutan: `MOTORPULS_NYHETSBREV=1 .venv/bin/python build.py --out _preview`
(bara med `--out`, projektroten byggs om utan rutan). Källor i `nyhetsbrev/` (nyhetsbrev.css, nyhetsbrev.js, nyhetsbrev-sida.js). Med flaggan av stoppar
bygget om något av nyhetsbrevet finns i utdata. Anmälan går till edge-funktionen `newsletter-subscribe` med dubbel bekräftelse
och utskick via Resend (se `supabase/README.md`). Med flaggan på byggs också `/integritet/`, `/prenumeration/bekrafta/` och
`/prenumeration/avsluta/`. Ingen kontaktadress visas på sajten.

Sidorna har tills vidare `<meta name="robots" content="noindex">`.
