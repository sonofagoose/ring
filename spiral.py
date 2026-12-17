#!/usr/bin/env python3
"""The spiral-of-fifths ring: checks its geometry and its mechanism.

    python3 spiral.py           run every check and print the size tables
    python3 spiral.py --json    print the geometry that sketch.html draws
    python3 spiral.py --sketch  rebuild sketch.html from sketch_src.html with that geometry

The band carries one spiral of 21 note names, F♭ to B♯. Name i on the line of fifths
(C = 0, G = 1, F = -1, ...) sits at angle 30·i degrees and LEAD·i/12 mm along the finger.
Twelve names make one turn, so enharmonic twins (F♯ = 6, G♭ = -6) share an angle, one
turn apart. The sleeve is a nut on that spiral: one click turns it 30° and moves it
LEAD/12 along the finger, so its seven portholes always sit over the seven names of one key.

What makes it a nut is a follower riding a track. Two places for the track are checked:
  hidden  (the design): a spring-loaded ball in the band, the track cut inside the sleeve,
          the way a dive watch hides its bezel click;
  on band (fallback):   the track cut into the band, a spring tongue on the sleeve.
The track has 15 click positions and two one-way connectors, so the sleeve spins forever:
past C♯ (7 sharps) it drops to A♭, past C♭ (7 flats) it climbs to E.

Units: angles in "stops" (1 stop = 30°), lengths in mm. "Sleeve frame" means coordinates
that move with the sleeve; for key t the sleeve sits at angle t and LEAD·t/12 along the band.
"""
import json
import math
import sys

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
SHOW_MIN = 0.25      # least metal between a porthole's edge and any track or pocket
EDGE_MIN = 0.3       # least metal between a track or pocket and the sleeve's edge
BAND_WALL = 1.2
SLEEVE_WALL = 0.9
RUN_GAP = 0.05       # radial running clearance
DENSITY = {"316L steel": 8.0, "titanium": 4.43}  # g/cm³

# hidden track: ball in the band between two names, track inside the sleeve
BALL_AT = 2.5        # band angle of the ball, in stops: 75°, halfway between D and A
TRACK_SHIFT = -1.72  # track runs this far above the porthole row, inside the sleeve
TRACK_W = 0.8        # width of the track inside the sleeve
POCKET_R = 0.5       # radius of the ball's pocket in the band

# fallback: track cut into the band, follower on a spring tongue in the sleeve
BAND_TRACK_SHIFT = -2 * LEAD + 0.2  # about two turns before the names
BAND_TRACK_W = 0.7

KEYS = range(-7, 8)        # C♭ major (7 flats) to C♯ major (7 sharps)
NAMES = range(-8, 13)      # F♭ (IV of C♭) to B♯ (vii° of C♯)
PORTS = range(-1, 6)       # window cells relative to the tonic: IV I V ii vi iii vii°
SIZES = range(7, 14)

# Degree of a cell from its distance in fifths to the home cell.
FIFTHS_TO_DEGREE = {-6: "♭5", -5: "♭2", -4: "♭6", -3: "♭3", -2: "♭7", -1: "4",
                    0: "1", 1: "5", 2: "2", 3: "6", 4: "3", 5: "7", 6: "♯4"}
QUALITY = {-1: "", 0: "", 1: "", 2: "m", 3: "m", 4: "m", 5: "°"}  # fixed by window position
ROMAN = {"1": "I", "2": "II", "3": "III", "4": "IV", "5": "V", "6": "VI", "7": "VII"}


def name_width(i, cap=CAP):
    return GLYPH * cap * len(name(i)) + 0.1


PORT_W = max(name_width(i) for i in NAMES) + 2 * PORT_SIDE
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


# ---- numerals ------------------------------------------------------------------------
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
    # Cross-check against the real scales in every key: each label's number is that note's degree.
    semitones = {"1": 0, "2": 2, "3": 4, "4": 5, "5": 7, "6": 9, "7": 11}
    for t in KEYS:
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


# ---- theory on the spiral ------------------------------------------------------------
def check_spiral():
    for t in KEYS:
        shown = [name(t + r) for r in PORTS]
        assert shown == window(t)
        assert sum(len(n) - 1 for n in shown) == abs(t)
    by_angle = {}
    for i in NAMES:
        by_angle.setdefault(i % 12, []).append(i)
    for idx in by_angle.values():
        assert len({pitch(name(i)) for i in idx}) == 1, "names sharing an angle must sound the same"
        assert all(b - a == 12 for a, b in zip(idx, idx[1:])), "twins sit exactly one turn apart"
    twins = [" / ".join(name(i) for i in idx) for idx in by_angle.values() if len(idx) > 1]
    print(f"spiral: {len(NAMES)} names over {(max(NAMES) - min(NAMES)) * 30}° "
          f"({(max(NAMES) - min(NAMES)) / 12:.2f} turns); twins one turn apart: {', '.join(twins)}")
    print("spiral: all 15 keys show exactly their seven names; the accidentals showing = the key signature")


# ---- the sleeve ----------------------------------------------------------------------
def numeral_centres():
    """Sleeve-frame heights of the numerals: major rail above each porthole, minor below."""
    up = PORT_H / 2 + NUM_GAP + NUM_CAP / 2
    return {r: (LEAD * r / 12 - up, LEAD * r / 12 + up) for r in PORTS}


def sleeve_extent():
    """Straight sleeve edges that hide every name not in the window, in every key."""
    top, bottom = math.inf, -math.inf
    for t in KEYS:
        for i in NAMES:
            r = i - t
            if r not in PORTS:
                z = LEAD * r / 12
                top, bottom = min(top, z - CAP / 2 - COVER), max(bottom, z + CAP / 2 + COVER)
    for above, below in numeral_centres().values():
        top, bottom = min(top, above - NUM_CAP / 2 - COVER), max(bottom, below + NUM_CAP / 2 + COVER)
    return top, bottom


SLEEVE_TOP, SLEEVE_BOTTOM = sleeve_extent()
TRAVEL = LEAD * (max(KEYS) - min(KEYS)) / 12
BAND_TOP = SLEEVE_TOP + LEAD * min(KEYS) / 12
BAND_BOTTOM = SLEEVE_BOTTOM + LEAD * max(KEYS) / 12


def check_sleeve():
    worst = math.inf
    for size in SIZES:
        stop = mm_per_stop(size)
        assert stop - PORT_W >= 1.0, f"size {size}: bridge between portholes too thin"
        for t in KEYS:
            for i in NAMES:
                r = i - t
                if r in PORTS:
                    continue
                for p in PORTS:  # a hidden name must never peek through a porthole
                    worst = min(worst, rect_gap(wrap(r - p) * stop, LEAD * (r - p) / 12,
                                                (name_width(i) / 2, CAP / 2), (PORT_W / 2, PORT_H / 2)))
    assert worst >= COVER - 1e-9, worst
    print(f"sleeve: hides all 14 non-key names in every key; nearest hidden name is {worst:.2f} mm "
          f"from a porthole edge")
    print(f"sleeve: {SLEEVE_BOTTOM - SLEEVE_TOP:.2f} mm wide, portholes {PORT_W:.2f} × {PORT_H:.2f} mm; "
          f"it walks {TRAVEL:.2f} mm along the finger from 7♭ to 7♯")


# ---- the mechanism ---------------------------------------------------------------------
def click(v, direction):
    """Click position v (1..15, key = v - 8) after one click; +1 is sharpward."""
    if direction > 0:
        return 4 if v == 15 else v + 1     # past C♯ it drops to A♭
    return 12 if v == 1 else v - 1         # past C♭ it climbs to E


def check_endless():
    def tour(direction):
        v, seen = 8, []
        for _ in range(12):
            v = click(v, direction)
            seen.append(v - 8)
        assert v == 8, "twelve clicks bring you back to C"
        return seen
    up, down = tour(+1), tour(-1)
    for a, b in zip([0] + up, up):
        assert (pitch(name(b)) - pitch(name(a))) % 12 == 7, "every sharpward click is up a fifth"
    for a, b in zip([0] + down, down):
        assert (pitch(name(a)) - pitch(name(b))) % 12 == 7, "every flatward click is down a fifth"
    assert set(up) | set(down) == set(KEYS), "all 15 key signatures are reachable"
    assert click(4, -1) == 3 and click(12, +1) == 13, "the connectors are one-way"
    print("endless: sharpward  C → " + " → ".join(name(t) for t in up))
    print("endless: flatward   C → " + " → ".join(name(t) for t in down))
    print("endless: all 15 key signatures reachable; it spins forever both ways")


def ease(u):
    return 1 - (1 - u) ** 3


def ball():
    """Band-frame position of the spring-loaded ball."""
    return BALL_AT, TRACK_SHIFT + LEAD * BALL_AT / 12


def hidden_track(n=24):
    """The track inside the sleeve, in sleeve frame: where the band's ball travels."""
    zb = ball()[1]
    main = [(BALL_AT - t, zb - LEAD * t / 12) for t in steps(-7, 7, 14 * n)]
    # past C♯ the sleeve turns one more stop and drops to A♭; past C♭ it turns one more and climbs to E
    drop = [(BALL_AT - 7 - u, zb - LEAD * 7 / 12 + LEAD * 11 / 12 * ease(u)) for u in steps(0, 1, n)]
    climb = [(BALL_AT + 7 + u, zb + LEAD * 7 / 12 - LEAD * 11 / 12 * ease(u)) for u in steps(0, 1, n)]
    return {"main": main, "drop": drop, "climb": climb}


def check_hidden_track():
    bs, bz = ball()
    worst_name = math.inf
    for size in SIZES:  # the pocket sits between two names, clear of both
        stop = mm_per_stop(size)
        for i in NAMES:
            worst_name = min(worst_name, rect_gap(wrap(bs - i) * stop, bz - LEAD * i / 12,
                                                  (POCKET_R, POCKET_R), (name_width(i) / 2, CAP / 2)))
    assert worst_name >= COVER, worst_name
    paths = hidden_track()
    half = max(TRACK_W / 2, POCKET_R)  # the track, and the pocket passing under it mid-click
    worst_port, worst_edge = math.inf, math.inf
    for size in SIZES:
        stop = mm_per_stop(size)
        for s, z in (p for path in paths.values() for p in path):
            for r in PORTS:
                worst_port = min(worst_port, rect_gap(wrap(s - r) * stop, z - LEAD * r / 12,
                                                      (half, half), (PORT_W / 2, PORT_H / 2)))
            worst_edge = min(worst_edge, z - half - SLEEVE_TOP, SLEEVE_BOTTOM - z - half)
    assert worst_port >= SHOW_MIN, worst_port
    assert worst_edge >= EDGE_MIN, worst_edge
    print(f"hidden track: ball between D and A, {worst_name:.2f} mm clear of the nearest name; "
          f"the track inside the sleeve stays {worst_port:.2f} mm from every porthole and "
          f"{worst_edge:.2f} mm from the sleeve edge, so it never shows and the ring gets no wider")


def band_track(n=60):
    """Fallback: the track cut into the band, in band frame."""
    base = BAND_TRACK_SHIFT
    main = [(v, LEAD * v / 12 + base) for v in steps(1, 15, 14 * n // 4)]
    z15, z4 = LEAD * 15 / 12 + base, LEAD * 4 / 12 + base
    drop = [(15 + u, z15 + (z4 - z15) * ease(u)) for u in steps(0, 1, n)]  # falls fast to pass under F♭
    z1, z12 = LEAD * 1 / 12 + base, LEAD * 12 / 12 + base
    climb = [(1 - u, z1 + (z12 - z1) * u) for u in steps(0, 1, n)]
    return {"main": main, "drop": drop, "climb": climb}


def check_band_track():
    paths = band_track()
    points = [p for path in paths.values() for p in path]
    near_names, near_ports = math.inf, math.inf
    for size in (min(SIZES), max(SIZES)):
        stop = mm_per_stop(size)
        for s, z in points:
            for i in NAMES:
                near_names = min(near_names, rect_gap(wrap(s - i) * stop, z - LEAD * i / 12,
                                                      (BAND_TRACK_W / 2,) * 2, (name_width(i) / 2, CAP / 2)))
            for t in KEYS:
                for p in PORTS:
                    near_ports = min(near_ports, rect_gap(wrap(s - t - p) * stop, z - LEAD * (t + p) / 12,
                                                          (BAND_TRACK_W / 2,) * 2, (PORT_W / 2, PORT_H / 2)))
    assert near_names >= COVER and near_ports >= SHOW_MIN, (near_names, near_ports)
    shown = []
    for t in KEYS:
        edge = SLEEVE_TOP + LEAD * t / 12
        shown.append(sum(z - BAND_TRACK_W / 2 < edge for _, z in paths["main"]) / len(paths["main"]))
    print(f"band track (fallback): clear of names by {near_names:.2f} mm and of portholes by {near_ports:.2f} mm, "
          f"but past the sleeve edge {shown[7]:.0%} of it shows in C major and {max(shown):.0%} in C♯ major")


# ---- tables -----------------------------------------------------------------------------
def print_tables():
    width = BAND_BOTTOM - BAND_TOP
    print(f"\nring width = {width:.2f} mm with {CAP} mm names. Width grows 5 mm per mm of letter height:")
    for cap, gap, distance, where in [(1.2, 0.3, 250, "close up"), (1.5, 0.4, 300, "in hand"),
                                      (1.7, 0.4, 300, "in hand, easy"), (3.0, 0.6, 600, "pocket piece at arm's length")]:
        arcmin = math.degrees(2 * math.atan(cap / 2 / distance)) * 60
        estimate = width + 5 * (cap - CAP) + 4 * (gap - ROW_GAP)
        print(f"  names {cap} mm ({arcmin:.0f}′ at {distance} mm, {where}): about {estimate:.1f} mm wide")
    print("\n  US size  bore   band OD  sleeve OD  mm per stop  bridge  weight: 316L   titanium")
    sleeve_w = SLEEVE_BOTTOM - SLEEVE_TOP
    for size in SIZES:
        b = bore(size)
        band_od = b + 2 * BAND_WALL
        sleeve_id = band_od + 2 * RUN_GAP
        sleeve_od = sleeve_id + 2 * SLEEVE_WALL
        vol = (math.pi / 4) * ((band_od ** 2 - b ** 2) * width + (sleeve_od ** 2 - sleeve_id ** 2) * sleeve_w)
        vol -= 7 * PORT_W * PORT_H * SLEEVE_WALL
        grams = "    ".join(f"{vol / 1000 * d:4.1f} g" for d in DENSITY.values())
        print(f"  {size:>7}  {b:5.2f}   {band_od:5.2f}    {sleeve_od:5.2f}      {mm_per_stop(size):4.2f}"
              f"      {mm_per_stop(size) - PORT_W:4.2f}           {grams}")


# ---- geometry for the sketch --------------------------------------------------------
def geometry(size=9):
    keys = {t: {"major": name(t), "minor": name(t + 3),
                "signature": (f"{abs(t)} {'sharp' if t > 0 else 'flat'}{'s' if abs(t) > 1 else ''}" if t
                              else "no sharps or flats"),
                # in key-signature order: sharps F♯ C♯ G♯ ..., flats B♭ E♭ A♭ ...
                "accidentals": [name(t + r) for r in (PORTS if t > 0 else reversed(PORTS))
                                if len(name(t + r)) > 1]} for t in KEYS}
    bs, bz = ball()
    b = bore(size)
    band_r = b / 2 + BAND_WALL
    sleeve_r = band_r + RUN_GAP + SLEEVE_WALL
    return {
        "size": size, "mmPerStop": mm_per_stop(size), "lead": LEAD, "cap": CAP,
        "radius": {"bore": b / 2, "band": band_r, "sleeve": sleeve_r},
        "port": {"w": PORT_W, "h": PORT_H}, "numCap": NUM_CAP,
        "sleeve": {"top": SLEEVE_TOP, "bottom": SLEEVE_BOTTOM},
        "band": {"top": BAND_TOP, "bottom": BAND_BOTTOM},
        "names": [{"i": i, "label": name(i), "w": name_width(i)} for i in NAMES],
        "ports": list(PORTS),
        "numerals": {r: {"major": c[0], "minor": c[1]} for r, c in numeral_centres().items()},
        "rails": RAILS,
        "track": hidden_track(8), "trackW": TRACK_W, "ball": {"s": bs, "z": bz, "r": POCKET_R},
        "keys": keys,
    }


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
    check_spiral()
    check_numerals()
    check_sleeve()
    check_endless()
    check_hidden_track()
    check_band_track()
    print_tables()
