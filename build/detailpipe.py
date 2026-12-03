"""Detail pages for pipe threads: NPT (ASME B1.20.1) and BSP parallel G (ISO 228-1)."""
import drills
import related
import svg
import tables
from content import USES
from shell import IN, TODAY_TEXT, bar, chips, e, facts, fx, g, page, spec_table, table, webpage_ld

# ISO 7-1 taper sizes (R, Rc, Rp) that share gauge diameters with the G thread of the same size.
ISO7_SIZES = {'1/16', '1/8', '1/4', '3/8', '1/2', '3/4', '1', '1-1/4', '1-1/2', '2', '2-1/2', '3', '4'}
# Tap drill for the taper internal thread Rc without reaming, mm (Emuge chart).
RC_DRILL = {'1/16': 6.15, '1/8': 8.15, '1/4': 10.85, '3/8': 14.3, '1/2': 17.8, '3/4': 23.2, '1': 29.2}
# Tap drill for the parallel internal thread Rp, mm (Emuge chart).
RP_DRILL = {'1/16': 6.55, '1/8': 8.6, '1/4': 11.5, '3/8': 15, '1/2': 18.5, '3/4': 24, '1': 30.25}


def i5(v):
    return f"{fx(v, 5)}"


def i4(v):
    return f"{fx(v, 4)}"


def m3(v):
    return f"{fx(v * IN, 3)}"


def npt_title_drill(t):
    return t['main']['name'] if t['main'] else None


def build_npt(t, fams, prev, nxt):
    lab = t['label']
    name = t['name']
    plain = t['plain']
    tpi = t['tpi']
    main = t['main']
    if main:
        title = f'{lab}" NPT Tap Drill: {main["name"]} — {g(tpi)} TPI, ASME B1.20.1'
        dtxt = f'tap drill {main["name"]} ({fx(main["in"], 4)} in)'
        if t['std'] and t['common'] and t['common']['name'] != t['std']['name']:
            dtxt += f', or {t["std"]["name"]} per ASME B1.20.1'
    else:
        title = f'{lab}" NPT Thread Dimensions — {g(tpi)} TPI, ASME B1.20.1'
        dtxt = f'bore before tapping {fx(t["K0"], 4)} in'
    desc = (f'{lab}" NPT: {g(tpi)} TPI, pipe OD {fx(t["D"], 3)} in ({fx(t["D"] * IN, 2)} mm), {dtxt}. '
            f'Pitch Ø {fx(t["E0"], 5)} in at pipe end, 1 in 16 taper.')
    b = [f'<h1>{plain} Thread Dimensions and Tap Drill</h1>']
    lead = (f'{lab} NPT, written in full as {plain}, is the American taper pipe thread for nominal '
            f'{lab} inch pipe: {g(tpi)} threads per inch cut on a 1 in 16 taper, on pipe with an outside '
            f'diameter of {fx(t["D"], 3)} in ({fx(t["D"] * IN, 2)} mm). The nominal size names the pipe and is not a '
            f'dimension you can measure on the thread.')
    b.append(f'<p class="lead">{lead}</p>')
    use = USES.get(f'{lab} NPT')
    if use:
        b.append(f'<p>{e(use)}</p>')
    key_facts = []
    if main:
        key_facts.append(('Tap drill', main['name'], f"{fx(main['in'], 4)} in, {fx(main['mm'], 2)} mm", True))
    else:
        key_facts.append(('Bore before tapping', f"{fx(t['K0'], 4)} in", f"{fx(t['K0'] * IN, 2)} mm", True))
    key_facts += [('Threads per inch', g(tpi), f"pitch {fx(t['p'] * IN, 3)} mm", False),
                  ('Pipe outside diameter', f"{fx(t['D'], 3)} in", f"{fx(t['D'] * IN, 2)} mm", False),
                  ('Pitch Ø at hand-tight plane', f"{fx(t['E1'], 5)} in", f"{fx(t['E1'] * IN, 3)} mm", False),
                  ('Hand-tight engagement', f"{fx(t['L1'], 3)} in", f"{fx(t['turns'], 2)} threads", False),
                  ('Effective thread length', f"{fx(t['L2'], 4)} in", f"{fx(t['threads_eff'], 2)} threads", False)]
    b.append(facts(key_facts))

    fmt = lambda v, nd=5: fx(v, nd)
    dg = svg.npt_view(t, fmt)
    b.append('<section><h2>Where the diameters are measured</h2>'
             + svg.figure(dg, f'{plain} external thread. E0, E1 and E2 are pitch diameters (inches) at three '
                              f'planes along the taper; the taper is exaggerated to make it visible.', 'wide')
             + f'<p>A taper thread has no single pitch diameter. ASME B1.20.1 defines it at the end of the pipe '
               f'(E<sub>0</sub>), at the plane where a fitting stops when screwed on by hand (E<sub>1</sub>), and '
               f'at the end of the effective thread (E<sub>2</sub>). Each step of 1 in along the axis adds '
               f'1/16 in to the diameter.</p></section>')

    wrench = 3 if t['D'] <= 2.375 else 2
    rows = [
        ('Pipe outside diameter D', f"{fx(t['D'], 4)}", m3(t['D'])),
        ('Pitch P', i5(t['p']), m3(t['p'])),
        ('Pitch diameter at pipe end E<sub>0</sub>', i5(t['E0']), m3(t['E0'])),
        ('Pitch diameter at hand-tight plane E<sub>1</sub>', i5(t['E1']), m3(t['E1'])),
        ('Pitch diameter at end of effective thread E<sub>2</sub>', i5(t['E2']), m3(t['E2'])),
        ('Hand-tight engagement L<sub>1</sub>', i4(t['L1']), m3(t['L1'])),
        ('Effective thread length L<sub>2</sub>', i4(t['L2']), m3(t['L2'])),
        ('Minor diameter at pipe end K<sub>0</sub>', i4(t['K0']), m3(t['K0'])),
        ('Thread height h (0.8 × P)', i5(t['h']), m3(t['h'])),
    ]
    rows2 = [
        ('Threads per inch', g(tpi)),
        ('Flank angle', '60° (30° each side)'),
        ('Taper', '1 in 16 on diameter (3/4 in per foot)'),
        ('Taper angle to the axis', '1° 47′ (1.7899°)'),
        ('Threads engaged by hand', f"{fx(t['turns'], 2)}"),
        ('Wrench make-up', f"{wrench} threads"),
    ]
    b.append(f'<section><h2>{plain} dimensions</h2>'
             + spec_table(rows, f"{plain} dimensions", ('Dimension', 'in', 'mm'))
             + spec_table(rows2, f"{plain} thread data", ('Property', 'Value'))
             + '<p class="small muted">Basic dimensions from ASME B1.20.1 Table 2. Millimetre values are '
               'conversions.</p></section>')

    # tap drill
    b.append(npt_tap(t))

    # make-up
    total = t['L1'] + wrench * t['p']
    b.append(f'<section><h2>How far {lab} NPT screws in</h2>'
             f'<p>A {lab} NPT fitting turns in by hand for {fx(t["L1"], 3)} in ({fx(t["L1"] * IN, 1)} mm), about '
             f'{fx(t["turns"], 1)} threads, before the flanks meet. The standard then allows {wrench} more threads of '
             f'wrench make-up, for a total engagement of about {fx(total, 3)} in ({fx(total * IN, 1)} mm). '
             f'Tolerance on the hand-tight position is one thread either way, so a joint that stops a turn early '
             f'or late is still within the standard.</p>'
             f'<p>NPT threads do not seal by themselves. The crests and roots leave a spiral gap, so '
             f'ASME B1.20.1 calls for a sealant (PTFE tape or pipe compound) where the joint must be '
             f'pressure-tight. Dryseal NPTF threads to ASME B1.20.3 have the same pitch and taper but '
             f'controlled crests and roots that seal without it.</p></section>')

    # BSP counterpart
    gt = next((x for x in fams['bsp'] if x['label'] == lab), None)
    if gt:
        same = 'the same pitch' if abs(gt['tpi'] - tpi) < 1e-9 else 'a different pitch'
        rows = [(f'{plain} (this thread)', g(tpi), f"{fx(t['D'] * IN, 3)}", f"{fx(t['D'], 4)}", '60°', '1 in 16'),
                (f'<a href="{gt["url"]}">{gt["name"]} (BSPP)</a>', g(gt['tpi']), f"{fx(gt['d'], 3)}",
                 f"{fx(gt['d'] / IN, 4)}", '55°', 'parallel')]
        b.append(f'<section><h2>{lab} NPT against {gt["name"]} BSP</h2>'
                 f'<p>The British Standard Pipe thread of the same nominal size has {same} '
                 f'({g(gt["tpi"])} against {g(tpi)} threads per inch), a 55° flank angle instead of 60° and a '
                 f'major diameter of {fx(gt["d"], 3)} mm against {fx(t["D"] * IN, 3)} mm. '
                 + ('Because the pitch matches, the two will screw together for a turn or two, but the flanks '
                    'do not mate and the joint will leak. ' if same == 'the same pitch' else
                    'The two do not screw together properly. ')
                 + 'Use an adapter.</p>'
                 + table(['Thread', 'TPI', 'Major Ø (mm)', 'Major Ø (in)', 'Flank angle', 'Taper'], rows,
                         'chart', label=f"{lab} NPT compared with {gt['name']}", rowcls=['rec', ''])
                 + '<p class="small"><a href="/npt-vs-bsp/">NPT vs BSP in detail</a></p></section>')

    links = []
    if prev:
        links.append((f"← {prev['plain']}", prev['url']))
    if nxt:
        links.append((f"{nxt['plain']} →", nxt['url']))
    links += [('All NPT sizes', '/pipe-threads/'), ('BSP thread chart', '/bsp/'),
              ('Tap drill chart', '/tap-drill-chart/'), ('Thread identifier', '/thread-identifier/')]
    b.append('<section><h2>Related sizes and tools</h2>' + chips(links) + '</section>')
    b += filter(None, [related.npt(t)])
    b.append(f'<p class="small muted">Sources: ASME B1.20.1 (dimensions, Table 2; suggested drills, Appendix), '
             f'Machinery’s Handbook and tap makers’ charts (shop tap drill sizes). <a href="/about/#sources">How this site checks '
             f'its data</a>. Last reviewed {TODAY_TEXT}.</p>')
    schema = [webpage_ld(t['url'], title, desc, {'@type': 'Thing', 'name': f"{plain} pipe thread"})]
    return page(t['url'], title, desc, '\n'.join(b), trail=[('NPT Pipe Threads', '/pipe-threads/'),
                                                             (f'{lab} NPT', None)],
                schema=schema, og_image='/pipe-threads/og-image.png')


def npt_tap(t):
    lab = t['label']
    out = [f'<section id="tap-drill"><h2>{lab} NPT tap drill size</h2>']
    if not t['main']:
        out.append(f'<div class="answer"><p>Bore before tapping {lab} NPT: <span class="big">{fx(t["K0"], 4)} in '
                   f'({fx(t["K0"] * IN, 2)} mm)</span></p><p>This is K<sub>0</sub>, the basic minor diameter at the '
                   f'small end of the thread.</p></div>'
                   f'<p>No tap drill is published for {lab} NPT. Threads this large are bored or milled, and '
                   f'ASME B1.20.1 gives the minor diameter K<sub>0</sub> as the basis for the hole size. Taper the '
                   f'bore at 1 in 16 where full threads are needed over the whole engagement.</p></section>')
        return ''.join(out)
    m = t['main']
    out.append(f'<div class="answer"><p>Tap drill for {lab} NPT: <span class="big">{m["name"]} '
               f'({fx(m["in"], 4)} in, {fx(m["mm"], 2)} mm)</span></p>')
    differ = bool(t['std'] and t['std']['name'] != m['name'])
    if differ:
        out.append(f'<p>This is the size printed on standard tap drill charts. ASME B1.20.1 suggests the '
                   f'slightly smaller {t["std"]["name"]} ({fx(t["std"]["in"], 4)} in) for a fuller thread.</p></div>')
    elif t['std']:
        out.append('<p>Standard tap drill charts and ASME B1.20.1 give the same size.</p></div>')
    else:
        out.append('<p>From the pipe tap drill table in Machinery’s Handbook. ASME B1.20.1 suggests drills '
                   'only up to the 2-1/2 size.</p></div>')
    rows, rc = [], []
    k0 = t['K0']
    rows.append(['Standard tap drill chart<span class="tag">usual choice</span>', m['name'],
                 f"{fx(m['in'], 4)}", f"{fx(m['mm'], 2)}", f"{fx(m['in'] - k0, 4, True)}"])
    rc.append('rec')
    if t['std']:
        rows.append(['Drill only, no reaming (ASME B1.20.1)',
                     t['std']['name'], f"{fx(t['std']['in'], 4)}", f"{fx(t['std']['mm'], 2)}",
                     f"{fx(t['std']['in'] - k0, 4, True)}"])
        rc.append('')
    if t['ream']:
        rows.append(['Drill, then taper ream (ASME B1.20.1)', t['ream']['name'], f"{fx(t['ream']['in'], 4)}",
                     f"{fx(t['ream']['mm'], 2)}", f"{fx(t['ream']['in'] - k0, 4, True)}"])
        rc.append('')
    out.append(table(['Method', 'Drill', 'in', 'mm', 'Against K0 (in)'], rows, 'chart',
                     label=f"Tap drills for {lab} NPT", rowcls=rc))
    txt = (f'<p>The hole for a taper tap is a compromise, because a straight drilled hole meets a tapered '
           f'thread. The minor diameter of the thread is {fx(k0, 4)} in at the small end (K<sub>0</sub>) and grows '
           f'by 1/16 in per inch of depth.')
    if differ:
        txt += (f' The chart size of {m["name"]} is {fx(m["in"] - t["std"]["in"], 4)} in larger than the '
                f'{t["std"]["name"]} the standard suggests: it taps more easily but leaves shallower threads at '
                f'the bottom of the hole. Use the smaller drill where the joint has to hold high pressure or '
                f'the material is soft.')
    txt += (' For the fullest thread, drill with the reaming size and follow with a 1 in 16 taper pipe reamer.'
            if t['ream'] else '') + '</p>'
    out.append(txt)
    out.append('<p class="small muted">ASME B1.20.1 notes that its suggested drills do not guarantee fully '
               'formed threads over the whole hand-tight length.</p></section>')
    return ''.join(out)


def bsp_pct(t, drill):
    return (t['d'] - drill) / (2 * t['h']) * 100


def build_bsp(t, fams, prev, nxt):
    lab = t['label']
    name = t['name']
    tpi = t['tpi']
    title = f"{name} BSP Tap Drill: {t['drill_name']}, {tpi} TPI — ISO 228-1"
    desc = (f"{name} (BSPP {lab} in): tap drill {t['drill_name']}, {tpi} TPI, pitch {fx(t['p'], 3)} mm. "
            f"Major Ø {fx(t['d'], 3)} mm ({fx(t['d'] / IN, 4)} in), pitch Ø {fx(t['d2'], 3)} mm, minor Ø {fx(t['d1'], 3)} mm. "
            f"55° parallel thread.")
    b = [f'<h1>{name} BSP Thread Dimensions and Tap Drill</h1>']
    lead = (f'{name} is the parallel British Standard Pipe thread (BSPP) of nominal size {lab}: {tpi} threads '
            f'per inch on a 55° Whitworth form with rounded crests and roots, and a major diameter of '
            f'{fx(t["d"], 3)} mm ({fx(t["d"] / IN, 4)} in). The size names the bore of the pipe it was once cut on, '
            f'so nothing on the thread measures {lab} inch.')
    b.append(f'<p class="lead">{lead}</p>')
    if not t['in_iso']:
        b.append(f'<div class="note"><p>{name} is not one of the sizes in ISO 228-1. It appears in '
                 f'manufacturers’ thread tables with the dimensions below, which follow the same Whitworth '
                 f'proportions, but fittings in this size are uncommon.</p></div>')
    use = USES.get(name)
    if use:
        b.append(f'<p>{e(use)}</p>')
    b.append(facts([
        ('Tap drill', t['drill_name'], f"{fx(t['drill_in'], 4)} in, {fx(bsp_pct(t, t['drill_mm']), 0)}% thread", True),
        ('Threads per inch', str(tpi), f"pitch {fx(t['p'], 3)} mm", False),
        ('Major diameter', f"{fx(t['d'], 3)} mm", f"{fx(t['d'] / IN, 4)} in", False),
        ('Pitch diameter', f"{fx(t['d2'], 3)} mm", f"{fx(t['d2'] / IN, 4)} in", False),
        ('Minor diameter', f"{fx(t['d1'], 3)} mm", f"{fx(t['d1'] / IN, 4)} in", False),
        ('Thread height', f"{fx(t['h'], 3)} mm", f"{fx(t['h'] / IN, 4)} in", False),
    ]))
    labels = {'p': f"P = {fx(t['p'], 3)} mm", 'maj': ('major Ø d', f"{fx(t['d'], 3)} mm"),
              'pit': ('pitch Ø d2', f"{fx(t['d2'], 3)} mm"), 'min': ('minor Ø d1', f"{fx(t['d1'], 3)} mm"),
              'h': f"h = {fx(t['h'], 3)} mm", 'r': f"r = {fx(t['r'], 3)}"}
    dg = svg.bsp_view(labels, f"Whitworth profile of {name}: 55 degree flanks with rounded crests and roots, "
                              f"pitch {fx(t['p'], 3)} mm, major diameter {fx(t['d'], 3)} mm, pitch diameter "
                              f"{fx(t['d2'], 3)} mm, minor diameter {fx(t['d1'], 3)} mm.")
    b.append('<section><h2>Thread profile</h2>'
             + svg.figure(dg, f"Whitworth profile with the {name} dimensions. Crests and roots are rounded to a "
                              f"radius of {fx(t['r'], 3)} mm.")
             + '</section>')
    rows = [
        ('Major diameter d = D', f"{fx(t['d'], 3)}", f"{fx(t['d'] / IN, 4)}"),
        ('Pitch diameter d<sub>2</sub> = D<sub>2</sub>', f"{fx(t['d2'], 3)}", f"{fx(t['d2'] / IN, 4)}"),
        ('Minor diameter d<sub>1</sub> = D<sub>1</sub>', f"{fx(t['d1'], 3)}", f"{fx(t['d1'] / IN, 4)}"),
        ('Pitch P', f"{fx(t['p'], 3)}", f"{fx(t['p'] / IN, 5)}"),
        ('Thread height h (0.640327 × P)', f"{fx(t['h'], 3)}", f"{fx(t['h'] / IN, 4)}"),
        ('Crest and root radius r (0.137329 × P)', f"{fx(t['r'], 3)}", f"{fx(t['r'] / IN, 4)}"),
        ('Height of fundamental triangle H', f"{fx(t['H'], 3)}", f"{fx(t['H'] / IN, 4)}"),
    ]
    rows2 = [('Threads per inch', str(tpi)), ('Flank angle', '55° (27.5° each side)'),
             ('Taper', 'none (parallel thread)')]
    src = 'ISO 228-1 Table 1' if t['in_iso'] else 'manufacturers’ tables (size not in ISO 228-1)'
    b.append(f'<section><h2>{name} dimensions</h2>'
             + spec_table(rows, f"{name} dimensions", ('Dimension', 'mm', 'in'))
             + spec_table(rows2, f"{name} thread data", ('Property', 'Value'))
             + f'<p class="small muted">Basic dimensions from {src}. Inch values are conversions.</p></section>')

    # tap drill options
    rec = t['drill_mm']
    cands = [v for v in drills.METRIC if 50 <= bsp_pct(t, v) <= 95]
    if rec not in cands:
        cands.append(rec)
    cands = sorted(sorted(cands, key=lambda v: abs(v - rec))[:6])
    rows, rc = [], []
    for v in cands:
        isr = abs(v - rec) < 1e-9
        rows.append([f"{g(v, 2)} mm" + ('<span class="tag">recommended</span>' if isr else ''), f"{fx(v, 2)}",
                     f"{fx(v / IN, 4)}", f"{fx(bsp_pct(t, v), 0)}%", bar(bsp_pct(t, v))])
        rc.append('rec' if isr else '')
    tb = table(['Drill', 'mm', 'in', '% thread', 'Thread engagement'], rows, 'chart',
               label=f"Tap drill options for {name}", rowcls=rc)
    tb = tb.replace('<td class="n"><span class="bar"', '<td class="barcell"><span class="bar"')
    b.append(f'<section id="tap-drill"><h2>{name} tap drill size</h2>'
             f'<div class="answer"><p>Tap drill for {name}: <span class="big">{t["drill_name"]} '
             f'({fx(t["drill_in"], 4)} in)</span></p><p>This is {fx(rec - t["d1"], 2)} mm over the basic minor '
             f'diameter of {fx(t["d1"], 3)} mm and leaves about {fx(bsp_pct(t, rec), 0)}% thread.</p></div>'
             f'<p>ISO 228-1 puts the whole tolerance on the minor diameter of the internal thread above the '
             f'basic size, so the hole is always drilled larger than {fx(t["d1"], 3)} mm. Drilling to the '
             f'basic minor diameter itself leaves the tap cutting on its full profile and risks breaking it.</p>'
             + tb
             + '<p class="small muted">% thread = (major diameter − drill diameter) ÷ (2 × thread height).</p>'
             + '</section>')

    # taper version
    if lab in ISO7_SIZES:
        extra = ''
        if lab in RC_DRILL:
            extra = (f' The tap drill for the taper internal thread Rc{lab} is {g(RC_DRILL[lab], 2)} mm, and for '
                     f'the parallel internal thread Rp{lab} it is {g(RP_DRILL[lab], 2)} mm; both are smaller '
                     f'than the {t["drill_name"]} used for {name}.')
        b.append(f'<section><h2>{name} and the tapered R{lab} (BSPT)</h2>'
                 f'<p>The taper thread of ISO 7-1 (EN 10226), written R{lab} for the male and Rc{lab} or Rp{lab} '
                 f'for the female, has the same {tpi} threads per inch and the same 55° form as {name}, and '
                 f'at its gauge plane it has the same diameters. It differs in being cut on a 1 in 16 taper and '
                 f'in sealing on the thread with a sealant. The male R{lab} mates with a taper Rc{lab} or a '
                 f'parallel Rp{lab} female thread. Rp is not the same thing as G: the basic sizes agree but '
                 f'the tolerances do not, so a {name} port is not a specified mate for a taper male.{extra}</p></section>')
    else:
        b.append(f'<section><h2>Is there a tapered {lab} BSP?</h2><p>ISO 7-1, the standard for taper BSP '
                 f'threads (R, Rc and Rp), does not include the {lab} size. {name} exists only as a parallel '
                 f'thread.</p></section>')

    b.append(f'<section><h2>How {name} seals</h2><p>A {name} joint does not seal on its threads. ISO 228-1 is '
             f'the standard for pipe threads where the pressure-tight joint is made outside the thread: the '
             f'male fitting clamps a bonded washer, an O-ring or a flat gasket against the face of the port. '
             f'The thread only supplies the clamping force, so thread sealant is not what makes the joint '
             f'tight.</p></section>')

    nt = next((x for x in fams['npt'] if x['label'] == lab), None)
    if nt:
        same = abs(nt['tpi'] - tpi) < 1e-9
        rows = [(f'{name} (this thread)', str(tpi), f"{fx(t['d'], 3)}", f"{fx(t['d'] / IN, 4)}", '55°', 'parallel'),
                (f'<a href="{nt["url"]}">{nt["plain"]}</a>', g(nt['tpi']), f"{fx(nt['D'] * IN, 3)}",
                 f"{fx(nt['D'], 4)}", '60°', '1 in 16')]
        b.append(f'<section><h2>{name} against {lab} NPT</h2>'
                 f'<p>The American NPT thread of the same nominal size has {g(nt["tpi"])} threads per inch '
                 f'against {tpi}, a 60° flank angle and an outside diameter of {fx(nt["D"] * IN, 3)} mm against '
                 f'{fx(t["d"], 3)} mm. '
                 + ('The pitch is the same, so the parts start to screw together, but the flank angles differ '
                    'and the joint will not hold pressure. ' if same else 'The parts do not fit each other. ')
                 + 'Use an adapter.</p>'
                 + table(['Thread', 'TPI', 'Major Ø (mm)', 'Major Ø (in)', 'Flank angle', 'Taper'], rows,
                         'chart', label=f"{name} compared with {lab} NPT", rowcls=['rec', ''])
                 + '<p class="small"><a href="/npt-vs-bsp/">NPT vs BSP in detail</a></p></section>')

    links = []
    if prev:
        links.append((f"← {prev['name']}", prev['url']))
    if nxt:
        links.append((f"{nxt['name']} →", nxt['url']))
    links += [('All BSP sizes', '/bsp/'), ('NPT thread chart', '/pipe-threads/'),
              ('Tap drill chart', '/tap-drill-chart/'), ('Thread identifier', '/thread-identifier/')]
    b.append('<section><h2>Related sizes and tools</h2>' + chips(links) + '</section>')
    b += filter(None, [related.bsp(t)])
    b.append(f'<p class="small muted">Sources: ISO 228-1 (dimensions and sealing principle), ISO 7-1 (taper '
             f'threads), tap manufacturers’ drill charts. <a href="/about/#sources">How this site checks its '
             f'data</a>. Last reviewed {TODAY_TEXT}.</p>')
    schema = [webpage_ld(t['url'], title, desc, {'@type': 'Thing', 'name': f"{name} pipe thread"})]
    return page(t['url'], title, desc, '\n'.join(b), trail=[('BSP Threads', '/bsp/'), (name, None)],
                schema=schema, og_image='/pipe-threads/og-image.png')
