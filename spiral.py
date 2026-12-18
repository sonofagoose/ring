#!/usr/bin/env python3
"""The spiral-of-fifths ring: checks its geometry and its mechanism.

    python3 spiral.py           run every check and print the tables
    python3 spiral.py --json    print the geometry that sketch.html draws (the free-spin ring)
    python3 spiral.py --sketch  rebuild sketch.html from sketch_src.html with that geometry
    python3 spiral.py --strips  draw the two flat strips for a size 9 ring (share/flat-strips-size9.svg)

The band carries one spiral of note names on the line of fifths: name i (C = 0, G = 1,
F = -1, ...) sits at angle 30·i degrees and LEAD·i/12 mm along the finger. Twelve names make
one turn, so enharmonic twins (F♯ = 6, G♭ = -6) share an angle, one turn apart. The sleeve
is a nut on that spiral: turning it 30° moves it LEAD/12 along the finger, so its seven
portholes always sit over the seven names of one key.

What makes the sleeve a nut is one pin riding one groove: the pin is pressed into the band
between two names, the groove is cut inside the sleeve, and neither ever shows. Three groove
shapes are checked:
  free spin   a plain helix with a stop at each end: all 15 key signatures, C♭ to C♯;
              no clicks, no spring; about 1.2 turns from end to end. With two parts, the pin
              is a bump punched up from the band after the sleeve is on
  endless 12  a closed loop, one turn up the helix and a ramp back down one thread, so it
              spins forever through the 12 keys D♭ to F♯; still no spring
  clicks      15 click positions and two one-way shortcuts, so it spins forever through all
              15 keys; the pin must be a spring-loaded ball (a click-pen mechanism)

A fourth version has no groove at all: two parts, the sleeve spinning and sliding freely
between flared band edges (check_free_slide).

Units: angles in "stops" (1 stop = 30°), lengths in mm. "Sleeve frame" means coordinates that
move with the sleeve; in key t the sleeve sits at angle t and LEAD·t/12 along the band.
"""
import json
import math
import sys
from dataclasses import dataclass

from ring_math import bore, name, pitch, window

# ---- design choices (mm) ---------------------------------------------------------------
CAP = 1.5            # height of the note names
ROW_GAP = 0.4        # space between a name and its enharmonic twin one turn away
LEAD = CAP + ROW_GAP # how far the spiral advances along the finger per turn
GLYPH = 0.62         # width of one glyph as a fraction of its height
PORT_PAD = 0.15      # porthole opening beyond the letters, above and below
PORT_SIDE = 0.45     # porthole opening beyond the widest name, left and right
COVER = 0.15         # least metal between a hidden name and a porthole or a sleeve edge
NUM_CAP = 1.1        # numerals on the sleeve
NUM_GAP = 0.25       # porthole edge to numeral
SHOW_MIN = 0.25      # least metal between a porthole's edge and the groove or the pin
EDGE_MIN = 0.3       # least metal between the groove or the pin and the sleeve's edge
TRACK_W = 1.2        # width of the groove inside the sleeve: clears the 1.0 mm bump by 0.1 mm a side
PIN_R = 0.5          # radius of the bump or pin on the band (or of the ball's pocket)
FLARE = 0.9          # free slide: each flared band edge that keeps the sleeve on (an estimate)
BAND_WALL = 1.2
SLEEVE_WALL = 0.9
RUN_GAP = 0.10       # radial running clearance, Option A: 0.2 mm on the diameter, inside the 0.1-0.3 mm spinner rings use
RUN_GAP_SCREW = 0.05 # Option B: 0.1 mm on the diameter, so the bump cannot ride out of its groove
BUMP_H = 0.35        # Option B bump height (estimate): engages at least 0.25 mm at the widest gap
GROOVE_D = 0.40      # Option B groove depth (estimate): clears the bump, leaves 0.5 mm of sleeve wall
DENSITY = {"316L steel": 8.0, "titanium": 4.43}  # g/cm³

PORTS = range(-1, 6)       # window cells relative to the tonic: IV I V ii vi iii vii°
SIZES = range(7, 14)
ALL_KEYS = range(-7, 8)    # C♭ major (7 flats) to C♯ major (7 sharps)

# Degree of a cell from its distance in fifths to the home cell.
FIFTHS_TO_DEGREE = {-6: "♭5", -5: "♭2", -4: "♭6", -3: "♭3", -2: "♭7", -1: "4",
                    0: "1", 1: "5", 2: "2", 3: "6", 4: "3", 5: "7", 6: "♯4"}
QUALITY = {-1: "", 0: "", 1: "", 2: "m", 3: "m", 4: "m", 5: "°"}  # fixed by window position
ROMAN = {"1": "I", "2": "II", "3": "III", "4": "IV", "5": "V", "6": "VI", "7": "VII"}


def name_width(i, cap=CAP):
    return GLYPH * cap * len(name(i)) + 0.1


PORT_W = max(name_width(i) for i in range(-8, 13)) + 2 * PORT_SIDE
PORT_H = CAP + 2 * PORT_PAD


def mm_per_stop(size):
    return math.pi * (bore(size) + 2 * BAND_WALL) / 12


def wrap(ds):
    """Shortest signed angular distance, in stops."""
    return (ds + 6) % 12 - 6


def rect_gap(dx, dz, half_a, half_b):
    """Gap between two axis-aligned rectangles whose centres are dx, dz apart."""
    gx = abs(dx) - half_a[0] - half_b[0]
    gz = abs(dz) - half_a[1] - half_b[1]
    if gx > 0 and gz > 0:
        return math.hypot(gx, gz)
    return max(gx, gz)


def steps(a, b, n):
    return [a + (b - a) * k / n for k in range(n + 1)]


def ease(u):
    return 1 - (1 - u) ** 3


# ---- numerals (the same on every version) ------------------------------------------------
def numeral(r, home, style):
    """Label for window cell r when the cell `home` is called 1."""
    degree = FIFTHS_TO_DEGREE[r - home]
    quality = QUALITY[r]
    if style == "nashville":
        return degree + quality
    accidental = degree[:-1] if home == 0 else ""     # classical minor drops the flats
    roman = ROMAN[degree[-1]]
    return accidental + (roman.lower() if quality in ("m", "°") else roman) + ("°" if quality == "°" else "")


RAILS = {
    "major": {style: [numeral(r, 0, style) for r in PORTS] for style in ("nashville", "roman")},
    "minor": {style: [numeral(r, 3, style) for r in PORTS] for style in ("nashville", "roman")},
}


def check_numerals():
    assert RAILS["major"]["nashville"] == ["4", "1", "5", "2m", "6m", "3m", "7°"]
    assert RAILS["minor"]["nashville"] == ["♭6", "♭3", "♭7", "4m", "1m", "5m", "2°"]
    assert RAILS["major"]["roman"] == ["IV", "I", "V", "ii", "vi", "iii", "vii°"]
    assert RAILS["minor"]["roman"] == ["VI", "III", "VII", "iv", "i", "v", "ii°"]
    semitones = {"1": 0, "2": 2, "3": 4, "4": 5, "5": 7, "6": 9, "7": 11}
    for t in ALL_KEYS:  # each label's number really is that note's degree, in every key
        for home, scale in ((0, [0, 2, 4, 5, 7, 9, 11]), (3, [0, 2, 3, 5, 7, 8, 10])):
            tonic = pitch(name(t + home))
            for r in PORTS:
                label = numeral(r, home, "nashville").rstrip("m°")
                semis = semitones[label[-1]] - label.count("♭") + label.count("♯")
                assert (pitch(name(t + r)) - tonic) % 12 == semis % 12
                assert semis % 12 in scale
    print("numerals: major and minor rails agree with the real scale degrees in all 15 keys")
    for home in ("major", "minor"):
        for style in ("nashville", "roman"):
            print(f"  {home:<5} {style:<9}  " + "  ".join(f"{x:>4}" for x in RAILS[home][style]))


# ---- one version of the ring ----------------------------------------------------------
@dataclass(frozen=True)
class Variant:
    title: str
    keys: range
    shape: str           # "ends", "loop" or "gates"
    spring: bool         # does the pin have to be a spring-loaded ball?

    @property
    def names(self):
        return range(min(self.keys) - 1, max(self.keys) + 6)

    def click(self, t, direction):
        """Key after one step sharpward (+1) or flatward (-1); None at a stop."""
        lo, hi = min(self.keys), max(self.keys)
        if self.shape == "ends":
            n = t + direction
            return n if lo <= n <= hi else None
        if self.shape == "loop":       # one ramp joins the sharpest key to the flattest
            return lo if t == hi and direction > 0 else hi if t == lo and direction < 0 else t + direction
        if direction > 0:              # gates: past C♯ drop to A♭, past C♭ climb to E
            return -4 if t == 7 else t + 1
        return 4 if t == -7 else t - 1


FREE_SPIN = Variant("free spin", range(-7, 8), "ends", spring=False)
ENDLESS_12 = Variant("endless 12", range(-5, 7), "loop", spring=False)
CLICKS = Variant("clicks", range(-7, 8), "gates", spring=True)
VARIANTS = (FREE_SPIN, ENDLESS_12, CLICKS)


def numeral_centres():
    """Sleeve-frame heights of the numerals: major rail above each porthole, minor below."""
    up = PORT_H / 2 + NUM_GAP + NUM_CAP / 2
    return {r: (LEAD * r / 12 - up, LEAD * r / 12 + up) for r in PORTS}


def cover_extent(v):
    """Straight sleeve edges that hide every name not in the window, in every key."""
    top, bottom = math.inf, -math.inf
    for t in v.keys:
        for i in v.names:
            r = i - t
            if r not in PORTS:
                z = LEAD * r / 12
                top, bottom = min(top, z - CAP / 2 - COVER), max(bottom, z + CAP / 2 + COVER)
    for above, below in numeral_centres().values():
        top, bottom = min(top, above - NUM_CAP / 2 - COVER), max(bottom, below + NUM_CAP / 2 + COVER)
    return top, bottom


def groove(v, pin_at, shift, n=8):
    """The groove inside the sleeve, in sleeve frame: where the band's pin travels."""
    zb = shift + LEAD * pin_at / 12
    lo, hi = min(v.keys), max(v.keys)
    paths = {"main": [(pin_at - t, zb - LEAD * t / 12) for t in steps(lo, hi, (hi - lo) * n)]}
    if v.shape in ("loop", "gates"):   # past the sharpest key: one more stop, back down 11/12 of a turn
        drop_to = lo if v.shape == "loop" else -4
        paths["drop"] = [(pin_at - hi - u, zb - LEAD * (hi + (drop_to - hi) * ease(u)) / 12) for u in steps(0, 1, n * 3)]
    if v.shape == "gates":             # past the flattest key: one stop back, up 11/12 of a turn to E
        paths["climb"] = [(pin_at - lo + u, zb - LEAD * (lo + (4 - lo) * ease(u)) / 12) for u in steps(0, 1, n * 3)]
    return paths


def porthole_gap(paths, sizes):
    half = max(TRACK_W / 2, PIN_R)  # the groove, and the pin passing under it
    worst = math.inf
    for size in sizes:
        stop = mm_per_stop(size)
        for s, z in (p for path in paths.values() for p in path):
            for r in PORTS:
                worst = min(worst, rect_gap(wrap(s - r) * stop, z - LEAD * r / 12,
                                            (half, half), (PORT_W / 2, PORT_H / 2)))
    return worst


def layout(v):
    """Pick the pin's angle and the groove's height that keep the ring narrowest."""
    top, bottom = cover_extent(v)
    half = max(TRACK_W / 2, PIN_R)
    best = None
    for pin_at in [k + 0.5 for k in range(12)]:          # always between two names
        for sign in (-1, 1):
            for k in range(30):
                shift = sign * (1.6 + 0.04 * k)
                paths = groove(v, pin_at, shift)
                if porthole_gap(paths, SIZES) < SHOW_MIN:   # the same test check_variant makes
                    continue
                zs = [z for path in paths.values() for _, z in path]
                t2, b2 = min(top, min(zs) - half - EDGE_MIN), max(bottom, max(zs) + half + EDGE_MIN)
                if best is None or b2 - t2 < best[0] - 1e-9:
                    best = (b2 - t2, pin_at, shift, t2, b2)
                break                                    # the smallest shift that clears is best
    width, pin_at, shift, top, bottom = best
    travel = LEAD * (max(v.keys) - min(v.keys)) / 12
    return {"pin_at": pin_at, "shift": shift, "sleeve": (top, bottom),
            "band": (top + LEAD * min(v.keys) / 12, bottom + LEAD * max(v.keys) / 12), "travel": travel}


def check_variant(v):
    lo, hi = min(v.keys), max(v.keys)
    # every key: its seven names show, spelled right, with its key signature
    for t in v.keys:
        shown = [name(t + r) for r in PORTS]
        assert shown == window(t) and sum(len(n) - 1 for n in shown) == abs(t)
    by_angle = {}
    for i in v.names:
        by_angle.setdefault(i % 12, []).append(i)
    for idx in by_angle.values():
        assert len({pitch(name(i)) for i in idx}) == 1, "names sharing an angle must sound the same"
        assert all(b - a == 12 for a, b in zip(idx, idx[1:])), "twins sit exactly one turn apart"
    # every step is a fifth; every key can be reached
    reach, frontier = {0}, [0]
    while frontier:
        t = frontier.pop()
        for d in (1, -1):
            n = v.click(t, d)
            if n is not None:
                assert (pitch(name(n)) - pitch(name(t))) % 12 == (7 if d > 0 else 5)
                if n not in reach:
                    reach.add(n)
                    frontier.append(n)
    assert reach == set(v.keys)
    if v.shape != "ends":
        assert len({(t + 1) % 12 for t in v.keys}) == 12, "an endless version must cover all 12 angles"
    # the sleeve hides every other name, in every key and every size
    g = layout(v)
    top, bottom = g["sleeve"]
    worst = math.inf
    for size in SIZES:
        stop = mm_per_stop(size)
        assert stop - PORT_W >= 1.0, f"size {size}: bridge between portholes too thin"
        for t in v.keys:
            for i in v.names:
                r = i - t
                if r in PORTS:
                    continue
                z = LEAD * r / 12
                assert top + COVER - 1e-9 <= z - CAP / 2 and z + CAP / 2 <= bottom - COVER + 1e-9
                for p in PORTS:
                    worst = min(worst, rect_gap(wrap(r - p) * stop, LEAD * (r - p) / 12,
                                                (name_width(i) / 2, CAP / 2), (PORT_W / 2, PORT_H / 2)))
    assert worst >= COVER - 1e-9, worst
    # the pin sits between two names and the groove stays hidden
    paths = groove(v, g["pin_at"], g["shift"])
    shows = porthole_gap(paths, SIZES)
    assert shows >= SHOW_MIN, shows
    half = max(TRACK_W / 2, PIN_R)
    assert all(top + EDGE_MIN - 1e-9 <= z - half and z + half <= bottom - EDGE_MIN + 1e-9
               for path in paths.values() for _, z in path)
    pin_z = g["shift"] + LEAD * g["pin_at"] / 12
    pin_clear = min(rect_gap(wrap(g["pin_at"] - i) * mm_per_stop(size), pin_z - LEAD * i / 12,
                             (PIN_R, PIN_R), (name_width(i) / 2, CAP / 2)) for size in SIZES for i in v.names)
    assert pin_clear >= COVER, pin_clear
    width = g["band"][1] - g["band"][0]
    turns = (hi - lo) / 12
    motion = {"ends": f"{turns:.2f} turns end to end, a stop at each end",
              "loop": "spins forever; past the sharpest key it rides a ramp back down one thread",
              "gates": "spins forever; one-way shortcuts past C♯ and C♭"}[v.shape]
    print(f"{v.title:<11} {name(lo)} to {name(hi)} ({len(v.keys)} keys), ring {width:.2f} mm wide, "
          f"{'spring-loaded ball' if v.spring else 'plain pin'}; {motion}")
    print(f"{'':<11} every name hidden ({worst:.2f} mm to the nearest porthole edge), pin {pin_clear:.2f} mm "
          f"from the nearest name, groove {shows:.2f} mm from the nearest porthole")
    return g


def check_screw_fit():
    worst_gap = 2 * RUN_GAP_SCREW            # sleeve pushed fully to the far side
    engage = BUMP_H - worst_gap
    wall_left = SLEEVE_WALL - GROOVE_D
    side = (TRACK_W - 2 * PIN_R) / 2           # the bump's clearance each side, in the groove
    assert engage >= 0.25 - 1e-9 and GROOVE_D >= BUMP_H + 0.05 - 1e-9 and wall_left >= 0.45 and side >= 0.1 - 1e-9
    print(f"\nscrew fit: {2 * RUN_GAP_SCREW:.1f} mm clearance on the diameter; a bump {2 * PIN_R:.1f} mm across and {BUMP_H} mm "
          f"high runs in a groove {TRACK_W} mm wide and {GROOVE_D} mm deep ({side:.1f} mm each side), engaging it by at least "
          f"{engage:.2f} mm and leaving {wall_left:.1f} mm of sleeve wall "
          f"(free slide runs looser, {2 * RUN_GAP:.1f} mm)")


def check_reading():
    """Without clicks, how close to a key must the sleeve sit before the names read?"""
    print(f"\nreading without clicks (portholes {PORT_W:.2f} mm wide):")
    for size in (min(SIZES), max(SIZES)):
        stop = mm_per_stop(size)
        deg = 30 / stop  # degrees per mm of travel at the band surface
        wide, narrow = max(name_width(i) for i in range(-8, 13)), min(name_width(i) for i in range(-8, 13))
        full_wide, full_narrow = (PORT_W - wide) / 2 * deg, (PORT_W - narrow) / 2 * deg
        first_seen = (PORT_W + wide) / 2 * deg
        blank = stop / 2 - wide / 2 - PORT_W / 2 > 0
        print(f"  size {size}: names are whole within ±{full_wide:.1f}° (two letters) to ±{full_narrow:.1f}° "
              f"(one letter) of each key, start to appear ±{first_seen:.1f}° out; "
              f"halfway between keys (15°) the portholes are {'blank' if blank else 'not blank'}")


def check_free_slide(v=FREE_SPIN):
    """Two parts, no groove: the sleeve spins and slides freely between the band's flared edges.

    Sweep every spin and every slide position. Whenever all seven portholes hold a whole name,
    the seven names must be exactly one real key."""
    lo, hi = min(v.keys), max(v.keys)
    widths = {i: name_width(i) for i in v.names}
    slack = (PORT_H - CAP) / 2
    z_lo, z_hi = LEAD * lo / 12, LEAD * hi / 12   # the flares stop the sleeve here
    for size in (min(SIZES), max(SIZES)):
        stop = mm_per_stop(size)
        found = {}
        for ka in range(12 * 100):
            a = ka / 100
            if abs(a - round(a)) > 0.2:   # nothing sits whole in a porthole further off than this
                continue
            for kz in range(int((z_hi - z_lo) / 0.01) + 1):
                z0 = z_lo + kz * 0.01
                held = []
                for r in PORTS:
                    k = round(a + r)
                    ds = (a + r - k) * stop
                    held.append(next((i for i, w in widths.items() if (i - k) % 12 == 0
                                      and abs(ds) <= (PORT_W - w) / 2
                                      and abs(z0 + LEAD * r / 12 - LEAD * i / 12) <= slack), None))
                if None not in held:
                    found.setdefault(held[1], set()).add(tuple(held))
        for m, seen in found.items():
            assert seen == {tuple(range(m - 1, m + 6))} and [name(i) for i in seen.pop()] == window(m)
        assert set(found) == set(v.keys)
    readable = slack + 0.25 * CAP
    width = cover_extent(v)[1] - cover_extent(v)[0] + LEAD * (hi - lo) / 12 + 2 * FLARE
    print(f"\nfree slide  two parts, no groove: every spin and slide that fills all seven portholes is one of the "
          f"{len(v.keys)} keys, and nothing else ever fills them")
    print(f"{'':<11} names sit whole within ±{slack:.2f} mm of the right height and read within ±{readable:.2f} mm; keys are "
          f"{LEAD / 12:.2f} mm apart, so parked mid-way the sleeve reads {int(readable / (LEAD / 12))} keys either side of C "
          f"without sliding")
    twins = [f"{name(m)} / {name(m - 12)}" for m in v.keys if m - 12 in v.keys]
    print(f"{'':<11} " + (f"same spin, one row apart: {', '.join(twins)}" if twins else "no two keys share a spin")
          + f"; ring about {width:.1f} mm wide with {FLARE} mm flares (estimate)")


def width_options():
    """Ring width for two letter heights and two key ranges. Rows at the design letter height are
    exact (checked by layout); rows at another height use the same cover-limited formula."""
    rows = []
    for cap in (CAP, 1.3):
        lead = cap + ROW_GAP
        for keys, span, travel in (("15 keys, C♭ to C♯", 34, 14), ("12 keys, D♭ to F♯", 28, 11)):
            b = (span + travel) * lead / 12 + cap + 2 * COVER
            rows.append((cap, keys, b, b + 2 * FLARE))
    # the 12-key rows are a screw with a stop at each end (not the endless loop, whose ramp needs more room)
    exact = {"15": layout(FREE_SPIN), "12": layout(Variant("12 keys", range(-5, 7), "ends", spring=False))}
    for k, g in exact.items():  # the formula must agree with the checked layout at the design letter height
        w = g["band"][1] - g["band"][0]
        row = next(r for r in rows if r[0] == CAP and r[1].startswith(k))
        assert abs(row[2] - w) < 0.05, (k, row[2], w)
    print("\nring width, against 6 to 10 mm for typical spinner rings:")
    print("  letters  keys                 Option B (screw)  Option A (flared, +2 x {:.1f} mm)".format(FLARE))
    for cap, keys, b, a in rows:
        print(f"  {cap:.1f} mm   {keys:<20} {b:5.1f} mm          {a:5.1f} mm")
    return rows


def print_sizes(g):
    width = g["band"][1] - g["band"][0]
    sleeve_w = g["sleeve"][1] - g["sleeve"][0]
    print(f"\nfree spin, ring {width:.2f} mm wide with {CAP} mm names (each extra mm of letter adds about 5 mm):")
    print("  US size  bore   band OD  sleeve OD  mm per stop  bridge  weight: 316L   titanium   "
          "band strip  sleeve strip A / B")
    for size in SIZES:
        b = bore(size)
        band_od = b + 2 * BAND_WALL
        sleeve_id = band_od + 2 * RUN_GAP
        sleeve_od = sleeve_id + 2 * SLEEVE_WALL
        vol = (math.pi / 4) * ((band_od ** 2 - b ** 2) * width + (sleeve_od ** 2 - sleeve_id ** 2) * sleeve_w)
        vol -= 7 * PORT_W * PORT_H * SLEEVE_WALL
        grams = "    ".join(f"{vol / 1000 * d:4.1f} g" for d in DENSITY.values())
        band_strip = math.pi * (b + BAND_WALL)
        strip_a = math.pi * (band_od + 2 * RUN_GAP + SLEEVE_WALL)
        strip_b = math.pi * (band_od + 2 * RUN_GAP_SCREW + SLEEVE_WALL)
        print(f"  {size:>7}  {b:5.2f}   {band_od:5.2f}    {sleeve_od:5.2f}      {mm_per_stop(size):4.2f}"
              f"      {mm_per_stop(size) - PORT_W:4.2f}           {grams}     {band_strip:6.2f}     {strip_a:6.2f} / {strip_b:6.2f}")


# ---- geometry for the sketch --------------------------------------------------------
def geometry(v=FREE_SPIN, size=9):
    g = layout(v)
    keys = {t: {"major": name(t), "minor": name(t + 3),
                "signature": (f"{abs(t)} {'sharp' if t > 0 else 'flat'}{'s' if abs(t) > 1 else ''}" if t
                              else "no sharps or flats"),
                # in key-signature order: sharps F♯ C♯ G♯ ..., flats B♭ E♭ A♭ ...
                "accidentals": [name(t + r) for r in (PORTS if t > 0 else reversed(PORTS))
                                if len(name(t + r)) > 1]} for t in v.keys}
    b = bore(size)
    band_r = b / 2 + BAND_WALL
    return {
        "variant": v.title, "shape": v.shape, "keys": keys, "lo": min(v.keys), "hi": max(v.keys),
        "size": size, "mmPerStop": mm_per_stop(size), "lead": LEAD, "cap": CAP,
        "radius": {"bore": b / 2, "band": band_r, "sleeve": band_r + RUN_GAP + SLEEVE_WALL},
        "port": {"w": PORT_W, "h": PORT_H}, "numCap": NUM_CAP, "flare": FLARE,
        "slack": (PORT_H - CAP) / 2 + 0.25 * CAP,
        "sleeve": {"top": g["sleeve"][0], "bottom": g["sleeve"][1]},
        "band": {"top": g["band"][0], "bottom": g["band"][1]},
        "names": [{"i": i, "label": name(i), "w": name_width(i)} for i in v.names],
        "ports": list(PORTS),
        "numerals": {r: {"major": c[0], "minor": c[1]} for r, c in numeral_centres().items()},
        "rails": RAILS,
        "track": groove(v, g["pin_at"], g["shift"]), "trackW": TRACK_W,
        "ball": {"s": g["pin_at"], "z": g["shift"] + LEAD * g["pin_at"] / 12, "r": PIN_R},
    }


def strips_svg(size=9, v=FREE_SPIN):
    """A drawing of the two flat strips for one size, outer faces up: band names, sleeve windows and
    numbers, the screw's groove (on the sleeve's inner face) and bump, and Option A's flare allowance."""
    g = layout(v)
    b = bore(size)
    band_len = math.pi * (b + BAND_WALL)
    sleeve_len = math.pi * (b + 2 * BAND_WALL + 2 * RUN_GAP + SLEEVE_WALL)
    band_seam, sleeve_seam = g["pin_at"] + 6, 8.5          # halfway between names, opposite the bump; behind the windows
    bt, bb = g["band"]
    st, sb = g["sleeve"]
    x0, yb, ys = 6, 25, 25 + (bb - bt) + FLARE + 17
    yg = ys + (sb - st) + 12
    bx = lambda stop: x0 + (stop - band_seam) % 12 * band_len / 12
    sx = lambda stop: x0 + (stop - sleeve_seam) % 12 * sleeve_len / 12
    w, h = x0 + max(band_len, sleeve_len) + 26, yg + (sb - st) + 9
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" width="{w * 14:.0f}" height="{h * 14:.0f}" '
           'font-family="Barlow Semi Condensed, Arial Narrow, Arial, sans-serif">',
           f'<rect width="{w:.2f}" height="{h:.2f}" fill="#ffffff"/>',
           f'<text x="{x0}" y="7" font-size="2.6" font-weight="600" fill="#111">Flat strips, US size {size}, outer faces up (concept, not for cutting)</text>',
           f'<text x="{x0}" y="11" font-size="1.9" fill="#555">Positions are on each strip\'s centre line. Letters are drawn at finished size:</text>',
           f'<text x="{x0}" y="13.6" font-size="1.9" fill="#555">narrow them 5 to 6.5% if they are engraved before rolling.</text>']
    # band strip
    out.append(f'<text x="{x0}" y="{yb - FLARE - 2.2:.2f}" font-size="2.4" font-weight="600" fill="#111">Band: 1.2 mm sheet, {band_len:.2f} × {bb - bt:.2f} mm (Option B)</text>')
    for y in (yb - FLARE, yb + bb - bt):
        out.append(f'<rect x="{x0}" y="{y:.2f}" width="{band_len:.2f}" height="{FLARE}" fill="none" stroke="#888" stroke-width=".15" stroke-dasharray=".8 .5"/>')
    out.append(f'<text x="{x0 + band_len + 1.5:.2f}" y="{yb - FLARE + .7:.2f}" font-size="1.8" fill="#555">Option A:</text>'
               f'<text x="{x0 + band_len + 1.5:.2f}" y="{yb - FLARE + 2.7:.2f}" font-size="1.8" fill="#555">+{FLARE} mm each</text>'
               f'<text x="{x0 + band_len + 1.5:.2f}" y="{yb - FLARE + 4.7:.2f}" font-size="1.8" fill="#555">edge, flared</text>')
    out.append(f'<rect x="{x0}" y="{yb}" width="{band_len:.2f}" height="{bb - bt:.2f}" fill="#e8ebee" stroke="#222" stroke-width=".2"/>')
    for i in v.names:
        out.append(f'<text x="{bx(i):.2f}" y="{yb + LEAD * i / 12 - bt + CAP / 2:.2f}" font-size="{CAP / .7:.2f}" '
                   f'font-weight="600" text-anchor="middle" fill="#111">{name(i)}</text>')
    pz = g["shift"] + LEAD * g["pin_at"] / 12
    out.append(f'<circle cx="{bx(g["pin_at"]):.2f}" cy="{yb + pz - bt:.2f}" r="{PIN_R}" fill="#fff" stroke="#c0392b" stroke-width=".25"/>')
    out.append(f'<text x="{bx(g["pin_at"]) + 1:.2f}" y="{yb + pz - bt + 2.6:.2f}" font-size="1.8" fill="#c0392b">Option B bump</text>')
    # sleeve strip
    screw_len = math.pi * (b + 2 * BAND_WALL + 2 * RUN_GAP_SCREW + SLEEVE_WALL)
    out.append(f'<text x="{x0}" y="{ys - 2.2:.2f}" font-size="2.4" font-weight="600" fill="#111">Sleeve: 0.9 mm sheet, '
               f'{sleeve_len:.2f} mm (Option A) or {screw_len:.2f} mm (Option B) × {sb - st:.2f} mm</text>')
    out.append(f'<rect x="{x0}" y="{ys:.2f}" width="{sleeve_len:.2f}" height="{sb - st:.2f}" fill="#3a3f46" stroke="#222" stroke-width=".2"/>')
    pw = PORT_W / mm_per_stop(size) * sleeve_len / 12
    for r in PORTS:
        cx, cy = sx(r), ys + LEAD * r / 12 - st
        out.append(f'<rect x="{cx - pw / 2:.2f}" y="{cy - PORT_H / 2:.2f}" width="{pw:.2f}" height="{PORT_H}" rx=".45" fill="#fff" stroke="#111" stroke-width=".12"/>')
        for rail, home in (("major", 0), ("minor", 3)):
            zc = numeral_centres()[r][0 if rail == "major" else 1]
            out.append(f'<text x="{cx:.2f}" y="{ys + zc - st + NUM_CAP / 2:.2f}" font-size="{NUM_CAP / .7:.2f}" font-weight="600" '
                       f'text-anchor="middle" fill="{"#bfe0ff" if r == home else "#f1f3f5"}">{RAILS[rail]["nashville"][list(PORTS).index(r)]}</text>')
    # the sleeve's groove side (Option B), drawn as seen through the strip so it lines up with the face above
    out.append(f'<text x="{x0}" y="{yg - 2.2:.2f}" font-size="2.4" font-weight="600" fill="#111">'
               f'Sleeve, groove side seen through the strip (Option B): groove {TRACK_W} mm wide</text>')
    out.append(f'<rect x="{x0}" y="{yg:.2f}" width="{sleeve_len:.2f}" height="{sb - st:.2f}" fill="#e8ebee" stroke="#222" stroke-width=".2"/>')
    for r in PORTS:
        cx, cy = sx(r), yg + LEAD * r / 12 - st
        out.append(f'<rect x="{cx - pw / 2:.2f}" y="{cy - PORT_H / 2:.2f}" width="{pw:.2f}" height="{PORT_H}" rx=".45" fill="#fff" stroke="#111" stroke-width=".12"/>')
    for path in groove(v, g["pin_at"], g["shift"]).values():
        seg, prev = [], None
        for s_, z in path:
            x = sx(s_)
            if prev is not None and abs(x - prev) > sleeve_len / 2:
                out.append(f'<polyline points="{" ".join(seg)}" fill="none" stroke="#1f3fd6" stroke-width="{TRACK_W}" stroke-opacity=".35" stroke-linecap="round"/>')
                seg = []
            seg.append(f"{x:.2f},{yg + z - st:.2f}")
            prev = x
        out.append(f'<polyline points="{" ".join(seg)}" fill="none" stroke="#1f3fd6" stroke-width="{TRACK_W}" stroke-opacity=".35" stroke-linecap="round"/>')
    for x in (x0, x0 + sleeve_len):
        out.append(f'<text x="{x:.2f}" y="{yg + sb - st + 3.2:.2f}" font-size="1.8" text-anchor="{"start" if x == x0 else "end"}" fill="#555">weld seam</text>')
    for x in (x0, x0 + sleeve_len):
        out.append(f'<text x="{x:.2f}" y="{ys + sb - st + 3.2:.2f}" font-size="1.8" text-anchor="{"start" if x == x0 else "end"}" fill="#555">weld seam</text>')
    for x in (x0, x0 + band_len):
        out.append(f'<text x="{x:.2f}" y="{yb + bb - bt + FLARE + 3.2:.2f}" font-size="1.8" text-anchor="{"start" if x == x0 else "end"}" fill="#555">weld seam</text>')
    out.append("</svg>")
    return "\n".join(out)


def build_sketch(src="sketch_src.html", out="sketch.html"):
    """Write sketch.html: the page in sketch_src.html with this geometry filled in."""
    page = open(src, encoding="utf-8").read()
    assert page.count("__GEOMETRY__") == 1
    with open(out, "w", encoding="utf-8") as f:
        f.write(page.replace("__GEOMETRY__", json.dumps(geometry(), ensure_ascii=False)))
    print(f"wrote {out}")


if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(geometry(), ensure_ascii=False))
        sys.exit()
    if "--sketch" in sys.argv:
        build_sketch()
        sys.exit()
    if "--strips" in sys.argv:
        with open("share/flat-strips-size9.svg", "w", encoding="utf-8") as f:
            f.write(strips_svg())
        print("wrote share/flat-strips-size9.svg")
        sys.exit()
    check_numerals()
    print()
    layouts = {v: check_variant(v) for v in VARIANTS}
    check_free_slide()
    check_free_slide(ENDLESS_12)
    check_screw_fit()
    check_reading()
    width_options()
    print_sizes(layouts[FREE_SPIN])
