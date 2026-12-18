# Circle-of-fifths ring: research notes

17 December 2026. Facts and sources only; no design is decided here.
Section 8 lists what I could not verify. Nothing here is legal advice.

## 1. Has anyone done it?

**One real incumbent.** RetroWorks sells a stainless "Musicians Transposition Spinner Ring / Circle of Fifths" for about $18 on [Etsy](https://www.etsy.com/listing/213545014/musician-ring-music-transposition), [Amazon](https://www.amazon.com/Musicians-Transposition-Spinner-Ring-Size/dp/B00F7T3HCM) (one listing per size) and [its own store](https://shopretroworks.com/products/musicians-ring-musicians-transposition-spinner-ring).

- Search snippets show the band reading "C#/Db D D#/Eb E F F#/G": chromatic order. You line up two bands of note names to transpose.
- An Amazon reviewer calls it "a Chromatic Circle, not Circle of Fifths"; another says it works if you already know the circle.
- Nothing in any listing mentions a key window, scale degrees, key signatures or minor keys.
- The RetroWorks store itself returned a password-gated "on holiday, reopening early October 2026" page when read on 17 December 2026.

**Everything else found is static or flat.** A [steel pendant/bangle](https://itisallyouwant.com/products/circle-of-fifths-pendant-or-bangle), [Etsy circle-of-fifths jewelry](https://www.etsy.com/market/circle_of_fifths_jewelry), a [printable pendant model](https://www.cgtrader.com/3d-print-models/jewelry/pendant/pendant-circle-of-fifths-ornament-necklace-unique), flat wheels such as [Hal Leonard's Chord Wheel](https://ejazzlines.com/the-chord-wheel-book-by-jim-fleser) and a [laser-cut two-disc wheel](https://community.glowforge.com/t/spinning-circle-of-fifths/88972), and many apps.

**Not found.** No ring or other wearable that shows one key's chords through a rotating window with scale-degree numerals. Queries tried: circle of fifths spinner ring; circle of fifths ring jewelry engraved band; music theory decoder ring Kickstarter; circle of fifths ring Kickstarter/Indiegogo rotating bezel; circle of fifths watch bezel/pendant/necklace rotating; music theory ring Roman numerals / Nashville number; patent finger ring rotatable band musical notes. Not finding one is not proof none exists.

## 2. Patents

| Patent | What it is | Status (per Google Patents) |
|---|---|---|
| [US 12,424,121 B2](https://patents.google.com/patent/US12424121B2/en) "Music chord map", Michael George, filed 2023-10-19, granted 2025-09-23 | Rotating layers: rings of twelve chords in circle-of-fifths formation against rings of twelve numerals | **Active**, adjusted expiry 2044-06-05 |
| [US 6,331,668 B1](https://patents.google.com/patent/US6331668B1/en) "Method and device for musical reference", Thomas Michero, granted 2001 | Printed **cylinder under a perforated rotating sleeve**; includes a circle-of-fifths tool and key signatures | Expired (fee related; term ended 2020-08-03) |
| [US 6,031,172](https://patents.google.com/patent/US6031172A/en) "Music teaching aid", Papadopoulos / Musacus | Cylinder with seven coaxial rotating rings of chromatic note names | Expired |
| [DE 196 38 895](https://patents.google.com/patent/DE19638895A1/en) von der Heide | **Wristwatch** with a circle-of-fifths ring and a second rotatable ring marking tonic, dominant, subdominant | Lapsed 2010 |
| [US 9,076,346 B2](https://patents.google.com/patent/US9076346B2/en) "Music wheel", MIQ | Stacked flat wheels with windows revealing chord letters, Roman numerals; chromatic layout | Expired (fee related) |
| [US 4,887,507](https://patents.google.com/patent/US4887507A/en), [US 5,597,969](https://patents.google.com/patent/US5597969A/en), [US 854,572](https://patents.google.com/patent/US854572A/en) (1907) | Flat wheel, slide rule, and a 1907 rotating disc with openings showing a major scale and its relative minor | Expired |
| USD1066488 "Music theory device" (Xiaoqiang Li, granted 2025-03-11), USD1126293, USD703265 | Design patents; drawings not viewed | D1066488 active to 2040 |

**The live one, in more detail.** US 12,424,121 has 20 claims, two independent. As paraphrased from the claim text:

- Claim 1: a chord layer with three concentric rings of twelve chords (major, minor, diminished) and a numerals layer with three concentric rings of twelve symbols, rotatable relative to each other about a common axis.
- Claim 13: the same with two rings each (major and minor), each numerals ring having "twelve mode numerals".
- Dependent claims add mode labels (Lydian to Locrian) and a grouping layer that groups three major and three minor chords (plus one diminished).
- The claims do not say "flat". The description only shows flat paper, plastic or electronic versions and mentions no cylinder, band or wearable.

**What this means.**

- The general idea of a rotating mask over the circle of fifths, cylindrical versions included, is old. Nobody can patent it broadly now, which also means a competitor can copy the concept.
- A sleeve carrying only the seven in-key numerals does not have twelve numerals per ring. That is my reading of a paraphrase, not a legal opinion. Get a patent attorney's freedom-to-operate read on US 12,424,121 before selling.
- What could be protected: the look (design patent), the name (trademark), any new mechanism, and execution.

## 3. Music theory and math

All of this is checked for all 15 key signatures by `ring_math.py`.

- **A major key is seven neighbouring stops on the circle of fifths, always in the order IV I V ii vi iii vii°.** The first three are major, the next three minor, the last diminished.
- **Fold it and a key is a fixed shape.** Each relative minor sits three stops clockwise of its major. Write the circle twice, the second row shifted 90°, and every key is the same block: three cells over four.

  ```
          IV  I   V
          F   C   G
          D   A   E   B
          ii  vi  iii vii°
  ```

- **The seven letters showing are the notes of the scale.**
- **The accidentals showing are the key signature.** D major shows F♯ and C♯: two sharps. E♭ major shows A♭, E♭, B♭: three flats. Sharps turn up in the bottom row, flats in the top row.
- **Modes are the same seven stops with a different home**, in brightness order along the line: Lydian, Ionian, Mixolydian, Dorian, Aeolian, Phrygian, Locrian ([Open Music Theory](https://viva.pressbooks.pub/openmusictheory/chapter/diatonic-modes/), [brightness ordering](https://antonjazz.com/brightness-darkness/)).
- **Clicks are intervals.** One click clockwise is up a fifth, two a whole step, six a tritone. The parallel minor is three clicks counter-clockwise.
- **Twelve stops, fifteen key signatures.** Note names really live on a line of fifths, not a circle. Covering D♭ through F♯ needs two double-named cells in the top row and three in the bottom; covering G♭ as well needs three and four.
- Background: the diatonic and pentatonic sets are "maximally even" and generated by stacking fifths ([Clough and Douthett 1991](https://modelisationsavoirs.fr/atiam/biblio/Clough&DouthettJMT-1991.pdf), [summary](https://en.wikipedia.org/wiki/Maximal_evenness)). The five stops outside the C major window are the black keys, which are a pentatonic scale.

## 4. Geometry and legibility

Run `python3 ring_math.py` for the full tables; assumptions are at the top of the file.

- **One stop is 4.3 mm (US size 3) to 6.4 mm (size 13) of circumference.** That fits a two-character name up to 3 to 4.7 mm tall, so circumference is not the limit.
- **Band width is the limit.** Two rows plus the sleeve's rails:

  | Band width | Major row | Minor row | Visual angle at 550 mm |
  |---|---|---|---|
  | 9.5 mm | 3.0 mm | 2.4 mm | 19′ and 15′ |
  | 8.3 mm | 2.6 mm | 2.0 mm | 16′ and 13′ |
  | 7.5 mm | 2.2 mm | 1.8 mm | 14′ and 11′ |

- **How big letters need to be.** Guidance for displays puts the minimum near 16 arcminutes, says legibility falls off below about 18, and calls 20 to 24 comfortable ([FHWA](https://www.fhwa.dot.gov/publications/research/safety/98057/ch03.cfm), [FHWA citing MIL-STD-1472D](https://www.fhwa.dot.gov/publications/research/safety/03065/03.cfm)). At 550 mm (hand on a keyboard) that is 2.6 mm minimum and 3.2 to 3.8 mm comfortable. Held at 300 mm, 1.4 mm is enough.
- **One glance reads about 90° of a ring.** Three stops keep the outer cells at 87% of their width. A fourth stop is squeezed to 50%. Seven stops in a single row cannot be seen at once.
- **Sizes.** Pinky rings run about US 7 to 8 for men and 3 to 5 for women ([Jeweler's Touch](https://www.jewelerstouch.com/blogs/news/mens-pinky-ring-size), [KRK](https://krkjewels.com/average-pinky-ring-size-women)).

## 5. Mechanism, marking, materials

- **Clicks in a thin rotating ring exist.** Dive-watch bezels use teeth cut into the underside of the bezel and a spring; older designs use a leaf-spring ratchet and newer ones ceramic balls, at 60 or 120 clicks ([Webchronos](https://en.webchronos.net/features/55334/), [Rolex](https://www.rolex.com/watchmaking/features/bezels/unidirectional-rotatable-bezel)).
- **Clicking rings already sell to fidget buyers**, both magnetic and ratchet types (section 6). Magnetic ones are described as quieter ([Urban EDC](https://urbanedc.com/blogs/analog-field-guide/fidget-tools-haptic-coins)).
- **How spinner rings are built.** The inner band's edges are flared to trap the spinning band, using 18 to 20 gauge metal (about 1.0 to 0.8 mm) and a flaring jig ([Kernowcraft](https://www.kernowcraft.com/blogs/projects-kits/how-to-make-a-spinner-ring), [Fretz jig](https://www.gesswein.com/products/fretz-srm-spinner-ring-set)).
- **Letters.** Watchmaking engraves, then fills with paint or luminous compound ([Ressence example](https://www.crownandcaliber.com/?p=85191)). Strokes have to be thick enough to hold lume: NOMOS redrew a typeface for it ([Hodinkee mirror](https://gwern.net/doc/www/www.hodinkee.com/9a00e395f1a1bb2eb4a73ee75a46fc1b29649f8a.html)). Lumed steel bezel inserts are an off-the-shelf watch part ([example](https://luciusatelier.com/collections/bezel-inserts/products/skx013-bgw9-lumed-steel-bezel-insert-red-submariner)).
- **Skin safety.** The EU limit for prolonged skin contact is 0.5 µg/cm²/week of nickel ([EU text](https://ec.europa.eu/docsroom/documents/13044/attachments/1/translations/en/renditions/pdf)). A study measured 316L below 0.03 ([PubMed](https://pubmed.ncbi.nlm.nih.gov/9330816)). Plating steps that strip the passive layer can raise release; PVD that keeps it did not ([study](https://doaj.org/article/305664c3629c48d3890e3ef93ac7abd7)).
- **Laser tube cutting can be very fine, on the right machine.** Stent-class tube lasers handle 0.25 to 25 mm tube with a focus near 25 µm and ±0.0005 in accuracy ([Laser Focus World](https://www.laserfocusworld.com/industrial-laser-solutions/article/14216451/fiber-lasers-penetrate-the-precision-tube-cutting-industry), [IPG Versa](https://ipgphotonics.com/products/laser-systems/versa)). Those are medical-device machines. What a sheet-metal shop's laser holds on a 22 mm tube is a question for the shop.
- **Online metal printing.** JLC3DP lists SLM in 316L and titanium TC4 from $8 with ±0.3 mm tolerance ([JLC3DP](https://jlc3dp.com/)). That tolerance is too loose for a running fit without machining afterwards.
- **Safety.** Ring avulsion is uncommon; the risks named are loose rings, machinery and sports ([Cleveland Clinic](https://my.clevelandclinic.org/health/diseases/22368-ring-avulsion)).

## 6. Market

- **Price ladder.**
  - About $18: RetroWorks.
  - $60 to $150: titanium haptic coins ([Urban EDC](https://urbanedc.com/blogs/analog-field-guide/fidget-tools-haptic-coins)).
  - $70 to $167: Lautie ratchet ring ([eBay store listing](https://www.ebay.com/str/talents/Pens-Writing-Instruments/_i.html)).
  - $92 to $271: TRB Mechanic-I magnetic ring spinner, shown sold out ([edc4me](https://edc4me.com/product/mechanic-i-1)).
  - $165: Kinekt's stainless Gear Ring at its 2010 launch, sold direct with wide press ([Gizmodo](https://gizmodo.com/working-gear-ring-geared-towards-gear-heads-5461599), [Uncrate](https://uncrate.com/article/kinekt-gear-ring)).
- **Crowdfunding.** "Lord of the Chords", a music-theory card game, raised $313,494 from 3,800 backers in 2019 and about $231,000 from about 2,850 in 2020 ([Kicktraq](https://www.kicktraq.com/projects/jonng/lord-of-the-chords-the-punniest-music-theory-card/), [reprint](https://www.kicktraq.com/projects/jonng/lord-of-the-chords-bach-for-an-encore-reprint-foil/)). TheoryBoard, a theory MIDI controller, hit its $10,000 goal in three hours ([Engadget](https://www.engadget.com/theory-board-midi-controller-teaches-music-theory-182341714.html)). I found no crowdfunded chord wheel or circle-of-fifths ring.
- **How many players.** 23.7 million US adults (9.6%) played an instrument in the year to February 2020 ([NEA](https://www.arts.gov/sites/default/files/aabs-research-brief-2.pdf)). 66% say they learned one at some point ([YouGov](https://yougov.com/en-us/articles/43512-young-americans-increasingly-exposed-music)).

## 7. What the research implies

- The slot is open: the only ring in the category is a cheap novelty that is not really a circle of fifths.
- Buyers already pay $70 to $270 for a ring that clicks nicely.
- The math rewards a window: one fixed shape shows chords, scale and key signature with nothing extra engraved.
- The physical limit is band width against glance distance.

## 8. Not verified

- RetroWorks' sales and review counts, whether its Etsy and Amazon listings are still live, and whether the ring has detents. Etsy and Amazon refuse automated reads.
- Sales or ratings for Hal Leonard's Chord Wheel. I found no link between it and the Michero patent.
- The drawings of the three design patents, so I do not know what they look like.
- The full verbatim claims of US 12,424,121. I worked from a paraphrase with short quoted fragments.
- Minimum recess depth for luminous fill, wear life of DLC or PVD under a rubbing sleeve, and how badly stainless galls against itself at these loads.
- Unit costs for CNC, casting or MIM runs, and JLC3DP's minimum order.
- The legibility thresholds come from display and automotive guidance, not from jewelry.
- A planned deeper pass on materials and on market comparables was cut short; sections 5 and 6 are thinner than sections 1 to 4.
- Which making guide gave which band thickness and clearance in section 9: the figures came through a search summary that did not attribute them.
- Prices and diameter tolerance of 316L blank bands, and factory quotes for a ring to this design.
- The legal status and full claims of US 11,224,268, and whether a flared spinner ring is the kind of restriction means it claims.
- Seam-weld and engraving times for a ring this size: the figures in section 9 are industrial benchmarks, not ring jobs.

## 9. How spinner rings are made

A second pass, on production, December 2026.

- **Method.** A fixed inner band is flared at both edges to trap the spinner: flare one edge, fit the spinner, flare the other ([Working Silver](https://www.workingsilver.com/what-do-i-need-to-make-that-spinner-rings/), [Fretz jig](https://www.gesswein.com/products/fretz-srm-spinner-ring-set)).
- **Dimensions.** Hand-made silver inner bands are 18 or 20 gauge, about 10 mm wide ([Working Silver](https://www.workingsilver.com/what-do-i-need-to-make-that-spinner-rings/)). Other guides give 1.5 to 2 mm for the inner band and about 1 mm for the spinner. Most give 0.1 to 0.3 mm running clearance; one says 0.45 to 0.55 mm radial, and a hobbyist half a millimeter or less. The guides were [JewelryOnLight](https://www.jewelryonlight.com/blog/what-is-a-spinner-ring), [JewelTrendPro](https://jeweltrendpro.com/fine-jewelry/how-to-make-a-sterling-silver-spinner-ring), [Boera](https://boerajewelry.com/how-to-make-a-spinner-ring/) and [Growing Jewelry](https://growingjewelry.com/how-to-make-a-spinner-ring/).
- **Sizing.** Flaring stretches the band; allow about half a size. Spinner length = (band outside diameter + spinner thickness + 0.5 mm) × 3.14 ([Working Silver](https://www.workingsilver.com/what-do-i-need-to-make-that-spinner-rings/)). spiral.py uses the same rule with 0.2 mm (free slide) or 0.1 mm (screw) in place of the 0.5 mm.
- **Stainless.** Tool makers say to anneal stainless before flaring ([McMaster-Carr](https://www.mcmaster.com/flaring-tools), [Ham-Let](https://s29.q4cdn.com/619069826/files/doc_downloads/2025/Jan/SAE37-FLARE-2025.pdf)). One jeweler's band split at the seam while flaring ([Ganoksin](https://orchid.ganoksin.com/t/sterling-split/47262)).
- **Seams.** A 2 kW fiber laser welds a tube-blank seam in under 4 s, and the narrow heat-affected zone lets forming continue over it ([The Fabricator](https://www.thefabricator.com/thefabricator/article/laserwelding/stamping-with-a-better-idea)). That is industrial tube, not jewelry.
- **Finishing.** Tumbling in steel shot and soapy water for about an hour ([Working Silver](https://workingsilver.com/?p=43851)).
- **Marking.** Rings are engraved on a chuck rotary ([Laserax](https://laserax.com/laser-marking-machines/rotary)). Trotec gives 250 to 900 mm/s for marking stainless ([Trotec](https://www.troteclaser.com/en-sg/learn-support/helpcenter/deep-engraving-metal)).
- **Blanks.** 316L blank bands come in US 5 to 15 in half sizes, 6, 8 and 10 mm wide (±0.2 mm), 1.5 to 2.0 mm thick, from 50 per size, with no price shown ([Gold Supplier](https://www.goldsupplier.com/provide/p173655173.html)). Umicore cuts its ring blanks from tube ([Umicore](https://jim-ca.umicore.com/en/products/custom/rings)).
- **Factory prices.** 316L spinner rings list at about $0.25 to $2 a piece: $0.25 to $0.35 at a 2,800-piece minimum, $1 to $2 at 100 ([Global Sources](https://www.globalsources.com/manufacturers/spinner-ring.html)).
- **Patent.** [US 11,224,268 B2](https://patents.google.com/patent/US11224268B2/en), "Dual band spinner ring", granted 2022-01-18. As indexed, claim 1 is an inner band, an outer band and a restriction means that keeps them together while the outer band turns; claim 2 adds round members between the bands.
- **What it changed in the design.** Running clearance is now 0.2 mm on the diameter for the free slide and 0.1 mm for the screw, and the screw's groove is 1.2 mm wide so the 1.0 mm bump clears it by 0.1 mm a side. The specification's section 7 lays out a batch route of about 10 to 15 minutes' hand work a ring.
