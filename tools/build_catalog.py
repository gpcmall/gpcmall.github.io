#!/usr/bin/env python3
"""Build static, crawlable catalog pages (catalog/*.html), llms-full.txt and sitemap.xml
from data/*.json. Run from the repo root after any product data change:
    python3 tools/build_catalog.py
"""
import json, html, os, datetime, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://gpcmall.com'
PER = 250
CATS = [("printing", "Custom Signs & Printing"), ("container", "Container"), ("greenery", "Interior Greenery"),
        ("furniture", "GSA Furniture"), ("office", "Office Supplies"), ("toner", "Ink & Toner"),
        ("safety", "Safety & PPE"), ("it", "IT & Electronics"), ("industrial", "Industrial & Tools"), ("motorpool", "Motor Pool"),
        ("indfurn", "Industrial Furniture"), ("medical", "Medical & Water Testing"),
        ("events", "Events, Fitness & Rentals")]
BLURB = {
    "printing": "Custom signs, banners, unit coins, plaques, decals and printed items made to order in Korea.",
    "container": "Storage and office containers delivered and set on site.",
    "greenery": "Artificial plants, trees and planter displays for lobbies and offices, installed on site.",
    "furniture": "GSA office furniture: desks, chairs, conference tables, storage, lockers, lecterns and control-room consoles.",
    "office": "Office supplies, paper, filing, breakroom appliances and everyday supplies for USFK units.",
    "toner": "Ink and toner cartridges for HP, Canon, Brother, Samsung and other printers, OEM and compatible.",
    "safety": "Safety gear and PPE: ladders, spill kits, flammable cabinets, AEDs, fire extinguishers, signs and labels.",
    "it": "IT and electronics: monitors, TVs, shredders, cables, networking and accessories.",
    "industrial": "Tools, material handling, hand carts, utility vehicles and maintenance supplies.",
    "motorpool": "Motor pool and vehicle maintenance equipment: GRACO oil and grease pumps, hose reels, oil meters, used-oil drains, DEF dispensers, shop lube system installation and vehicle maintenance supplies.",
    "indfurn": "Industrial furniture: workbenches, tool cabinets, shelving, hazardous material cabinets.",
    "medical": "AEDs and cabinets, first aid and water testing supplies.",
    "events": "Event, recreation and fitness equipment, arcade and game machines, rentals.",
}
TODAY = datetime.date.today().isoformat()
e = lambda s: html.escape(str(s or ''), quote=True)

CSS = ("body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',sans-serif;background:#F7F6F2;color:#16181D;line-height:1.55}"
       "header{background:#12233D;color:#F7F6F2;padding:14px 24px}header a{color:#F7F6F2;text-decoration:none;font-weight:700;letter-spacing:.04em}"
       "main{max-width:1100px;margin:0 auto;padding:28px 20px 60px}h1{font-size:28px;margin:0 0 6px}p.lead{color:#3E434C;margin:0 0 18px}"
       "nav.cats a,nav.pg a{display:inline-block;margin:0 10px 8px 0}.item{display:flex;gap:14px;padding:14px 0;border-top:1px solid #DAD7CE}"
       ".item img{width:96px;height:96px;object-fit:contain;background:#fff;flex:none}.item h2{font-size:16px;margin:0 0 4px}"
       ".item p{margin:0;font-size:14px;color:#3E434C}.code{font-family:monospace;color:#8A5410;font-size:13px}"
       "a{color:#8A5410}footer{max-width:1100px;margin:0 auto;padding:20px;font-size:13px;color:#5B6B82}")

FOOT = ('<footer>Supply Run (gpcmall.com) is operated by Happy Trading Co., Ltd., Korea (Business No. 853-88-01089, SAM UEI ERKYUTEUJ678, CAGE 109HF). '
        'Prices are quoted on request; VAT-exempt quotes with Form 889 for GPC card holders. Not affiliated with or endorsed by the U.S. Government or DoD. '
        '<a href="/privacy.html">Privacy &amp; Terms</a> · <a href="mailto:sales@gpcmall.com">sales@gpcmall.com</a></footer>')


def page(title, desc, canon, body, ld):
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canon}">'
            '<link rel="icon" href="/favicon.svg" type="image/svg+xml">'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>'
            f'<style>{CSS}</style></head><body><header><a href="/">SUPPLY RUN · gpcmall.com</a></header><main>{body}</main>{FOOT}</body></html>')


def main():
    os.makedirs(os.path.join(ROOT, 'catalog'), exist_ok=True)
    for f in os.listdir(os.path.join(ROOT, 'catalog')):
        if f.endswith('.html'):
            os.remove(os.path.join(ROOT, 'catalog', f))
    urls, llm, counts = [], [], {}
    catnav = ' '.join(f'<a href="/catalog/{s}.html">{e(t)}</a>' for s, t in CATS)
    for slug, name in CATS:
        items = [x for x in json.load(open(os.path.join(ROOT, 'data', slug + '.json')))
                 if x.get('i') and 'nophoto' not in x['i']]
        counts[slug] = len(items)
        pages = max(1, -(-len(items) // PER))
        llm.append(f'\n## {name} ({len(items)} items)\n')
        for pi in range(pages):
            chunk = items[pi * PER:(pi + 1) * PER]
            fn = f'{slug}.html' if pi == 0 else f'{slug}-{pi + 1}.html'
            canon = f'{SITE}/catalog/{fn}'
            urls.append(canon)
            rows = []
            for x in chunk:
                spec = ' '.join(s.strip() for s in (x.get('s') or '').split(' · ') if s.strip())
                spec = spec if len(spec) < 600 else spec[:597] + '…'
                brand = f' · Brand: {e(x["b"])}' if x.get('b') else ''
                rows.append(f'<div class="item" id="{e(x["c"])}"><img src="/{e(x["i"].replace("img/products/", "img/products/t/"))}" alt="{e(x["n"])}" loading="lazy" width="96" height="96">'
                            f'<div><h2>{e(x["n"])}</h2><p><span class="code">{e(x["c"])}</span>{brand} · Unit: {e(x.get("u", "EA"))}</p>'
                            f'<p>{e(spec)}</p><p><a href="/products.html?q={e(x["c"])}">Add to quote</a></p></div></div>')
                llm.append(f'- {x["c"]}: {x["n"]}' + (f' — {spec[:200]}' if spec else ''))
            pg = ''
            if pages > 1:
                pg = '<nav class="pg">Page: ' + ' '.join(
                    (f'<b>{k + 1}</b>' if k == pi else f'<a href="/catalog/{slug if k == 0 else f"{slug}-{k + 1}"}.html">{k + 1}</a>')
                    for k in range(pages)) + '</nav>'
            title = f'{name} for USFK units in Korea' + (f' – page {pi + 1}' if pi else '') + ' | Supply Run'
            desc = f'{BLURB[slug]} {len(items)} items. VAT-exempt GPC quotes with Form 889, delivered to every USFK base in Korea.'
            body = (f'<p><a href="/catalog/">Catalog</a> › {e(name)}</p><h1>{e(name)}</h1><p class="lead">{e(BLURB[slug])} '
                    f'{len(items)} items. Request a VAT-exempt quote for your Government Purchase Card (GPC); we deliver to Camp Humphreys, Osan, Kunsan, Camp Casey, Daegu, Busan and every other USFK installation.</p>'
                    f'<nav class="cats">{catnav}</nav>{pg}{"".join(rows)}{pg}')
            ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": name, "url": canon,
                  "isPartOf": {"@type": "WebSite", "name": "Supply Run", "url": SITE + '/'},
                  "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
                      {"@type": "ListItem", "position": 1, "name": "Catalog", "item": SITE + '/catalog/'},
                      {"@type": "ListItem", "position": 2, "name": name, "item": canon}]},
                  "mainEntity": {"@type": "ItemList", "numberOfItems": len(chunk), "itemListElement": [
                      {"@type": "ListItem", "position": n + 1, "name": x['n'], "url": f'{canon}#{x["c"]}'} for n, x in enumerate(chunk)]}}
            open(os.path.join(ROOT, 'catalog', fn), 'w').write(page(title, desc, canon, body, ld))
    total = sum(counts.values())
    lis = ''.join(f'<li><a href="/catalog/{s}.html">{e(t)}</a> ({counts[s]}) – {e(BLURB[s])}</li>' for s, t in CATS)
    body = (f'<h1>Supply Run product catalog</h1><p class="lead">{total} products for U.S. Forces Korea units, '
            'quoted VAT-exempt for Government Purchase Card holders and delivered to every USFK base in Korea. '
            'Use the <a href="/products.html">interactive catalog</a> to build a quote list.</p><ul>' + lis + '</ul>')
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Supply Run product catalog", "url": SITE + '/catalog/'}
    open(os.path.join(ROOT, 'catalog', 'index.html'), 'w').write(
        page('Product catalog – USFK supplies, GSA furniture, toner, safety | Supply Run',
             f'Full text catalog of {total} products for USFK units in Korea, quoted VAT-exempt for GPC card holders.',
             SITE + '/catalog/', body, ld))
    # llms-full.txt
    head = open(os.path.join(ROOT, 'llms.txt')).read().strip()
    open(os.path.join(ROOT, 'llms-full.txt'), 'w').write(head + '\n\n# Full product list\n' + '\n'.join(llm) + '\n')
    # sitemap
    core = [(SITE + '/', '1.0'), (SITE + '/products.html', '0.9'), (SITE + '/catalog/', '0.9'), (SITE + '/privacy.html', '0.3')]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, p in core:
        sm.append(f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>{p}</priority></url>')
    for u in urls:
        sm.append(f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>0.7</priority></url>')
    sm.append('</urlset>')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('\n'.join(sm) + '\n')
    print('pages', len(urls) + 1, 'items', total)


if __name__ == '__main__':
    main()
