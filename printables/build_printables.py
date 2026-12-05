#!/usr/bin/env python3
"""Generate the printable ThreadSpec.org charts as print-ready PDFs.

    printables/.venv/bin/python printables/build_printables.py

The data comes from the site generator in build/ (threads.py, tables.py, drills.py), so the
PDFs always agree with the web pages. Output goes to printables/output/:

    tap-drill-wall-chart.pdf          24 x 36 in poster
    thread-identification-guide.pdf   8 page booklet, 5.5 x 8.5 in
    metric-imperial-thread-card.pdf   4 x 6 in pocket card, front and back

Everything is vector (text, tables, SVG diagrams, QR codes). The PDFs carry an sRGB output
intent and are written at 300 DPI for any raster content.
"""
import datetime
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'build'))

import jinja2  # noqa: E402
import segno  # noqa: E402
import weasyprint  # noqa: E402

import drills  # noqa: E402
import svg  # noqa: E402
import threads  # noqa: E402
from shell import IN, SITE, fx, g  # noqa: E402

OUT = os.path.join(HERE, 'output')
DPI = 300

# Colour per thread family, used for section headers, stripes and row tints.
# Brand green is the site's --brand (#047857); the others are chosen for contrast with white text.
COLORS = {
    'metric': '#047857', 'metric-fine': '#0f766e', 'unc': '#1d4ed8', 'unf': '#6d28d9',
    'npt': '#b45309', 'bsp': '#be123c', 'drill': '#374151',
}
# Metric fine was #0f766e, too close to the metric green to tell apart in print; cyan-700 reads as its own
# family and still gives white text 5.4:1 contrast.
COLORS['metric-fine'] = '#0e7490'


# ---------------------------------------------------------------- helpers

def qr(path):
    """Inline SVG QR code for a threadspec.org page (vector, so it prints sharp at any size)."""
    code = segno.make(SITE + path, error='m')
    return code.svg_inline(dark='#111827', light='#ffffff', border=2, omitsize=True)


def dec(v):
    """Machinist-style decimal inch: 0.2010 -> '.2010', 1.25 -> '1.2500', 21/32 -> '.6563' (half up, as the site)."""
    s = fx(v, 4)
    return s[1:] if s.startswith('0.') else s


def signed(s):
    """Typographic minus for signed differences: '-0.16' -> '−0.16'."""
    return s.replace('-', '\u2212', 1) if s.startswith('-') else s


def mmv(v, nd=2):
    return fx(v, nd).rstrip('0').rstrip('.') if nd else fx(v, 0)


def is_m(t):
    return t['system'] == 'metric'


def dia_mm(t):
    return t['d'] * (1 if is_m(t) else IN)


def pitch_mm(t):
    return t['p'] * (1 if is_m(t) else IN)


def size_pitch(t):
    """Split a thread name into its size and pitch parts for two-tone display."""
    if is_m(t):
        return f"M{g(t['d'])}", g(t['p'])
    return t['label'], g(t['tpi'])


# ---------------------------------------------------------------- wall chart data

def wall_data(fams):
    def un(ts):
        rows = []
        for t in ts:
            c = t['clear']
            rows.append({
                'size': t['label'], 'tpi': g(t['tpi']), 'drill': t['drill_name'].rstrip('"'),
                'dec': dec(t['drill_in']), 'mm': fx(t['drill_mm'], 2), 'pct': f"{t['drill_pct']:.0f}",
                'close': c[0] if c else '—', 'normal': c[1] if c else '—',
                'secondary': t.get('choice', 1) != 1,
            })
        return rows

    def met(ts, fine):
        rows = []
        for t in ts:
            c = t['clear'] if not fine else None
            rows.append({
                'size': f"M{g(t['d'])}", 'pitch': g(t['p']), 'drill': mmv(t['drill_mm']),
                'dec': dec(t['drill_mm'] / IN), 'pct': f"{t['drill_pct']:.0f}",
                'close': g(c[0]) if c else '—', 'normal': g(c[1]) if c else '—',
                'secondary': t.get('choice', 1) != 1,
            })
        return rows

    npt = []
    for t in fams['npt']:
        if not t['main']:
            continue
        npt.append({'size': t['label'], 'tpi': g(t['tpi']), 'od': fx(t['D'], 3),
                    'drill': t['main']['name'].rstrip('"'), 'dec': dec(t['main']['in']),
                    'ream': t['ream']['name'].rstrip('"') if t['ream'] else '—'})
    npt_big = [t['label'] for t in fams['npt'] if not t['main']]

    bsp = [{'size': t['label'], 'tpi': g(t['tpi']), 'major': fx(t['d'], 3),
            'drill': mmv(t['drill_mm']), 'dec': dec(t['drill_in'])} for t in fams['bsp']]

    eq = []
    for name, d in drills.INCH:
        if d > 1.0 + 1e-9:
            continue
        kind = 'num' if name.startswith('#') else 'let' if name in drills.LETTER else 'frac'
        eq.append({'name': name.rstrip('"'), 'dec': dec(d), 'mm': fx(d * IN, 3), 'kind': kind})
    half = (len(eq) + 1) // 2

    return {
        'unc': un(fams['unc']), 'unf': un(fams['unf']),
        'metric': met(fams['metric'], False), 'fine': met(fams['metric-fine'], True),
        'npt': npt, 'npt_big': ', '.join(npt_big), 'bsp': bsp, 'eq': [eq[:half], eq[half:]],
        'n_eq': len(eq),
    }


# ---------------------------------------------------------------- substitutions (card and booklet)

def nearest_other(t, fams):
    """Closest thread of the other system by diameter, then pitch (same ranking as the web pages)."""
    keys = ('unc', 'unf') if is_m(t) else ('metric', 'metric-fine')
    dmm, pmm = dia_mm(t), pitch_mm(t)
    best = []
    for k in keys:
        for x in fams[k]:
            xd, xp = dia_mm(x), pitch_mm(x)
            if abs(xd - dmm) / dmm <= 0.08:
                best.append((abs(xd - dmm) / dmm + 0.25 * abs(xp - pmm) / pmm, x))
    best.sort(key=lambda b: b[0])
    return best[0][1] if best else None


def retap(t, fams):
    """Smallest coarse thread of the other system (first or second choice size) whose tap drill is
    at least the old major diameter: drilling it out removes every trace of the old thread."""
    key = 'unc' if is_m(t) else 'metric'
    dmm = dia_mm(t)
    for x in sorted(fams[key], key=dia_mm):
        if x['drill_mm'] >= dmm - 1e-6 and x.get('choice', 1) <= 2:
            return x
    return None


def short(t):
    """'1/4-20', 'M6×1', '#10-32' without the series suffix."""
    return t['name'].replace(' UNC', '').replace(' UNF', '').replace(' UNEF', '')


def sub_rows(src, fams):
    rows = []
    for t in src:
        n = nearest_other(t, fams)
        r = retap(t, fams)
        dmm, pmm = dia_mm(t), pitch_mm(t)
        row = {'name': short(t), 'series': 'UNC' if t['family'] == 'unc' else 'UNF' if t['family'] == 'unf' else '',
               'dmm': fx(dmm, 2), 'din': dec(dmm / IN), 'pmm': fx(pmm, 3).rstrip('0').rstrip('.'),
               'tpi': fx(IN / pmm, 1) if is_m(t) else g(t['tpi'])}
        if n:
            nd, npm = dia_mm(n), pitch_mm(n)
            row.update({'near': short(n), 'near_series': {'unc': 'UNC', 'unf': 'UNF'}.get(n['family'], ''),
                        'dd': signed(fx(nd - dmm, 2, True)), 'dp': signed(fx((npm / pmm - 1) * 100, 0, True) + '%'),
                        'close': abs(nd - dmm) < 0.25 and abs(npm / pmm - 1) < 0.03})
        else:
            row.update({'near': '—', 'near_series': '', 'dd': '', 'dp': '', 'close': False})
        if r:
            row.update({'retap': short(r), 'retap_drill': r['drill_name'].rstrip('"')})
        else:
            row.update({'retap': '—', 'retap_drill': ''})
        rows.append(row)
    return rows


def pick(ts, names):
    by = {t['name']: t for t in ts}
    return [by[n] for n in names]


def card_data(fams):
    metric = pick(fams['metric'], ['M3×0.5', 'M4×0.7', 'M5×0.8', 'M6×1', 'M8×1.25', 'M10×1.5', 'M12×1.75',
                                   'M14×2', 'M16×2', 'M20×2.5', 'M24×3'])
    allun = fams['unc'] + fams['unf']
    inch = pick(allun, ['#4-40 UNC', '#6-32 UNC', '#8-32 UNC', '#10-24 UNC', '#10-32 UNF', '1/4-20 UNC',
                        '5/16-18 UNC', '3/8-16 UNC', '7/16-14 UNC', '1/2-13 UNC', '5/8-11 UNC', '3/4-10 UNC',
                        '1-8 UNC'])
    pitches = [(p, IN / p) for p in (0.5, 0.7, 0.8, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0)]
    tpis = [(n, IN / n) for n in (40, 32, 24, 20, 18, 16, 14, 13, 11, 10)]
    return {'metric': sub_rows(metric, fams), 'inch': sub_rows(inch, fams),
            'pitches': [(g(p), fx(n, 2)) for p, n in pitches],
            'tpis': [(str(n), fx(p, 3)) for n, p in tpis]}


# ---------------------------------------------------------------- booklet data

_DIAGRAM_CSS = []


def styled(svg_code):
    """WeasyPrint does not apply the page's stylesheet inside inline SVG, so the diagram rules
    (the site's .dg styles) go into a <style> element in each SVG."""
    if not _DIAGRAM_CSS:
        with open(os.path.join(HERE, 'styles', 'diagrams.css'), encoding='utf-8') as fh:
            _DIAGRAM_CSS.append(fh.read())
    css = _DIAGRAM_CSS[0]
    head_end = svg_code.index('>', svg_code.index('<svg')) + 1
    # In the NPT/BSP form comparison the BSP sub-caption is about 198 units wide, centred at x=298, so its
    # first glyph lands on the divider at x=200. WeasyPrint's SVG renderer ignores font-size overrides on
    # these classes, so fit the caption into 184 units with textLength; the site's own SVG is unchanged.
    svg_code = svg_code.replace('<text x="298" y="38" text-anchor="middle" class="t-s t-m">55°',
                                '<text x="298" y="38" text-anchor="middle" class="t-s t-m" textLength="184" '
                                'lengthAdjust="spacingAndGlyphs">55°')
    return svg_code[:head_end] + f'<style>{css}</style>' + svg_code[head_end:]


def booklet_data(fams):
    pairs = [('M5×0.8', '#10-32 UNF'), ('M6×1', '1/4-28 UNF'), ('M8×1.25', '5/16-18 UNC'),
             ('M10×1.5', '3/8-16 UNC'), ('M12×1.75', '1/2-13 UNC'), ('M16×2', '5/8-11 UNC'),
             ('M20×2.5', '3/4-10 UNC'), ('M24×3', '1-8 UNC')]
    allm = {t['name']: t for k in ('metric', 'metric-fine') for t in fams[k]}
    allu = {t['name']: t for k in ('unc', 'unf', 'unef') for t in fams[k]}
    confused = []
    for a, b in pairs:
        m, u = allm[a], allu[b]
        ud, up = u['d'] * IN, u['p'] * IN
        confused.append({'m': a, 'u': short(u), 'u_series': b.split()[-1], 'md': fx(m['d'], 2),
                         'ud': fx(ud, 2), 'dd': signed(fx(ud - m['d'], 2, True)), 'mp': g(m['p']),
                         'up': fx(up, 3), 'dp': signed(fx((up / m['p'] - 1) * 100, 0, True) + '%'),
                         'dd_abs': fx(abs(ud - m['d']), 2), 'dp_abs': abs(up / m['p'] - 1) * 100})

    met_sizes = ['M2×0.4', 'M2.5×0.45', 'M3×0.5', 'M4×0.7', 'M5×0.8', 'M6×1', 'M8×1.25', 'M10×1.5',
                 'M12×1.75', 'M14×2', 'M16×2', 'M20×2.5', 'M24×3']
    metric = []
    for t in pick(fams['metric'], met_sizes):
        fine = [g(x['p']) for x in fams['metric-fine'] if abs(x['d'] - t['d']) < 1e-9]
        metric.append({'size': f"M{g(t['d'])}", 'dmm': g(t['d']), 'din': dec(t['d'] / IN), 'p': g(t['p']),
                       'tpi': fx(IN / t['p'], 1), 'fine': ', '.join(fine) or '—'})
    unified = []
    for lab in ('#2', '#4', '#6', '#8', '#10', '1/4', '5/16', '3/8', '7/16', '1/2', '5/8', '3/4', '7/8', '1'):
        c = next((x for x in fams['unc'] if x['label'] == lab), None)
        f = next((x for x in fams['unf'] if x['label'] == lab), None)
        e = next((x for x in fams['unef'] if x['label'] == lab), None)
        d = (c or f)['d']
        unified.append({'size': lab, 'din': dec(d), 'dmm': fx(d * IN, 2),
                        'unc': g(c['tpi']) if c else '—', 'unf': g(f['tpi']) if f else '—',
                        'unef': g(e['tpi']) if e else '—'})

    pipe = []
    for n in fams['npt']:
        b = next((x for x in fams['bsp'] if x['label'] == n['label']), None)
        if not b:
            continue
        pipe.append({'size': n['label'], 'npt_tpi': g(n['tpi']), 'npt_od': fx(n['D'] * IN, 2),
                     'bsp_tpi': g(b['tpi']), 'bsp_d': fx(b['d'], 2),
                     'same': abs(b['tpi'] - n['tpi']) < 1e-9})

    pitch_tpi = []
    for p in (0.35, 0.4, 0.45, 0.5, 0.7, 0.75, 0.8, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0):
        n = IN / p
        near = min((t['tpi'] for k in ('unc', 'unf', 'unef') for t in fams[k]), key=lambda x: abs(x - n))
        pitch_tpi.append({'p': g(p), 'tpi': fx(n, 2), 'near': g(near),
                          'warn': abs(near - n) / n < 0.02})

    # Figures quoted in the running text, taken from the data so they cannot drift from the tables.
    unc = {t['name']: t for t in fams['unc']}
    m8, u516 = allm['M8×1.25'], unc['5/16-18 UNC']
    by_pair = {(c['m'], c['u']): c for c in confused}
    facts = {
        'in_mm': {lab: fx(next(t for t in fams['unc'] if t['label'] == lab)['d'] * IN, 2)
                  for lab in ('1/4', '5/16', '3/8')},
        'm5_10': by_pair[('M5×0.8', '#10-32')], 'm8_516': by_pair[('M8×1.25', '5/16-18')],
        'm8_drill': mmv(m8['drill_mm']), 'u516_drill': u516['drill_name'].rstrip('"'),
        'u516_drill_mm': fx(u516['drill_mm'], 2), 'tpi20_mm': fx(IN / 20, 3),
    }

    return {
        'facts': facts, 'confused': confused, 'metric': metric, 'unified': unified, 'pipe': pipe, 'pitch_tpi': pitch_tpi,
        'form_svg': styled(svg.form_compare()), 'seal_svg': styled(svg.seal_compare()),
        'counts': {k: len(v) for k, v in fams.items()}, 'total': sum(len(v) for v in fams.values()),
    }


# ---------------------------------------------------------------- render

def data_date():
    """Date of the last commit that touched the thread data, so the edition line names the data and not
    the day the build ran. None outside a git checkout."""
    files = [os.path.join(ROOT, 'build', f) for f in ('threads.py', 'tables.py', 'drills.py')]
    try:
        out = subprocess.run(['git', '-C', ROOT, 'log', '-1', '--format=%cs', '--', *files],
                             capture_output=True, text=True, check=True).stdout.strip()
        return datetime.date.fromisoformat(out) if out else None
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None


def render(env, template, out_name, ctx):
    html = env.get_template(template).render(**ctx)
    doc = weasyprint.HTML(string=html, base_url=HERE).render()
    path = os.path.join(OUT, out_name)
    doc.write_pdf(path, output_intent='srgb', dpi=DPI, pdf_identifier=True)
    pages = len(doc.pages)
    print(f"  {out_name}: {pages} page{'s' if pages != 1 else ''}, {os.path.getsize(path) / 1024:.0f} KB")
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    fams = threads.build()
    env = jinja2.Environment(loader=jinja2.FileSystemLoader([os.path.join(HERE, 'templates'),
                                                                 os.path.join(HERE, 'styles')]),
                             autoescape=jinja2.select_autoescape(["html"]))
    today = datetime.date.today()
    when = data_date() or today
    common = {
        'site': SITE, 'colors': COLORS, 'edition': when.strftime('%B %Y'),
        'year': when.year,
    }
    missing = [f'JetBrainsMonoNL-{w}.ttf' for w in ('Regular', 'Medium', 'SemiBold', 'Bold')
               if not os.path.isfile(os.path.join(HERE, 'fonts', f'JetBrainsMonoNL-{w}.ttf'))]
    if missing:
        sys.exit(f"fonts/{', '.join(missing)} missing: the numbers would fall back to a system font")
    print('writing printables/output/')
    render(env, 'wall_chart.html', 'tap-drill-wall-chart.pdf',
           {**common, **wall_data(fams), 'qr': qr('/tap-drill-chart/'), 'qr_path': '/tap-drill-chart/'})
    render(env, 'id_guide.html', 'thread-identification-guide.pdf',
           {**common, **booklet_data(fams), 'qr': qr('/thread-identifier/'), 'qr_path': '/thread-identifier/',
            'qr_pipe': qr('/npt-vs-bsp/')})
    render(env, 'conversion_card.html', 'metric-imperial-thread-card.pdf',
           {**common, **card_data(fams), 'qr': qr('/thread-identifier/'), 'qr_path': '/thread-identifier/'})


if __name__ == '__main__':
    main()
