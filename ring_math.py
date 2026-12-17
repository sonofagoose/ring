#!/usr/bin/env python3
"""Checks the music theory and the geometry behind a circle-of-fifths ring.

Run it:  python3 ring_math.py

Part 1 proves (by exhausting all 15 key signatures) the facts the ring relies on.
Part 2 turns ring sizes into letter sizes and viewing angles.
The assumptions for Part 2 are the constants just below; change them and re-run.
"""
import math

# ---- Part 2 assumptions (mm) -------------------------------------------------
BAND_WALL = 1.2    # inner band, bore to engraved surface
GAP = 0.10         # running clearance between band and sleeve
SLEEVE_WALL = 0.9  # outer sleeve
CELL_GAP = 0.6     # blank space between neighbouring note names
GLYPH_ADVANCE = 0.62  # width of one glyph / cap height (condensed sans, with tracking)

# ---- Part 1: theory ----------------------------------------------------------
LETTERS = "FCGDAEB"
SEMITONE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
MAJOR = [0, 2, 4, 5, 7, 9, 11]
DEGREE = ["I", "ii", "iii", "IV", "V", "vi", "vii°"]
MODES = {
    (0, 2, 4, 6, 7, 9, 11): "Lydian",
    (0, 2, 4, 5, 7, 9, 11): "Ionian (major)",
    (0, 2, 4, 5, 7, 9, 10): "Mixolydian",
    (0, 2, 3, 5, 7, 9, 10): "Dorian",
    (0, 2, 3, 5, 7, 8, 10): "Aeolian (minor)",
    (0, 1, 3, 5, 7, 8, 10): "Phrygian",
    (0, 1, 3, 5, 6, 8, 10): "Locrian",
}


def name(i):
    """Correctly spelled note at step i on the line of fifths (C = 0, G = 1, F = -1)."""
    j = i + 1
    accidentals = j // 7
    return LETTERS[j % 7] + ("♯" * accidentals if accidentals > 0 else "♭" * -accidentals)


def pitch(n):
    return (SEMITONE[n[0]] + n.count("♯") - n.count("♭")) % 12


def window(tonic):
    """The seven consecutive fifths that make up the major key on `tonic`."""
    return [name(tonic + k) for k in range(-1, 6)]


def check_theory():
    print("1. Every major key is seven neighbouring stops, always in the order IV I V ii vi iii vii°,")
    print("   and the accidentals showing in the window are exactly the key signature.\n")
    for tonic in range(-7, 8):
        w = window(tonic)
        home = name(tonic)
        scale = sorted(w, key=lambda n: (pitch(n) - pitch(home)) % 12)

        assert sorted((pitch(n) - pitch(home)) % 12 for n in w) == MAJOR
        assert sorted(n[0] for n in w) == sorted("ABCDEFG"), "each letter must be used once"
        assert [DEGREE[scale.index(n)] for n in w] == ["IV", "I", "V", "ii", "vi", "iii", "vii°"]

        qualities = []
        for n in w:
            root = scale.index(n)
            third = (pitch(scale[(root + 2) % 7]) - pitch(n)) % 12
            fifth = (pitch(scale[(root + 4) % 7]) - pitch(n)) % 12
            qualities.append({(4, 7): "major", (3, 7): "minor", (3, 6): "dim"}[(third, fifth)])
        assert qualities == ["major"] * 3 + ["minor"] * 3 + ["dim"]

        shown = sum(len(n) - 1 for n in w)
        assert shown == abs(tonic) and sum(len(n) > 1 for n in w) == abs(tonic)
        signature = f"{abs(tonic)}{'♯' if tonic > 0 else '♭' if tonic < 0 else ' '}"
        print(f"   {home:>2} major  {signature}   top row: {' '.join(f'{n:<2}' for n in w[:3])}"
              f"   bottom row: {' '.join(f'{n:<2}' for n in w[3:])}")

    print("\n2. Modes: same seven stops, different home stop (brightest to darkest).\n")
    w = window(0)
    for n in w:
        steps = tuple(sorted((pitch(m) - pitch(n)) % 12 for m in w))
        print(f"   home on {n}: {n} {MODES[steps]}")

    print("\n3. Clicks are intervals.\n")
    meaning = {1: "up a fifth (to the dominant key)", 2: "up a whole step", 3: "down a minor third (major to its relative minor)",
               4: "up a major third", 5: "down a half step", 6: "tritone away"}
    for k in range(1, 7):
        print(f"   {k} click{'s' if k > 1 else ' '} clockwise = {meaning[k]}")
    print("   parallel minor (C major to C minor) = the window 3 clicks counter-clockwise")

    print("\n4. Twelve stops, more than twelve spellings: cells that need two names.\n")
    for low, high, label in [(-5, 5, "11 keys, D♭ to B"), (-5, 6, "12 keys, D♭ to F♯"),
                             (-6, 6, "13 keys, G♭ to F♯"), (-7, 7, "all 15, C♭ to C♯")]:
        major_row = (high + 1) - (low - 1) + 1
        minor_row = (high + 5) - (low + 2) + 1   # ii, vi, iii and the vii° root share the bottom row
        print(f"   {label:<18} top row {max(0, major_row - 12)} double cells, bottom row {max(0, minor_row - 12)}")


# ---- Part 2: geometry --------------------------------------------------------
def bore(us_size):
    return (0.458 + 0.032 * us_size) * 25.4


def arcmin(height, distance):
    return math.degrees(2 * math.atan(height / (2 * distance))) * 60


def check_geometry():
    print("\n5. Ring size to letter size (two-glyph names such as F♯ must fit one stop).\n")
    print("   US size  bore   outside dia  mm per stop  widest cap height that fits")
    for size in range(3, 14):
        engraved = bore(size) + 2 * BAND_WALL
        outside = bore(size) + 2 * (BAND_WALL + GAP + SLEEVE_WALL)
        stop = math.pi * engraved / 12
        cap = (stop - CELL_GAP) / (2 * GLYPH_ADVANCE)
        print(f"   {size:>5}   {bore(size):5.2f}   {outside:6.2f}       {stop:4.2f}         {cap:4.2f}")
    print("   Circumference is not the limit; band width is (see 7).")

    print("\n6. How tall letters must be (16' = usual minimum, 20-24' = comfortable / dim light).\n")
    for distance, where in [(300, "ring in hand"), (450, "hand on guitar"), (550, "hand on keys"), (650, "arm's length")]:
        needs = ", ".join(f"{a}' = {2 * distance * math.tan(math.radians(a / 60) / 2):.1f} mm" for a in (16, 20, 24))
        print(f"   {distance} mm ({where}): {needs}")

    print("\n7. Band width for two rows plus the sleeve's two rails.\n")
    for major, minor, rail in [(3.0, 2.4, 1.4), (2.6, 2.0, 1.2), (2.2, 1.8, 1.1)]:
        width = major + minor + 0.5 + 2 * rail + 2 * 0.4
        print(f"   major row {major} mm, minor row {minor} mm -> band about {width:.1f} mm wide; "
              f"at 550 mm they read as {arcmin(major, 550):.0f}' and {arcmin(minor, 550):.0f}'")

    print("\n8. How much of a ring one glance can read (a cell θ off-axis is squeezed to cos θ of its width).\n")
    for label, outer in [("3 stops (IV I V)", 30), ("4 stops (ii vi iii vii°)", 60), ("7 stops in one row", 90)]:
        print(f"   {label:<26} outermost cell {outer}° off-axis -> {math.cos(math.radians(outer)) * 100:.0f}% width")


if __name__ == "__main__":
    check_theory()
    check_geometry()
