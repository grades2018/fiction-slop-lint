# Changelog

## Unreleased

- `body-jaw` now also catches a dropped jaw ("her jaw dropped", "his jaw fell open") and gritted or clenched teeth ("she gritted her teeth", "through clenched teeth"). Dropped wrenches, the jaws of a vise, and grinding coffee stay clean. Rule count unchanged at 99.

- `body-chill-goosebumps` now also catches blood running cold or turning to ice and blood-curdling sounds. Stored blood samples and cold running water stay clean. Rule count unchanged at 99.

- `body-silence` now also catches silence filling a room or being broken, heavy or awkward silence, and a room or crowd falling silent. Choosing silence for reading and silent films stay clean. Rule count unchanged at 99.

- `body-shoulders-tense` now also catches base and participle forms such as "she felt her shoulders tense", "he let his shoulders drop" and "relaxing her shoulders". Brushing snow from shoulders and slipping shoulder bags stay clean. Rule count unchanged at 99.

- `body-knuckles-white` now also catches nails digging/biting into palms ("her nails dug into her palms", "digging her nails into her palms") and hands balling/clenching into fists ("his hands balled into tight fists", "her fists clenched at her sides"). Driving nails into wood, palm trees, and gripping a rope stay clean. Rule count unchanged at 99.

- `body-hand-hair` now also catches "tucked/tucking a stray lock/strand/curl of hair" variants. Tucking a blanket and a stray dog stay clean. Rule count unchanged at 99.

- `body-tears` now also catches "fought/held/choked/swallowed back tears" and "a single tear rolled/slipped/trickled". Fighting back at a bridge, holding back a curtain, and a tear in a jacket sleeve stay clean. Rule count unchanged at 99.

- `body-heartbeat` now also catches "his heart squeezed" and "her heart twisted". A squeezed heart-shaped stress ball and a road that twisted through the heart of the city stay clean. Rule count unchanged at 99.

- `body-stomach` now also catches a tightening chest: "her chest tightened", "my chest constricted", "a tightness in his chest" and "a tight band around her chest". Chest straps, a doctor listening to a chest, tight hamstrings and a treasure chest stay clean. Rule count unchanged at 99.

- `body-voice-quality` now also catches "she nodded, not trusting her voice" and "he didn't trust himself to speak". A voice assistant, not trusting himself around the dog and a voice on the radio stay clean. Rule count unchanged at 99.

- The Vale style is regenerated for these rules (still 68 whole, 5 partial, 26 not exported).

## 0.2.2 (2026-12-14)

- New: a Vale style, `FictionSlopLint`, generated from the pattern rules by `tools/export_vale.py` (68 rules whole, 5 in part, 26 not exportable, listed in `vale/FictionSlopLint/manifest.json`). Each release attaches `FictionSlopLint.zip`. See `vale/README.md`.

- `body-lips-smile` now also catches "the corners of her mouth tugged upward", "the corner of his mouth tilted up" and the kicked, curled and crooked forms. A tugged rug corner or a curled map corner stays clean. Rule count unchanged at 99.

- `body-eyes-gesture` now also catches "his eyes searched hers", "her eyes searched his face" and the scanned, roamed, raked over and swept over forms. Searching a flat or a bag stays clean. Rule count unchanged at 99.

- `telling-vague-something` now also catches "a flicker of something crossed his face", "a flash of something" and "an unspoken understanding passed between them". A flicker of candlelight, a flash of lightning and an unspoken rule stay clean. Rule count unchanged at 99.

- `body-throat-lump` now also catches "a lump rose in her throat", "a lump formed in his throat" and similar rose, formed, caught or lodged forms. A lump of dough or sugar stays clean. Rule count unchanged at 99.

- `body-eyes-gesture` now also catches subject-first brow forms like "her brow furrowed", "his brow creased" and "her brows drew together". Field furrows and a smooth brow stay clean. Rule count unchanged at 99.

- `body-breath-caught` now also catches "her breath came in short gasps" and similar short, shallow, quick or ragged forms. Rule count unchanged at 99.

- `body-breath-caught` now also catches "drew in a sudden breath", "pulled in a sharp breath" and similar forms. Drawing maps or cards stays clean. Rule count unchanged at 99.

## 0.2.1 (2026-12-05)

- `body-heartbeat` now also catches "blood roared in her ears", "his pulse hammered against his ribs" and similar ear, temple, rib and throat forms. Medical and wound uses stay clean. Rule count unchanged at 99.
- Tests: near-miss and positive cases for the blood and pulse forms.
- `body-heartbeat` now also catches noun forms like "her heartbeat quickened" and "his heartbeat stuttered". Rule count unchanged at 99.
- Tests: positive and near-miss cases for the heartbeat noun forms.

## 0.2.0 (2026-11-10)

- `body-heartbeat` now also catches "her heart did a little flip" and the gave a lurch, did a somersault and similar forms. Pancake flips and gymnast flips stay clean. Rule count unchanged at 99.
- Tests: near-miss and positive cases for the heart flip forms.

- `body-time-stopped` now also catches "the world seemed to stop" and the fade, fall away, narrow, slow, tilt, shrink and blur infinitives after "seemed to" (it only matched past-tense world verbs before), plus a trailing "around her/him/them". "Around the world, traffic stopped", "the natural world" and "a world that stopped caring" stay clean. Rule count unchanged at 99.
- Tests: near-miss and positive cases for the "seemed to" world forms in `body-time-stopped`.

- `body-hand-hair` now also catches "raked a hand through his hair" and the dragged, shoved and scrubbed variants (it only matched "ran" before), plus first person ("my hair"). Raking gravel, hands dragged through a stream, hands shoved into pockets and a comb run through hair stay clean. Rule count unchanged at 99.
- Tests: near-miss and positive cases for the new verbs in `body-hand-hair`.

- `body-jaw` now also catches "a muscle ticked in his jaw" and the jumped, twitched and feathered variants (it only matched "muscle in his jaw" before), and accepts "their jaw". A pulled muscle or a muscle cramp elsewhere stays clean. Rule count unchanged at 99.
- Tests: near-miss and positive cases for the muscle verbs in `body-jaw`.
- New rule `llm-uniquely-him` (warn): flags "something uniquely him", "a scent that was purely her" and "every fiber of her being", which stand in for a real smell, habit or urge. Phrases like "something of her own" and "every inch of the garden" stay clean. 99 rules total, llm-phrase now 32. Sample reports unchanged.
- Tests: near-miss and positive cases for `llm-uniquely-him`.
- New rule `body-electric-touch` (warn): flags touch that sends a jolt of electricity up an arm, electricity crackling between two characters, sparks sent along skin, or a wrist burning where fingers touched. Literal electricity (wires, a fence, a power cut, a hot stove) stays clean. 98 rules total, body-cliche now 19. Sample reports unchanged.
- Tests: literal near-miss and positive cases for `body-electric-touch`.

## 0.1.2 - 2026-10-31

False positive fixes: eight rules now skip literal uses and keep flagging the figurative ones, and `llm-symphony-of` catches one more form. Rule count is unchanged at 97.

- Version bumped to 0.1.2 (CLI, browser version, SKILL.md, sample reports); the CI example now pins `@v0.1.2`.
- `llm-weight-of` narrowed to figurative objects (words, world, guilt, grief, it all, and similar), so literal uses like "the weight of the cargo" or "the weight of her suitcase" no longer trigger it. Sample reports unchanged.
- Tests: literal near-miss and figurative positive cases for `llm-weight-of`.
- `llm-air-thick-with` no longer flags literal air ("the air was thick with smoke", dust, fog, mist, insects and similar). Mood uses like "thick with tension" still trigger it. Sample reports unchanged.
- Tests: literal near-miss and mood positive cases for `llm-air-thick-with`.
- `llm-tapestry` now flags only figurative uses ("a tapestry of", "a rich tapestry", "woven into a tapestry"), so a literal wall hanging like "the old tapestry hung in the hall" stays clean. Sample reports unchanged.
- Tests: literal near-miss and figurative positive cases for `llm-tapestry`; the masking offset test now uses a figurative sentence.
- `llm-symphony-of` now also catches "the symphony of", "the kaleidoscope of" and "the cacophony of" (it only matched the "a ..." form before), while a literal concert or a real kaleidoscope stays clean.
- Tests: positive and near-miss cases for the "the ..." form of `llm-symphony-of`.
- `llm-shiver-down-spine` no longer flags a literal vibration through an object ("the ice sent a shiver through the hull", "a shiver ran through the deck"). A shiver through a person or a room still triggers it. Sample reports unchanged.
- Tests: literal near-miss and positive cases for `llm-shiver-down-spine`.
- `llm-delve` no longer flags literal digging ("the miners delved deeper into the mountain", "delved into the barrow", "delved for gold"). Figurative uses like "delve into the archive" or "delve into the mystery" still trigger it. Sample reports unchanged.
- Tests: literal near-miss and figurative positive cases for `llm-delve`.
- `body-stomach` no longer flags every mention of butterflies. Literal insects ("butterflies drifted over the meadow", "pinned the butterflies into the display case") stay clean, while "had butterflies", "gave her butterflies" and "butterflies in her stomach" still trigger it. Sample reports unchanged.
- Tests: literal near-miss and figurative positive cases for the butterflies patterns in `body-stomach`.
- `llm-ministrations-orbs` no longer flags every "orbs". Literal objects ("glass orbs hung from the ceiling", "the brass orbs on the bedposts", "three orbs floated above the altar") stay clean, while orbs used for eyes ("her orbs found his", "his emerald orbs narrowed", "their orbs met") still trigger it. Sample reports unchanged.
- Tests: literal near-miss and eye-sense positive cases for `llm-ministrations-orbs`.
- `llm-intricate-labyrinth` no longer flags every "labyrinth". A literal maze ("the minotaur prowled the labyrinth", "the hedge labyrinth behind the manor") stays clean, while "a labyrinth of lies", "the labyrinth of her thoughts" and "labyrinthine" still trigger it. Sample reports unchanged.
- Tests: literal near-miss and figurative positive cases for `llm-intricate-labyrinth`.

## 0.1.1 - 2026-10-21

- New rule `llm-palpable-sense-of` (warn): flags "the tension was palpable" and "a sense of calm washed over her" style emotion labels. 96 rules total.
- New rule `llm-maybe-just-maybe` (warn): flags "maybe, just maybe" and "for the first time in a long time" hope beats. 97 rules total.
- README: llm-phrase category count corrected to 31.
- README: new "Use in CI" section with a minimal GitHub Actions workflow for `--strict`.
- Version bumped to 0.1.1 (CLI, browser version, SKILL.md, sample reports); the CI example now pins `@v0.1.1`.
- Tests: near-miss cases for `llm-palpable-sense-of` and `llm-maybe-just-maybe` (for example "a sense of humor" and "Maybe she would come back." stay clean).

## 0.1.0 - 2026-10-15

First release.

- Python command line tool `fiction-slop-lint` (standard library only) for `.md`, `.txt` and `.docx` files and folders.
- 95 original rules in one editable JSON file: phrase and cliche patterns, density rules and structural metrics.
- Plain text and `--json` reports, `--strict` exit codes with adjustable thresholds.
- Repeated phrase detection across files and chapters.
- Single page browser version in `docs/` that uses the same `rules.json`.
- `SKILL.md` for coding agents.
- Unit tests, including a parity test between the Python and JavaScript engines.
