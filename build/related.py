"""Links to the sister sites PipeData.org and TorqueSpec.org, shown only where they add something.

The slug sets below list the pages that exist and are indexed on each site (taken from their
sitemap.xml on 2 December 2026). check.py compares every link with the sister sites' sitemaps
when their checkouts sit next to this repository.
"""
import re

from shell import cards

PIPEDATA = 'https://pipedata.org'
TORQUESPEC = 'https://torquespec.org'

# pipedata.org/pipes/nps-<slug>/ : ASME B36.10 pipe pages (NPS 1/8 to 36). 1/16 has no pipe page.
PIPE_SIZES = {'1/8', '1/4', '3/8', '1/2', '3/4', '1', '1-1/4', '1-1/2', '2', '2-1/2', '3', '3-1/2',
              '4', '5', '6', '8', '10', '12'}
# ASME B16.5 threaded flanges are made from NPS 1/2 to NPS 24.
THREADED_FLANGE_SIZES = {'1/2', '3/4', '1', '1-1/4', '1-1/2', '2', '2-1/2', '3', '3-1/2', '4', '5', '6',
                         '8', '10', '12'}

# torquespec.org/torque/m<d>/, /metric/m<d>-<class>/ and /thread/m<d>-coarse-vs-fine/
METRIC_TORQUE = {3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 18, 20, 22, 24, 27, 30, 33, 36, 39, 42, 45, 48, 52, 56, 64}
# torquespec.org/torque/<slug>/ and /imperial/<slug>-grade-<n>/ (UNC sizes; grade pages also give UNF)
INCH_TORQUE = {'#6': 'no6', '#8': 'no8', '#10': 'no10', '1/4': '1-4', '5/16': '5-16', '3/8': '3-8',
               '7/16': '7-16', '1/2': '1-2', '9/16': '9-16', '5/8': '5-8', '3/4': '3-4', '7/8': '7-8',
               '1': '1', '1-1/8': '1-1-8', '1-1/4': '1-1-4', '1-3/8': '1-3-8', '1-1/2': '1-1-2'}


def slug(size):
    return size.replace('/', '-')


def section(items, intro):
    if not items:
        return ''
    return (f'<section id="related-resources"><h2>Related resources</h2><p>{intro}</p>'
            + cards(items) + '</section>')


def npt(t):
    size = t['label']
    items = []
    if size in PIPE_SIZES:
        items.append((f'NPS {size} pipe dimensions',
                      'Outside diameter, wall thickness and weight for every schedule of the pipe this '
                      'thread is cut on (ASME B36.10).',
                      f'{PIPEDATA}/pipes/nps-{slug(size)}/'))
    if size in THREADED_FLANGE_SIZES:
        items.append(('Threaded flanges, ASME B16.5',
                      'Flanges tapped with an NPT thread: dimensions and bolting by pressure class.',
                      f'{PIPEDATA}/flanges/threaded/'))
    if items:
        items.append(('Pipe end connections',
                      'When to thread a pipe end, and when to bevel it for welding or leave it plain.',
                      f'{PIPEDATA}/guides/pipe-end-connections/'))
    return section(items, 'Pipe and fitting data on our sister site PipeData.org.')


def bsp(t):
    size = t['label']
    if size not in PIPE_SIZES:
        return ''
    items = [(f'NPS {size} pipe dimensions',
              'Outside diameter, wall thickness and weight by schedule for pipe of the same nominal size '
              '(ASME B36.10).',
              f'{PIPEDATA}/pipes/nps-{slug(size)}/'),
             ('NPS and DN explained',
              'How the inch and metric nominal pipe sizes relate to each other and to the real diameter.',
              f'{PIPEDATA}/guides/nps-vs-dn-explained/')]
    return section(items, 'Pipe data on our sister site PipeData.org. G threads are also cut on ISO 65 tube, '
                          'which has nearly the same outside diameter as ASME pipe of the same size.')


def screw(t):
    fam = t['family']
    if fam in ('metric', 'metric-fine'):
        d = t['d']
        if d != int(d) or int(d) not in METRIC_TORQUE:
            return ''
        n = int(d)
        items = [(f'M{n} bolt torque', f'Tightening torque for M{n} bolts by property class.',
                  f'{TORQUESPEC}/torque/m{n}/')]
        if fam == 'metric':
            items += [(f'M{n} class 8.8 torque', 'Torque for dry, oiled, plated and other finishes.',
                       f'{TORQUESPEC}/metric/m{n}-8.8/'),
                      (f'M{n} class 10.9 torque', 'Torque for dry, oiled, plated and other finishes.',
                       f'{TORQUESPEC}/metric/m{n}-10.9/')]
        else:
            items.append((f'M{n} coarse vs fine torque',
                          f'How a fine pitch changes the tightening torque at M{n}.',
                          f'{TORQUESPEC}/thread/m{n}-coarse-vs-fine/'))
        return section(items, 'Bolt torque values on our sister site TorqueSpec.org.')
    if fam in ('unc', 'unf'):
        s = INCH_TORQUE.get(t['label'])
        if not s:
            return ''
        lab = t['label'] + ('' if t['label'].startswith('#') else '"')
        items = [(f'{lab} bolt torque', 'Tightening torque by SAE grade for this diameter.',
                  f'{TORQUESPEC}/torque/{s}/'),
                 (f'{lab} Grade 5 torque', 'Torque for dry, oiled, plated and other finishes, UNC and UNF.',
                  f'{TORQUESPEC}/imperial/{s}-grade-5/'),
                 (f'{lab} Grade 8 torque', 'Torque for dry, oiled, plated and other finishes, UNC and UNF.',
                  f'{TORQUESPEC}/imperial/{s}-grade-8/')]
        return section(items, 'Bolt torque values on our sister site TorqueSpec.org.')
    return ''


def all_links(fams):
    """Every external URL the thread pages link to, for check.py."""
    out = set()
    for fam, fn in (('npt', npt), ('bsp', bsp), ('metric', screw), ('metric-fine', screw),
                    ('unc', screw), ('unf', screw), ('unef', screw)):
        for t in fams[fam]:
            out.update(re.findall(r'href="(https://[^"]+)"', fn(t)))
    return out

