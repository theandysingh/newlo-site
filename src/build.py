"""Builds the Newlo site into dist/. Run: python3 src/build.py

Static site, no database, no CMS. Every page is a function below; content lives in src/data.py.
"""
import datetime as dt
import hashlib
import html
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from data import REGIONS, TYPES, LISTINGS, GUIDES, FAQS, DEV_STATS  # noqa: E402
import urllib.request  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PUB, DIST = ROOT / 'public', ROOT / 'dist'
SITE = 'https://newlo.com.au'
EMAIL = 'hello@newlo.com.au'

# While False the whole site is noindex and robots.txt blocks crawlers. Flip to True at launch.
LAUNCHED = False

# "Today" for NEW badges and New This Week. Uses Melbourne time so a build late at night counts the right day.
TODAY = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=11)).date()
NEW_DAYS = 7

NAV = [('Browse', '/browse/'), ('Newlo Match', '/match/'), ("What's New", '/whats-new/'),
       ('For Developers', '/developers/'), ('About', '/about/'), ('Contact', '/contact/')]
SOCIAL = [('Instagram', 'https://www.instagram.com/newlo.au'), ('Facebook', 'https://www.facebook.com/newlo.au'),
          ('TikTok', 'https://www.tiktok.com/@newlo.au')]
ICONS = {
    'Instagram': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1" fill="currentColor" stroke="none"/></svg>',
    'Facebook': '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M13.5 21v-7.5h2.5l.4-3h-2.9V8.6c0-.9.3-1.5 1.5-1.5h1.5V4.4c-.3 0-1.2-.1-2.2-.1-2.2 0-3.7 1.3-3.7 3.8v2.4H8v3h2.6V21h2.9z"/></svg>',
    'TikTok': '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M16.6 3h-3v12.2a2.7 2.7 0 1 1-2.7-2.7c.3 0 .5 0 .8.1V9.5a5.8 5.8 0 1 0 4.9 5.7V9.2a7.4 7.4 0 0 0 4.4 1.4V7.6a4.4 4.4 0 0 1-4.4-4.6z"/></svg>',
}

e = html.escape


def ver(path):
    return hashlib.md5((PUB / path).read_bytes()).hexdigest()[:8]


def money(n):
    return f'${n:,.0f}'


def date_long(s):
    d = dt.date.fromisoformat(s)
    return f'{d.day} {d:%B %Y}'


def quarter(s):
    d = dt.date.fromisoformat(s)
    return f'Q{(d.month - 1) // 3 + 1} {d.year}'


def month(s):
    return dt.date.fromisoformat(s + '-01').strftime('%B %Y')


def nice_num(n):
    return f'{n:g}'


def month_short(ym):
    return dt.date.fromisoformat(ym + '-01').strftime('%b %Y')


# Listing photos live on Kenekt's image server. The build downloads each one into dist/img/k/ (GitHub's deploy
# runner can reach it). If a download fails, the page falls back to Kenekt's own image URL so nothing breaks.
IMGIX = 'https://ken-prod-images.imgix.net/'
GOT = set()


def fetch_photos():
    keys = {k for l in LISTINGS for k in l['photos'] + [l['floorplan']] + l.get('estate_photos', [])}
    out = DIST / 'img' / 'k'
    out.mkdir(parents=True, exist_ok=True)
    for k in sorted(keys):
        for w in (1600, 800):
            dest = out / f'{k}-{w}.webp'
            try:
                req = urllib.request.Request(f'{IMGIX}{k}?w={w}&fm=webp&q=72&fit=max', headers={'User-Agent': 'newlo-build'})
                dest.write_bytes(urllib.request.urlopen(req, timeout=20).read())
                GOT.add((k, w))
            except Exception:
                pass
    return len(GOT), len(keys) * 2


def photo(k, w=1600):
    return f'/img/k/{k}-{w}.webp' if (k, w) in GOT else f'{IMGIX}{k}?w={w}&fm=webp&q=72&fit=max'


def title(l):
    if l.get('kind'):
        return f"{l['beds']}-bed {l['kind']} & land"
    return f"{l['beds']}-bed house & land" if l['type'] == 'house-land' else f"{l['beds']}-bed {TYPES[l['type']].lower()}"


def land_done(l):
    return l['land_reg'] in ('Titled', 'Registered')


def reg_text(l, long=False):
    r = l['land_reg']
    if land_done(l):
        return r
    if r.startswith('Q'):
        return r
    return month(r) if long else month_short(r)


def timing(l):
    if l.get('settles'):
        return f"Settles &middot; {quarter(l['settles'])}"
    return 'Land titled' if land_done(l) else f"Land reg. est. {reg_text(l)}"


def sort_date(l):
    if l.get('settles'):
        return l['settles']
    r = l['land_reg']
    if land_done(l):
        return '0000-00-00'
    if r.startswith('Q'):
        return f"{r[3:]}-{(int(r[1]) - 1) * 3 + 1:02d}-01"
    return r + '-01'


def is_new(l):
    return 0 <= (TODAY - dt.date.fromisoformat(l['listed'])).days < NEW_DAYS


SEARCH_ICON = ('<svg width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M21 21L16.66 16.66M19 11a8 8 0 1 1-16 0 8 8 0 0 1 16 0Z" '
               'stroke="#60403D" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')


# ---------- shell ----------

def header(active):
    links = ''.join(f'<a href="{h}"{" aria-current=page" if h == active else ""}>{t}</a>' for t, h in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="hdr"><div class="wrap">
<a class="logo" href="/" aria-label="Newlo home"><img src="/img/logo.svg" alt="Newlo" width="154" height="32"></a>
<nav class="nav" aria-label="Main">{links}<a class="btn" href="/match/">Start your match</a></nav>
<button class="menu-btn" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
</div></header>'''


def footer():
    cols = [('Browse', [('Search homes', '/browse/'), ('Newlo Match', '/match/')] + [(v[0], f'/browse/?region={k}') for k, v in REGIONS.items() if any(l['region'] == k for l in LISTINGS)]),
            ("What's New", [('New This Week', '/whats-new/new-this-week/'), ('New Around Victoria', '/whats-new/new-around-victoria/'), ('New To Know', '/whats-new/new-to-know/')]),
            ('Company', [('About', '/about/'), ('For Developers', '/developers/'), ('Contact', '/contact/')])]
    c = ''.join(f'<div><h4>{t}</h4>' + ''.join(f'<a href="{h}">{e(n)}</a>' for n, h in ls) + '</div>' for t, ls in cols)
    soc = ''.join(f'<a href="{h}" rel="noopener" aria-label="Newlo on {n}" title="{n}">{ICONS[n]}</a>' for n, h in SOCIAL)
    return f'''<footer class="ftr"><div class="wrap">
<div class="ftr-top">
<div><a class="logo" href="/"><img src="/img/logo.svg" alt="Newlo" width="154" height="32"></a><p style="margin-top:18px;max-width:30ch">Victoria's new-build property portal. New builds, told straight.</p></div>
<div class="ftr-cols">{c}</div>
<form data-form data-ok="You're on the list." data-email="{EMAIL}"><h4>Stay informed, stay connected.</h4>
<input type="hidden" name="_form" value="Newsletter"><div class="hp"><input name="company_website" tabindex="-1" autocomplete="off"></div>
<div class="sub"><label class="sr" for="nl">Email</label><input id="nl" type="email" name="email" placeholder="Your email" required><button class="btn" type="submit">Subscribe</button></div>
<p class="form-msg" role="status"></p></form>
</div>
<div class="ftr-bottom"><span>&copy; {TODAY.year} Newlo. All rights reserved. Powered by Thornwick.</span>
<div class="social">{soc}</div>
<span><a href="/privacy/">Privacy</a> &nbsp;|&nbsp; <a href="/terms/">Terms</a> &nbsp;|&nbsp; <a href="/sitemap.xml">Sitemap</a> &nbsp;|&nbsp; <details class="credits"><summary>Site Credits</summary><span>Designed &amp; Developed by <a href="https://fictiv.com.au" rel="noopener">Fictiv</a></span></details></span></div>
</div></footer>'''


def doc(path, title, desc, body, active='', og_img='img/hero-home.webp', extra_head=''):
    url = SITE + path
    robots = '' if LAUNCHED else '<meta name="robots" content="noindex,nofollow">'
    return f'''<!doctype html><html lang="en-AU"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}
<link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="Newlo">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/{og_img}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#fff8f1">
<link rel="preload" href="/fonts/gt-super-display-medium.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/fonts/gt-standard-light.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css?v={ver('css/site.css')}">{extra_head}
</head><body>{header(active)}<main id="main">{body}</main>{footer()}
<script src="/js/site.js?v={ver('js/site.js')}" defer></script></body></html>'''


# ---------- pieces ----------

def card(l, lazy=True):
    reg = REGIONS[l['region']][0]
    new = '<span class="badge">NEW</span>' if is_new(l) else ''
    samp = '<span class="badge sample">Sample</span>' if l.get('sample') else ''
    search = ' '.join([title(l), l['street'], l['suburb'], l['postcode'], reg, TYPES[l['type']], l['project']]).lower()
    return f'''<a class="card rv" href="/homes/{l['slug']}/" data-card data-price="{l['price']}" data-region="{l['region']}" data-type="{l['type']}"
 data-estate="{e(l['project'])}" data-settles="{sort_date(l)}" data-listed="{l['listed']}" data-search="{e(search)}">
<div class="ph"><img src="{photo(l['photos'][0], 800)}" alt="{e(title(l))} at {e(l['street'])}, {e(l['suburb'])}" width="800" height="456"{' loading="lazy"' if lazy else ''}>{new}{samp}</div>
<div class="meta"><h3>{e(l['suburb'])}</h3><p class="where">{e(l['street'])} &middot; {e(l['project'])}</p>
<p class="facts"><span>{l['beds']} bed</span><span>{nice_num(l['baths'])} bath</span><span>{l['cars']} car</span><span>{l['land']:g}m&sup2;</span></p>
<div class="row"><span class="price">{money(l['price'])}</span><span class="pill">{timing(l)}</span></div></div></a>'''


def by_listed(ls):
    return sorted(ls, key=lambda l: l['listed'], reverse=True)


def new_this_week():
    return [l for l in by_listed(LISTINGS) if is_new(l)]


def browse_ui(heading, lede, listings, crumbs=''):
    rc = {k: sum(1 for l in listings if l['region'] == k) for k in REGIONS}
    regions = ''.join(f'<option value="{k}">{e(v[0])} ({rc[k]})</option>' for k, v in REGIONS.items() if rc[k])
    estates = ''.join(f'<option value="{e(x)}">{e(x)}</option>' for x in sorted({l['project'] for l in LISTINGS}))
    present = {l['type'] for l in listings}
    types = ''.join(f'<label class="chip"><input type="checkbox" name="type" value="{k}">{v}</label>' for k, v in TYPES.items() if k in present)
    type_row = f'{type_row}' if len(present) > 1 else ''
    cards = ''.join(card(l) for l in listings)
    return f'''<section class="phead"><div class="wrap">{crumbs}
<h1>{heading}</h1><p class="lede">{lede}</p>
<form class="filters" data-filters role="search">
<div class="f"><label for="f-q">Search</label><input id="f-q" name="q" placeholder="Suburb or keyword"></div>
<div class="f"><label for="f-r">Region</label><select id="f-r" name="region"><option value="">All regions</option>{regions}</select></div>
<div class="f"><span class="flabel">Price range</span><div class="two"><input name="min" inputmode="numeric" placeholder="Min" aria-label="Minimum price"><input name="max" inputmode="numeric" placeholder="Max" aria-label="Maximum price"></div></div>
<div class="f"><label for="f-d">Estate</label><select id="f-d" name="estate"><option value="">All estates</option>{estates}</select></div>
<div class="f f-clear"><button class="btn ghost" type="reset">Clear</button></div>
{type_row}
</form>
<div class="results-bar"><strong data-count aria-live="polite">{len(listings)} homes found</strong>
<label>Sort by <select data-sort><option value="newest">Newest listed</option><option value="price-asc">Price, low to high</option><option value="price-desc">Price, high to low</option><option value="settles">Soonest timing</option></select></label></div>
<div class="grid3" data-listings>{cards}</div>
<p class="empty" data-empty hidden>No homes match those filters. Try widening the price or settlement range.</p>
</div></section>'''


def crumbs(*items):
    out = '<nav class="crumbs" aria-label="Breadcrumb">'
    for i, (t, h) in enumerate(items):
        out += ('<span>/</span>' if i else '') + (f'<a href="{h}">{e(t)}</a>' if h else f'<span style="opacity:1;margin:0">{e(t)}</span>')
    return out + '</nav>'


def enquiry_form(form_name, button='Send enquiry', listing_ref='', ok="Got it - we'll get back to you shortly."):
    ref = (f'<label class="field full"><span>Listing reference</span><input name="listing" value="{e(listing_ref)}" readonly></label>' if listing_ref
           else '')
    return f'''<form class="form" data-form data-ok="{e(ok)}" data-email="{EMAIL}">
<input type="hidden" name="_form" value="{e(form_name)}"><div class="hp"><input name="company_website" tabindex="-1" autocomplete="off"></div>
<label class="field"><span>First name</span><input name="first_name" autocomplete="given-name" required></label>
<label class="field"><span>Last name</span><input name="last_name" autocomplete="family-name" required></label>
<label class="field"><span>Email</span><input type="email" name="email" autocomplete="email" required></label>
<label class="field"><span>Phone</span><input type="tel" name="phone" autocomplete="tel"></label>
{ref}<label class="field full"><span>Your enquiry</span><textarea name="message" required></textarea></label>
<p class="fine">We use your details only to reply to you. See our <a class="link" href="/privacy/">Privacy Policy</a>.</p>
<button class="btn" type="submit">{button}</button><p class="form-msg" role="status"></p></form>'''


# ---------- pages ----------

def page_home():
    nw = new_this_week()[:3] or by_listed(LISTINGS)[:3]
    regs = list(REGIONS.items())
    rcards = ''
    for i, (k, (name, subs, img)) in enumerate(regs):
        n = sum(1 for l in LISTINGS if l['region'] == k)
        tag, href, go = ('a', f' href="/browse/?region={k}"', f'See {n} home{"s" if n != 1 else ""}') if n else ('div', '', 'No listings yet')
        rcards += f'''<{tag} class="region rv{' wide' if i == 0 else ''}{'' if n else ' none'}"{href}><img src="/{img}" alt="" loading="lazy">
<div class="txt"><h3>{e(name)}</h3><p>{e(subs)}</p><span class="go">{go}</span></div></{tag}>'''
    body = f'''<section class="hero"><div class="wrap">
<span class="eyebrow">Victoria &middot; New-build listings</span>
<div class="hero-top"><div>
<h1><span class="rotator" data-rotate="New neighbourhood.|New home.|New address.|New chapter.|New start."><span>New neighbourhood.</span></span></h1>
<p class="lede">Victoria's new-build property portal - honest pricing, real timelines, no spin.</p>
<form class="search" data-search role="search">{SEARCH_ICON}<label class="sr" for="hq">Search by suburb, region, or postcode</label>
<input id="hq" name="q" placeholder="Search by suburb, region, or postcode"><button class="btn" type="submit">Search</button></form>
</div></div>
<div class="hero-img"><img src="/img/hero-home.webp" alt="A finished new-build living room" width="1760" height="721" fetchpriority="high"></div>
</div></section>

<section><div class="wrap">
<div class="shead"><div><span class="eyebrow">Fresh on Newlo</span><h2>New This Week</h2><p class="lede">The latest listings across Victoria, updated as they land.</p></div>
<a class="btn ghost" href="/whats-new/new-this-week/">See all new listings</a></div>
<div class="grid3">{''.join(card(l) for l in nw)}</div></div></section>

<section><div class="wrap">
<div class="shead"><div><span class="eyebrow">Browse by place, not just keyword</span><h2>New Around Victoria</h2><p class="lede">Browse by region - from Melbourne's growth corridors to regional Victoria.</p></div></div>
<div class="regions">{rcards}</div></div></section>

<section><div class="wrap"><div class="block rv">
<span class="eyebrow">Why Newlo</span><h2 style="max-width:16ch">The honest way to buy off-the-plan</h2>
<p class="lede" style="max-width:70ch">Buying something that doesn't exist yet shouldn't mean buying blind. Every listing on Newlo comes with the full price split into land and build, the date that price was last checked, and a plain note on timing. No asterisks.</p>
<div class="points">
<div><span class="n">01 - Timeline</span><h3>Real timelines.</h3><p>Every listing shows its land registration estimate and what could move it.</p></div>
<div><span class="n">02 - Price</span><h3>Real pricing.</h3><p>The full price for that block and design, split into land and build. No "from" figures.</p></div>
<div><span class="n">03 - Developer</span><h3>Real track record.</h3><p>Ask us who's building it and we'll tell you what we know about their past work.</p></div>
</div>
<div class="actions"><a class="btn light" href="/browse/">Browse homes</a><a class="btn outline-light" href="/match/">Start your match</a></div>
</div></div></section>'''
    return doc('/', 'Newlo - Victoria\'s new-build property portal',
               'New-build and off-the-plan homes across Victoria with full pricing split into land and build, and honest timing.', body, '/')


def page_browse():
    body = browse_ui('Browse new-build homes', 'Filter by suburb, region, price and estate.', by_listed(LISTINGS))
    return doc('/browse/', 'Browse new-build homes in Victoria | Newlo',
               'Search new-build and off-the-plan homes across Victoria by region, price, settlement date and builder.', body, '/browse/')


def page_listing(l):
    reg = REGIONS[l['region']][0]
    assert l['build_price'] + l['land_price'] == l['price'], f"{l['slug']}: build + land does not equal price"
    name = f"{title(l)}, {l['street']}, {l['suburb']}"
    specs = [('Bedrooms', l['beds']), ('Bathrooms', nice_num(l['baths'])), ('Garage', l['cars']), ('Storeys', l['storeys']),
             ('House size', f"{l['size']:g}m&sup2;"), ('Land size', f"{l['land']:g}m&sup2;"),
             ('Frontage x depth', f"{l['land_w']:g}m x {l['land_l']:g}m"), ('Estate', e(l['project']))]
    spec = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in specs)
    gallery = l['photos'] + l.get('estate_photos', [])
    n = len(gallery)
    thumbs = ''.join(f'<a href="{photo(k)}" data-lb="{i + 1}" aria-label="View photo {i + 2} of {n}"><img src="{photo(k, 800)}" alt="{e(l["project"])} estate, photo {i + 2}" loading="lazy"></a>'
                     for i, k in enumerate(gallery[1:]))
    rooms = ''.join(f'<tr><td>{e(r)}</td><td>{a:.2f}m&sup2;</td></tr>' for r, a in l.get('rooms', []))
    incl = (f'<h3 style="margin:40px 0 16px;font-size:clamp(22px,1.6vw,28px)">Included, as listed by the supplier</h3><ul class="incl">'
            + ''.join(f'<li>{e(x)}</li>' for x in l['inclusions']) + '</ul>') if l.get('inclusions') else ''
    estate = (f'''<section><span class="eyebrow">About the estate</span><h2>{e(l['project'])}, {e(l['suburb'])}</h2>
<ul class="incl" style="columns:1">{''.join(f'<li>{e(x)}</li>' for x in l['estate'])}</ul>
<p class="note">"Proposed" means planned, not built. Timing for schools, shops, stations and parks is up to the developer, council and government.</p></section>''') if l.get('estate') else ''
    if land_done(l):
        risk = f"The land is {l['land_reg'].lower()}, so building can start once contracts are signed and the builder has a start date. Ask us for the builder's current build time before you sign."
    else:
        risk = "Building usually can't start until the land is registered, and registration dates move. Ask us for the current registration status and the builder's build time before you sign."

    similar = [x for x in by_listed(LISTINGS) if x['slug'] != l['slug'] and x['region'] == l['region']]
    similar += [x for x in by_listed(LISTINGS) if x['slug'] != l['slug'] and x not in similar]
    tags = ('<span class="badge" style="position:static">NEW</span> ' if is_new(l) else '') + \
           f'<span class="pill">{TYPES[l["type"]]}</span> <span class="pill">Price checked {dt.date.fromisoformat(l["verified"]).strftime("%-d %b %Y")}</span>'
    when = (f'<div><dt>Estimated settlement</dt><dd>{date_long(l["settles"])}</dd></div>' if l.get('settles') else
            '<div><dt>Estimated settlement</dt><dd>Ask us - depends on the builder\'s start date</dd></div>')
    schema = json.dumps({'@context': 'https://schema.org', '@type': 'Product', 'name': name, 'image': photo(l['photos'][0]),
                         'offers': {'@type': 'Offer', 'price': l['price'], 'priceCurrency': 'AUD'}})
    body = f'''<section class="phead" style="padding-top:32px"><div class="wrap">
{crumbs(('Browse', '/browse/'), (reg, f'/browse/?region={l["region"]}'), (f"{l['street']}, {l['suburb']}", ''))}
<div class="lhead">
<div class="gallery" data-gallery><a class="main" href="{photo(l['photos'][0])}" data-lb="0" aria-label="View photo 1 of {n}"><img src="{photo(l['photos'][0])}" alt="{e(name)}" width="1600" height="1000" fetchpriority="high"><span class="zoom">{f'View photos ({n})' if n > 1 else 'View larger'}</span></a>
{f'<div class="thumbs">{thumbs}</div>' if thumbs else ''}<p class="muted" style="font-size:13px;margin:0">{'Images are artist impressions and display homes from the estate.' if n > 1 else 'Image is an artist impression.'} Final façade, landscaping and finishes may differ.</p></div>
<aside class="lside"><div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:18px">{tags}</div>
<h1>{e(title(l))}</h1><p class="where">{e(l['street'])}, {e(l['suburb'])} VIC {l['postcode']} &middot; {e(reg)}</p>
<p class="bigprice">{money(l['price'])}</p><p style="margin:0">{e(l['pricing'])}. House {money(l['build_price'])} + land {money(l['land_price'])}.</p>
<dl class="specs">{spec}</dl>
<div class="actions" style="margin-top:0"><a class="btn" href="#enquire">Enquire about this home</a><button class="save" data-save="{l['slug']}" aria-pressed="false">&#9825; Save this listing</button></div>
</aside></div>

<div class="ldetail"><div>
<section><span class="eyebrow">The real number</span><h2>Price breakdown</h2>
<table class="breakdown"><tr><td>Land ({l['land']:g}m&sup2;, {l['land_w']:g}m x {l['land_l']:g}m)</td><td>{money(l['land_price'])}</td></tr>
<tr><td>House build ({e(l['pricing'].lower())})</td><td>{money(l['build_price'])}</td></tr>
<tr class="total"><td>Package price</td><td>{money(l['price'])}</td></tr></table>
<p class="note">Land and build are usually two separate contracts. The price does not include stamp duty, conveyancing, registration fees or loan costs. Price checked with the supplier on {date_long(l['verified'])}.</p></section>
<section><span class="eyebrow">The house</span><h2>Floor plan</h2>
<a class="plan" href="{photo(l['floorplan'])}" data-lb-single aria-label="View floor plan larger"><img src="{photo(l['floorplan'])}" alt="Floor plan, {e(title(l))}" loading="lazy"></a>
<table class="breakdown" style="margin-top:20px">{rooms}<tr class="total"><td>Total floor area</td><td>{l['size']:g}m&sup2;</td></tr></table>{incl}
<p class="note">Want the full inclusions list or the builder's specification? Ask us and we'll send it before you commit to anything.</p></section>
<section><span class="eyebrow">Timeline</span><h2>What to expect and when</h2>
<dl class="timeline"><div><dt>{'Land' if land_done(l) else 'Land registration (est.)'}</dt><dd>{reg_text(l, True)}</dd></div>{when}<div><dt>Price checked</dt><dd>{date_long(l['verified'])}</dd></div></dl>
<p class="risk"><strong>Honest risk note</strong>{risk}</p></section>
{estate}
</div>
<div><section id="enquire" style="position:sticky;top:96px"><div class="form-card"><h2 style="font-size:clamp(28px,2vw,36px)">Enquire now</h2>
<p style="margin:10px 0 24px">Ask us anything - we'll give you a straight answer, not a sales pitch.</p>
{enquiry_form('Listing enquiry', listing_ref=f"{l['street']}, {l['suburb']} (Ref {l['kenekt']})")}</div></section></div>
</div></div></section>

<section><div class="wrap"><div class="shead"><h2>Similar homes</h2><a class="btn ghost" href="/browse/?region={l['region']}">More in {e(reg)}</a></div>
<div class="grid3">{''.join(card(x) for x in similar[:3])}</div></div></section>'''
    return doc(f"/homes/{l['slug']}/", f"{l['street']}, {l['suburb']} - {money(l['price'])} | Newlo",
               f"{title(l)} at {l['street']}, {l['suburb']}. {money(l['price'])} ({l['pricing'].lower()}), {l['land']:g}m2 land, {l['size']:g}m2 house.",
               body, '/browse/', og_img=photo(l['photos'][0]).lstrip('/'),
               extra_head=f'<script type="application/ld+json">{schema}</script>')


def page_match():
    regs = ''.join(f'<label class="chip"><input type="checkbox" name="regions" value="{e(v[0])}">{e(v[0])}</label>' for v in REGIONS.values())
    picks = by_listed(LISTINGS)[:3]
    minis = ''.join(f'<div class="mini rv"><img src="{photo(l["photos"][0], 800)}" alt="" loading="lazy"><div><strong>{e(l["suburb"])}</strong>'
                    f'<small>{e(REGIONS[l["region"]][0])}</small><small class="price" style="font-size:15px">{money(l["price"])}</small></div></div>' for l in picks)
    body = f'''<section class="phead"><div class="wrap"><div class="split">
<div><span class="eyebrow">Newlo Match</span><h1 style="font-size:clamp(40px,4vw,72px)">Tell us what you're after. We'll bring you a shortlist that actually fits.</h1>
<p class="lede">Scrolling through hundreds of listings isn't everyone's idea of house-hunting. Tell us your budget, your must-haves and where you're looking, and we'll put together a small set of options worth your time - chosen by people, not just an algorithm.</p>
<div class="steps"><div><strong>You tell us once.</strong>Budget, region, timeline, non-negotiables.</div><div><strong>We do the sorting.</strong>Real listings, checked against what you asked for.</div><div><strong>You get a shortlist, not a scroll.</strong>A handful of options worth looking at properly.</div></div>
<div class="actions"><a class="btn" href="#match-form">Start your match</a></div></div>
<div class="blob"><svg viewBox="0 0 864 700" aria-hidden="true"><path d="M275 0L667 44L864 300L811 498L471 699L0 471L26 140Z" fill="#FFB8BC"/></svg><div class="stack">{minis}</div></div>
</div></div></section>

<section id="match-form"><div class="wrap narrow"><div class="form-card">
<h2 style="font-size:clamp(30px,2.6vw,44px);margin-bottom:28px">A few questions, then we'll take it from here</h2>
<form class="form" data-form data-ok="Lo and behold - your request is in. We'll be in touch with a shortlist within two business days." data-email="{EMAIL}">
<input type="hidden" name="_form" value="Newlo Match"><div class="hp"><input name="company_website" tabindex="-1" autocomplete="off"></div>
<fieldset class="q"><legend>What's your budget range?</legend><div class="form" style="gap:16px">
<label class="field"><span>Min $</span><input name="budget_min" inputmode="numeric"></label><label class="field"><span>Max $</span><input name="budget_max" inputmode="numeric" required></label></div></fieldset>
<fieldset class="q"><legend>Which regions are you considering?</legend><div class="types">{regs}</div></fieldset>
<fieldset class="q"><legend>How many bedrooms?</legend><label class="field"><span class="sr">Bedrooms</span><select name="bedrooms"><option value="">Please select</option><option>1+</option><option>2+</option><option>3+</option><option>4+</option><option>5+</option></select></label></fieldset>
<fieldset class="q"><legend>When do you want to move in?</legend><div class="types">
<label class="chip"><input type="radio" name="timeline" value="Within 12 months">Within 12 months</label><label class="chip"><input type="radio" name="timeline" value="1-2 years">1-2 years</label><label class="chip"><input type="radio" name="timeline" value="Just exploring">Just exploring</label></div></fieldset>
<label class="field full"><span>Any must-haves?</span><textarea name="must_haves" placeholder="e.g. north-facing block, double garage, close to a primary school"></textarea></label>
<label class="field full"><span>Any deal-breakers?</span><textarea name="deal_breakers" placeholder="e.g. no busy roads, no apartments above ground floor"></textarea></label>
<fieldset class="q"><legend>Last thing - how should we reach you?</legend><div class="form" style="gap:16px">
<label class="field"><span>Name</span><input name="name" autocomplete="name" required></label><label class="field"><span>Email</span><input type="email" name="email" autocomplete="email" required></label>
<label class="field"><span>Phone</span><input type="tel" name="phone" autocomplete="tel"></label></div></fieldset>
<p class="fine">We use your answers only to put your shortlist together. See our <a class="link" href="/privacy/">Privacy Policy</a>.</p>
<button class="btn" type="submit">Find my match</button><p class="form-msg" role="status"></p></form>
</div></div></section>'''
    return doc('/match/', 'Newlo Match - a shortlist of new builds chosen for you | Newlo',
               'Tell us your budget, region and must-haves. We put together a short list of new-build homes worth your time.', body, '/match/')


def page_hub():
    tiles = [('Live feed', 'New this week', 'The latest listings, as they land.', "See what's new this week", '/whats-new/new-this-week/', 'img/hub/new-this-week.webp'),
             ('Editorial', 'New Around Victoria', 'Regional guides and area spotlights.', 'Explore Victoria, region by region', '/whats-new/new-around-victoria/', 'img/hub/new-around-victoria.webp'),
             ('Buyer education', 'New To Know', 'Plain-English answers to the questions every new-build buyer has.', 'Get up to speed', '/whats-new/new-to-know/', 'img/hub/new-to-know.webp')]
    t = ''.join(f'<a class="tile rv" href="{h}"><img src="/{img}" alt="" loading="lazy"><div class="txt"><span class="eyebrow">{a}</span><h2>{b}</h2><p>{c}</p><span class="btn light">{d}</span></div></a>'
                for a, b, c, d, h, img in tiles)
    body = f'''<section class="phead"><div class="wrap"><h1>What's New</h1><p class="lede">New listings, new areas, and everything worth knowing before you buy.</p></div></section>
<section style="padding-top:48px"><div class="wrap"><div class="tiles">{t}</div></div></section>'''
    return doc('/whats-new/', "What's New | Newlo", 'New listings, area guides and plain-English buyer education for new-build buyers in Victoria.', body, '/whats-new/')


def page_new_this_week():
    nw = new_this_week()
    if nw:
        body = browse_ui('New This Week', 'Freshly listed across Victoria - updated continuously, not curated on a delay.', nw,
                         crumbs(("What's New", '/whats-new/'), ('New This Week', '')))
    else:
        body = f'''<section class="phead"><div class="wrap">{crumbs(("What's New", '/whats-new/'), ('New This Week', ''))}<h1>New This Week</h1>
<p class="lede">Nothing new here yet - we'll let you know the moment there is.</p><div class="actions"><a class="btn" href="/browse/">Browse all homes</a></div></div></section>'''
    return doc('/whats-new/new-this-week/', 'New This Week - new-build listings in Victoria | Newlo',
               'New-build and off-the-plan homes listed on Newlo in the last seven days.', body, '/whats-new/')


def guide_card(g):
    reg = REGIONS[g['region']][0]
    inner = f'''<div class="ph"><img src="/{g['img']}" alt="" loading="lazy"></div><span class="eyebrow">{e(reg)}</span><h3>What's New in {e(g['place'])}</h3><p>{e(g['intro'])}</p>'''
    if g['body']:
        return f'<a class="gcard rv" data-guide="{g["region"]}" href="/whats-new/new-around-victoria/{g["slug"]}/">{inner}<p style="margin-top:12px"><span class="link">Read the full guide</span></p></a>'
    return f'<div class="gcard rv" data-guide="{g["region"]}">{inner}<p style="margin-top:12px" class="muted">Full guide coming soon</p></div>'


def page_around():
    feat = next((g for g in GUIDES if g.get('featured')), GUIDES[0])
    rest = [g for g in GUIDES if g is not feat]
    tabs = '<button aria-pressed="true" data-region="">All regions</button>' + ''.join(f'<button aria-pressed="false" data-region="{k}">{e(v[0])}</button>' for k, v in REGIONS.items())
    link = f'<a class="btn" href="/whats-new/new-around-victoria/{feat["slug"]}/">Read the full guide</a>' if feat['body'] else ''
    body = f'''<section class="phead"><div class="wrap">{crumbs(("What's New", '/whats-new/'), ('New Around Victoria', ''))}
<h1>New Around Victoria</h1><p class="lede">What's happening in Victoria's growth areas, suburb by suburb.</p>
<div class="tabs" data-tabs role="group" aria-label="Filter by region">{tabs}</div></div></section>
<section style="padding-top:40px"><div class="wrap"><div class="feature rv" data-guide="{feat['region']}">
<div class="ph"><img src="/{feat['img']}" alt="" width="1163" height="662"></div>
<div><span class="eyebrow">Regional spotlight</span><h2>What's New in {e(feat['place'])}</h2><p class="lede">{e(feat['intro'])}</p><div class="actions">{link}</div></div></div></section>
<section style="padding-top:72px"><div class="wrap"><span class="eyebrow">More area guides</span><div class="grid3" style="margin-top:24px">{''.join(guide_card(g) for g in rest)}</div></div></section>'''
    return doc('/whats-new/new-around-victoria/', 'New Around Victoria - area guides for new-build buyers | Newlo',
               "Area guides to Victoria's growth corridors and regional centres: what's being built, what it costs and what to know.", body, '/whats-new/')


def page_guide(g):
    reg = REGIONS[g['region']][0]
    homes = [l for l in by_listed(LISTINGS) if l['region'] == g['region']][:3]
    more = f'<section><div class="wrap"><div class="shead"><h2>Homes in {e(reg)}</h2><a class="btn ghost" href="/browse/?region={g["region"]}">See all</a></div><div class="grid3">{"".join(card(l) for l in homes)}</div></div></section>' if homes else ''
    body = f'''<section class="phead"><div class="wrap">{crumbs(("What's New", '/whats-new/'), ('New Around Victoria', '/whats-new/new-around-victoria/'), (g['place'], ''))}
<span class="eyebrow">{e(reg)}</span><h1>What's New in {e(g['place'])}</h1><p class="lede">{e(g['intro'])}</p>
<div class="feature" style="grid-template-columns:1fr;margin-top:40px"><div class="ph"><img src="/{g['img']}" alt="" width="1163" height="662"></div></div>
<div class="prose narrow" style="margin-top:48px;font-size:18px">{''.join(f'<p>{e(p)}</p>' for p in g['body'])}</div></div></section>{more}'''
    return doc(f"/whats-new/new-around-victoria/{g['slug']}/", f"What's New in {g['place']} | Newlo", g['intro'], body, '/whats-new/', og_img=g['img'])


def page_faq():
    items = ''.join(f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary><div class="ans"><p>{e(a)}</p></div></details>' for i, (q, a) in enumerate(FAQS))
    schema = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQS]})
    body = f'''<section class="phead"><div class="wrap">{crumbs(("What's New", '/whats-new/'), ('New To Know', ''))}
<h1>New To Know</h1><p class="lede">The questions every off-the-plan buyer asks - answered straight.</p></div></section>
<section style="padding-top:48px"><div class="wrap"><div class="faq">{items}</div>
<p class="muted" style="margin-top:24px;font-size:14px">General information only, not legal or financial advice. Have a solicitor or conveyancer review any contract before you sign.</p></div></section>
<section><div class="wrap"><div class="cta-band rv"><h2>Got a question we haven't covered?</h2><p class="lede">Ask us directly. We'll give you a straight answer, or tell you who can.</p><div class="actions"><a class="btn" href="/contact/">Contact us</a></div></div></div></section>'''
    return doc('/whats-new/new-to-know/', 'New To Know - off-the-plan buying, explained | Newlo',
               'Plain-English answers on settlement, delays, deposits, variations and what to check before signing an off-the-plan contract.',
               body, '/whats-new/', extra_head=f'<script type="application/ld+json">{schema}</script>')


def page_developers():
    stats = ''.join(f'<div class="stat rv"><svg viewBox="{vb}" preserveAspectRatio="none" aria-hidden="true"><path d="{p}" fill="{c}"/></svg><b>{e(n)}</b><span>{e(t)}</span></div>'
                    for n, t, c, p, vb in DEV_STATS)
    body = f'''<section class="phead"><div class="wrap">
<span class="eyebrow">For developers</span><h1 style="font-size:clamp(40px,3.6vw,64px)">List your project with Newlo</h1>
<p class="lede">Victoria's transparency-first property portal - connecting your project with buyers who are ready to commit.</p>
<div class="actions"><a class="btn" href="#dev-form">Get in touch</a><span>No lock-in &middot; listing live within days</span></div>
<div class="stats">{stats}</div></div></section>
<section><div class="wrap"><div class="split top">
<div><span class="eyebrow">Why developers list here</span><p class="big-quote" style="font-size:clamp(26px,2.2vw,40px);max-width:none">Newlo buyers come to us because listings are complete. That means the buyers who reach out are further along, better informed, and less likely to fall over post-contract because something wasn't clear upfront.</p>
<p class="lede">We ask developers to provide estimated settlement timelines and full pricing detail. In return, your listings reach buyers who trust what they're reading.</p></div>
<div class="points" style="grid-template-columns:1fr;margin-top:0">
<div><span class="n" style="border-color:var(--line);color:var(--coral-text)">01</span><h3>Qualified enquiries</h3><p>Buyers arrive informed, not just browsing.</p></div>
<div><span class="n" style="border-color:var(--line);color:var(--coral-text)">02</span><h3>Statewide reach</h3><p>Victoria-wide visibility, not limited to one region.</p></div>
<div><span class="n" style="border-color:var(--line);color:var(--coral-text)">03</span><h3>Straightforward process</h3><p>Simple listing set-up and clear reporting on enquiry performance.</p></div>
</div></div></div></section>
<section id="dev-form"><div class="wrap"><div class="split top"><div><h2>Talk to us about listing</h2><p class="lede">Tell us about your project and we'll come back to you within one business day.</p></div>
<div class="form-card"><form class="form" data-form data-ok="Thanks - we'll be in touch within one business day." data-email="{EMAIL}">
<input type="hidden" name="_form" value="Developer enquiry"><div class="hp"><input name="company_website" tabindex="-1" autocomplete="off"></div>
<label class="field"><span>Name</span><input name="name" autocomplete="name" required></label><label class="field"><span>Company</span><input name="company" autocomplete="organization" required></label>
<label class="field"><span>Email</span><input type="email" name="email" autocomplete="email" required></label><label class="field"><span>Phone</span><input type="tel" name="phone" autocomplete="tel"></label>
<label class="field full"><span>Project and location</span><input name="project"></label>
<label class="field full"><span>Anything else</span><textarea name="message"></textarea></label>
<button class="btn" type="submit">Send</button><p class="form-msg" role="status"></p></form></div></div></div></section>'''
    return doc('/developers/', 'List your project with Newlo | For developers',
               "List new-build and off-the-plan projects on Newlo, Victoria's transparency-first property portal. No lock-in.", body, '/developers/')


def page_about():
    body = f'''<section class="phead"><div class="wrap"><span class="eyebrow">About Newlo</span>
<h1 style="max-width:18ch">New builds. Told straight.</h1></div>
<div class="wrap hero-img" style="margin-top:40px"><img src="/img/about-hero.webp" alt="Newlo poster at a tram stop" width="1760" height="781"></div></section>
<section><div class="wrap"><div class="split top"><div><span class="eyebrow">Our story</span>
<div class="prose" style="font-size:clamp(17px,1.15vw,20px)">
<p>New-build property is a strange kind of purchase. You're not buying a home, not really - you're buying a promise. A render. A floor plan. A settlement date on a piece of paper. That's a different kind of trust than walking through a finished house and deciding you like it.</p>
<p>Newlo exists to close that gap - between the render and the real thing, between the brochure and the settlement date, between "trust me" and "here's exactly what you're getting." Every listing on Newlo comes with the details most portals leave out: the honest timeline, the full price, the developer's actual track record.</p>
<p>We built Newlo because buying something that doesn't exist yet shouldn't mean buying blind.</p></div></div>
<p class="big-quote rv">Buying something that doesn't exist yet shouldn't mean buying blind.</p></div></div></section>
<section><div class="wrap"><div class="powered"><span class="eyebrow">Powered by</span>
<p class="lede" style="margin:0">Newlo is powered by Thornwick, a Melbourne property business with close to two decades of experience. Newlo operates independently, with its own team and its own focus - but that experience sits behind every listing you see here.</p></div></div></section>'''
    return doc('/about/', 'About Newlo | New builds. Told straight.',
               "Newlo is Victoria's new-build property portal, built to close the gap between the render and the real thing.", body, '/about/', og_img='img/about-hero.webp')


def page_contact():
    body = f'''<section class="phead"><div class="wrap"><div class="split top">
<div><span class="eyebrow">Contact</span><h1>Get in touch</h1><p class="lede">Questions about a listing, a region, or how Newlo works - ask us directly.</p>
<div class="form-card" style="margin-top:40px">{enquiry_form('Contact')}</div>
<p style="margin-top:20px">We read every message ourselves - no auto-replies pretending otherwise. Or email <a class="link" href="mailto:{EMAIL}">{EMAIL}</a>.</p></div>
<div><img src="/img/contact.webp" alt="New builds. Told straight. painted on a site hoarding" width="864" height="820" loading="lazy"></div>
</div></div></section>'''
    return doc('/contact/', 'Contact Newlo', 'Questions about a listing, a region, or how Newlo works. Ask us directly.', body, '/contact/', og_img='img/contact.webp')


def page_legal(path, title, paras):
    body = f'''<section class="phead"><div class="wrap narrow"><h1 style="font-size:clamp(36px,3vw,56px)">{title}</h1>
<div class="prose" style="margin-top:32px">{''.join(f'<p>{p}</p>' for p in paras)}</div></div></section>'''
    return doc(path, f'{title} | Newlo', f'Newlo {title.lower()}.', body)


PRIVACY = [
    '<strong>Draft - to be reviewed before launch.</strong>',
    'Newlo collects the details you give us through forms on this site (such as your name, email, phone number and what you are looking for) so we can reply to you, prepare a Newlo Match shortlist, or pass your enquiry to the developer of a listing you asked about.',
    'We do not sell your personal information. We share it only with the developer or builder of a listing you enquire about, and with service providers who help us run the site and email (some of whom may store data outside Australia).',
    'You can ask us what information we hold about you, ask us to correct it, or ask us to delete it, by emailing ' + f'<a class="link" href="mailto:{EMAIL}">{EMAIL}</a>.',
    'Saved listings are kept in your own browser only and are not sent to us.',
]
TERMS = [
    '<strong>Draft - to be reviewed before launch.</strong>',
    'Information on Newlo is general information only. It is not legal, financial or tax advice. Prices, inclusions, timelines and developer information are provided by developers or prepared by Newlo in good faith and can change. Confirm all details with the developer and have the contract reviewed by a solicitor or conveyancer before you sign.',
    'Settlement dates shown are estimates. Building timelines depend on weather, approvals, supply and other factors outside anyone\'s control.',
    'Newlo is powered by Thornwick (AMGB Pty Ltd).',
]


def page_404():
    body = '''<section class="phead"><div class="wrap"><h1>That page isn't here.</h1><p class="lede">It may have moved, or the listing may have sold.</p>
<div class="actions"><a class="btn" href="/browse/">Browse homes</a><a class="btn ghost" href="/">Home</a></div></div></section>'''
    return doc('/404.html', 'Page not found | Newlo', 'Page not found.', body)


# ---------- build ----------

def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(PUB, DIST)
    got, want = fetch_photos()
    pages = {
        '': page_home(), 'browse': page_browse(), 'match': page_match(), 'whats-new': page_hub(),
        'whats-new/new-this-week': page_new_this_week(), 'whats-new/new-around-victoria': page_around(),
        'whats-new/new-to-know': page_faq(), 'developers': page_developers(), 'about': page_about(), 'contact': page_contact(),
        'privacy': page_legal('/privacy/', 'Privacy Policy', PRIVACY), 'terms': page_legal('/terms/', 'Terms of Use', TERMS),
    }
    slugs = [l['slug'] for l in LISTINGS]
    assert len(slugs) == len(set(slugs)), 'Two listings share a slug'
    for l in LISTINGS:
        assert l['region'] in REGIONS and l['type'] in TYPES, l['slug']
        pages[f"homes/{l['slug']}"] = page_listing(l)
    for g in GUIDES:
        if g['body']:
            pages[f"whats-new/new-around-victoria/{g['slug']}"] = page_guide(g)
    for path, htm in pages.items():
        out = DIST / path / 'index.html'
        out.parent.mkdir(parents=True, exist_ok=True)
        assert '—' not in htm, f'Em dash on /{path}/ - use a hyphen'
        out.write_text(htm, encoding='utf-8')
    (DIST / '404.html').write_text(page_404(), encoding='utf-8')
    urls = ''.join(f'<url><loc>{SITE}/{p + "/" if p else ""}</loc></url>' for p in pages)
    (DIST / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    (DIST / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n' if LAUNCHED else 'User-agent: *\nDisallow: /\n')
    print(f'Built {len(pages) + 1} pages into dist/ ({"live" if LAUNCHED else "pre-launch, noindex"}). New this week: {len(new_this_week())}. Photos downloaded: {got}/{want}.')


if __name__ == '__main__':
    build()
