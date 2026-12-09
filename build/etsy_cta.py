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
# Physical (Printful) poster listings for the same chart: product key -> Etsy listing id
PRINTED = {'tap': '4636417695'}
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
    if key in PRINTED:
        kicker, buy = 'Printable or printed', 'Get the PDF'
        how = 'Instant PDF download, or order it printed and shipped, from our Etsy shop.'
        printed = (f'<a class="wc-b wc-b2" href="{_href(PRINTED[key])}" target="_blank" rel="noopener">'
                   'Order it printed</a>')
    else:
        kicker, buy, how, printed = ('Printable version', 'Get it on Etsy',
                                     'Instant PDF download from our Etsy shop.', '')
    if key == BUNDLE:
        second = f'<a class="wc-s" href="{SHOP}" target="_blank" rel="noopener">See every chart in the shop</a>'
    else:
        blid = PRODUCTS[BUNDLE][0]
        second = (f'<a class="wc-s" href="{_href(blid)}" target="_blank" rel="noopener">'
                  'Or get all three charts in the bundle</a>')
    return ('<aside class="wc-cta" aria-label="Printable version">'
            f'<img src="{IMG_BASE}/{img}.webp" alt="{escape(title)}" width="480" height="360" loading="lazy">'
            f'<div><p class="wc-k">{kicker}</p>'
            f'<p class="wc-t">{escape(title)}</p>'
            f'<p class="wc-d">{escape(desc)} {how}</p>'
            f'<p class="wc-a"><a class="wc-b" href="{_href(lid)}" target="_blank" rel="noopener">{buy}</a>'
            f'{printed}{second}</p></div></aside>')


# Fixed top bar for the same product. It sits just under the site header while the header
# is on screen (always, for a sticky header) and at the top once it has scrolled away; the
# bottom is left to AdSense anchor ads. Hidden until the reader scrolls past the first
# screen, hidden again while the box itself is in view; closing it hides it for the rest
# of the visit (sessionStorage).
BAR_JS = ("<script>(function(){var b=document.getElementById('wc-bar'),k=document.querySelector('.wc-cta');"
          "if(!b||!k)return;try{if(sessionStorage.getItem('wcBarClosed'))return}catch(e){}"
          "var h=document.querySelector('header'),s=false,v=false;function u(){b.hidden=!(s&&!v)}"
          "function p(){b.style.top=(h?Math.max(0,Math.round(h.getBoundingClientRect().bottom)):0)+'px'}"
          "p();window.addEventListener('resize',p);window.addEventListener('scroll',p,{passive:true});"
          "b.querySelector('.wc-bar-x').addEventListener('click',function(){b.parentNode.removeChild(b);"
          "try{sessionStorage.setItem('wcBarClosed','1')}catch(e){}});"
          "function o(){if(!s&&window.scrollY>window.innerHeight*0.6){s=true;u()}}"
          "window.addEventListener('scroll',o,{passive:true});o();"
          "if('IntersectionObserver' in window)new IntersectionObserver(function(e){v=e[0].isIntersecting;u()}).observe(k)"
          "})();</script>")


def render_bar(key):
    lid, _img, title, _desc = PRODUCTS[key]
    return ('<div id="wc-bar" class="wc-bar" hidden><div class="wc-bar-in">'
            f'<span class="wc-bar-t"><span class="wc-bar-k">{"Printable or printed" if key in PRINTED else "Printable version"}: </span><b>{escape(title)}</b></span>'
            f'<a class="wc-bar-b" href="{_href(lid)}" target="_blank" rel="noopener">'
            f'{"Get the PDF" if key in PRINTED else "Get it on Etsy"}</a>'
            + (f'<a class="wc-bar-p" href="{_href(PRINTED[key])}" target="_blank" rel="noopener">'
               '<span class="wc-bar-pl">Order it printed</span><span class="wc-bar-ps">Printed poster →</span></a>'
               if key in PRINTED else '') +
            '<button class="wc-bar-x" type="button" aria-label="Close">&times;</button>'
            f'</div></div>{BAR_JS}')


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
    return render(key) + render_bar(key) if key else ''
