"""Printable-version call-to-action boxes linking to the WorkshopCharts Etsy listings.

One box per page at most. `cta_for(url)` returns the box for a site path or ''.
Listing ids are Etsy listing ids; https://www.etsy.com/listing/<id> only works once the
listing is published.
"""
from html import escape

SHOP = 'https://www.etsy.com/shop/WorkshopCharts'
IMG_BASE = '/assets/printables'

# key: (listing id, image file stem, title, one-line description)
PRODUCTS = {
    'tap': ('4631629600', 'tap-drill-poster', 'Tap Drill Chart Poster, 24×36',
            'UNC, UNF, metric, NPT and BSP tap drills with decimal equivalents, on one wall chart for the shop.'),
    'id': ('4632852680', 'thread-id-guide', 'Thread Identification Guide, 8 pages',
           'Tell metric from imperial and NPT from BSP with a caliper and a pitch gauge.'),
    'conv': ('4632853598', 'conversion-card', 'Metric-Imperial Thread Conversion Card, 4×6',
             'The closest metric match for every common UNC and UNF bolt, with tap drill sizes, on one pocket card.'),
    'bundle': ('4632854716', 'bundle', 'Machinist Thread Chart Bundle',
               'The tap drill wall chart, the thread ID guide and the conversion card in one download, '
               'for less than buying them separately.'),
}
BUNDLE = 'bundle'
# (match, product key): match is an exact path ('/x/') or a prefix ending in '*'
RULES = [
    ('/', 'bundle'),
    ('/tap-drill-chart/', 'tap'),
    ('/metric/*', 'tap'), ('/metric-fine/*', 'tap'),
    ('/unc/*', 'tap'), ('/unf/*', 'tap'), ('/unef/*', 'tap'),
    ('/thread-identifier/', 'id'), ('/npt-vs-bsp/', 'id'), ('/thread-terminology/', 'id'),
    ('/pipe-threads/', 'id'), ('/npt/*', 'id'), ('/bsp/*', 'id'),
    ('/calculator/', 'conv'), ('/coarse-vs-fine/', 'conv'),
]


def _href(listing_id):
    return f'https://www.etsy.com/listing/{listing_id}'


def render(key):
    lid, img, title, desc = PRODUCTS[key]
    if key == BUNDLE:
        second = f'<a class="wc-s" href="{SHOP}" target="_blank" rel="noopener">See every chart in the shop</a>'
    else:
        blid = PRODUCTS[BUNDLE][0]
        second = (f'<a class="wc-s" href="{_href(blid)}" target="_blank" rel="noopener">'
                  'Or get all three charts in the bundle</a>')
    return ('<aside class="wc-cta" aria-label="Printable version">'
            f'<img src="{IMG_BASE}/{img}.webp" alt="{escape(title)}" width="480" height="360" loading="lazy">'
            '<div><p class="wc-k">Printable version</p>'
            f'<p class="wc-t">{escape(title)}</p>'
            f'<p class="wc-d">{escape(desc)} Instant PDF download from our Etsy shop.</p>'
            f'<p class="wc-a"><a class="wc-b" href="{_href(lid)}" target="_blank" rel="noopener">Get it on Etsy</a>'
            f'{second}</p></div></aside>')


def product_for(path):
    for match, key in RULES:
        if match.endswith('*'):
            if path.startswith(match[:-1]):
                return key
        elif path == match:
            return key
    return None


def cta_for(path):
    key = product_for(path)
    return render(key) if key else ''
