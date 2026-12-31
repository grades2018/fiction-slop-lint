import unittest
from pathlib import Path

from fiction_slop_lint import analyze, analyze_files
from fiction_slop_lint.engine import Doc

FIX = Path(__file__).parent / "fixtures"


def ids(report, fi=0):
    return [f["rule"] for f in report["files"][fi]["findings"]]


class PatternTests(unittest.TestCase):
    def test_basic_hits_and_positions(self):
        text = "Intro line.\n\nLittle did she know, it was a testament to her patience.\n"
        rep = analyze(text)
        f = {x["rule"]: x for x in rep["files"][0]["findings"]}
        self.assertEqual(f["llm-little-did-she-know"]["line"], 3)
        self.assertEqual(f["llm-little-did-she-know"]["column"], 1)
        self.assertEqual(f["llm-testament-to"]["match"], "a testament to")
        self.assertEqual(f["llm-testament-to"]["line"], 3)

    def test_curly_quotes_and_case(self):
        rep = analyze("She COULDN\u2019T HELP BUT stare.")
        self.assertIn("llm-couldnt-help-but", ids(rep))

    def test_clean_text_has_no_findings(self):
        text = (FIX.parent.parent / "examples" / "02-plain-scene.md").read_text(encoding="utf-8")
        rep = analyze(text)
        self.assertEqual(ids(rep), [])

    def test_masking_of_headings_code_comments_links_and_front_matter(self):
        rep = analyze((FIX / "front_matter.md").read_text(encoding="utf-8"))
        self.assertEqual(ids(rep), [])
        self.assertGreater(rep["files"][0]["words"], 10)

    def test_offsets_survive_masking(self):
        text = "---\nt: x\n---\n\n# Head\n\nIt was a tapestry of lies.\n"
        rep = analyze(text)
        f = [x for x in rep["files"][0]["findings"] if x["rule"] == "llm-tapestry"][0]
        self.assertEqual(f["line"], 7)
        self.assertEqual(f["column"], 10)

    def test_assistant_leak_is_error(self):
        rep = analyze((FIX / "assistant_leak.txt").read_text(encoding="utf-8"))
        leaks = [f for f in rep["files"][0]["findings"] if f["rule"] == "llm-assistant-leak"]
        self.assertGreaterEqual(len(leaks), 2)
        self.assertTrue(all(f["severity"] == "error" for f in leaks))
        self.assertGreaterEqual(rep["summary"]["by_severity"]["error"], 2)

    def test_exclude_list_suppresses_known_false_positive(self):
        rep = analyze('"No," she said only once, and she left.')
        self.assertNotIn("dialogue-adverb-tag", ids(rep))
        rep = analyze('"No," she said firmly, and she left.')
        self.assertIn("dialogue-adverb-tag", ids(rep))

    def test_disable_category_and_min_severity(self):
        text = "Her heart pounded. As an AI language model I cannot help."
        self.assertNotIn("body-heartbeat", ids(analyze(text, disable=["body-heartbeat"])))
        self.assertEqual(set(ids(analyze(text, only_categories=["body-cliche"]))), {"body-heartbeat"})
        rep = analyze(text, min_severity="error")
        self.assertEqual(set(ids(rep)), {"llm-assistant-leak"})


class NearMissTests(unittest.TestCase):
    """Plain sentences that share words with newer phrase rules but should stay clean."""

    def test_palpable_and_sense_of_near_misses(self):
        for text in [
            "She had a good sense of humor.",
            "The sense of smell came back slowly.",
            "A sense of direction would help.",
            "The tension rod fell.",
            "His palpitations eased.",
        ]:
            self.assertNotIn("llm-palpable-sense-of", ids(analyze(text)), text)
        self.assertIn("llm-palpable-sense-of", ids(analyze("A sense of dread crept over him.")))

    def test_maybe_and_first_time_near_misses(self):
        for text in [
            "Maybe she would come back.",
            "Maybe. Just ask him.",
            "For the first time, she spoke.",
            "It was the first time in years that the mill had flooded.",
        ]:
            self.assertNotIn("llm-maybe-just-maybe", ids(analyze(text)), text)
        self.assertIn("llm-maybe-just-maybe", ids(analyze("Perhaps, just perhaps, he lied.")))

    def test_weight_of_literal_near_misses(self):
        for text in [
            "He checked the weight of the cargo on the manifest.",
            "She guessed the weight of her suitcase.",
            "The weight of the anchor was printed on the chain.",
        ]:
            self.assertNotIn("llm-weight-of", ids(analyze(text)), text)
        for text in [
            "She felt the weight of his words.",
            "The weight of the world sat on him.",
            "He carried the weight of it all.",
            "The crushing weight of guilt kept her awake.",
        ]:
            self.assertIn("llm-weight-of", ids(analyze(text)), text)

    def test_air_thick_with_literal_near_misses(self):
        for text in [
            "The air was thick with smoke from the fire.",
            "The air hung heavy with dust after the blast.",
            "The air was thick with mosquitoes by the river.",
        ]:
            self.assertNotIn("llm-air-thick-with", ids(analyze(text)), text)
        for text in [
            "The air was thick with tension.",
            "The air felt heavy with dread.",
        ]:
            self.assertIn("llm-air-thick-with", ids(analyze(text)), text)

    def test_delve_literal_digging_near_misses(self):
        for text in [
            "The archaeologists delved into the barrow.",
            "The miners delved deeper into the mountain.",
            "They delved for gold along the river.",
            "The dwarves delved beneath the earth for a hundred years.",
        ]:
            self.assertNotIn("llm-delve", ids(analyze(text)), text)
        for text in [
            "She decided to delve into the archive.",
            "He delved into the mystery of her past.",
            "Let us delve deeper into the question.",
        ]:
            self.assertIn("llm-delve", ids(analyze(text)), text)

    def test_orbs_literal_near_misses(self):
        for text in [
            "Glass orbs hung from the ceiling of the tavern.",
            "She polished the brass orbs on the bedposts.",
            "Three orbs floated above the altar.",
            "Her glass orbs caught the light.",
        ]:
            self.assertNotIn("llm-ministrations-orbs", ids(analyze(text)), text)
        for text in [
            "Her orbs found his.",
            "His emerald orbs narrowed.",
            "She stared into his deep blue orbs.",
            "Their orbs met across the room.",
        ]:
            self.assertIn("llm-ministrations-orbs", ids(analyze(text)), text)

    def test_labyrinth_literal_near_misses(self):
        for text in [
            "The minotaur prowled the labyrinth beneath the palace.",
            "They walked the hedge labyrinth behind the manor.",
            "The labyrinth had seven turns and one exit.",
        ]:
            self.assertNotIn("llm-intricate-labyrinth", ids(analyze(text)), text)
        for text in [
            "The court was a labyrinth of lies.",
            "She was lost in the labyrinth of her thoughts.",
            "The halls were labyrinthine and cold.",
        ]:
            self.assertIn("llm-intricate-labyrinth", ids(analyze(text)), text)

    def test_heartbeat_blood_in_ears(self):
        for text in [
            "The pulse in the vein was easy to find.",
            "The blood rushed from the wound onto the floor.",
            "Her pulse was steady at seventy beats a minute.",
        ]:
            self.assertNotIn("body-heartbeat", ids(analyze(text)), text)
        for text in [
            "Blood roared in her ears.",
            "Blood pounded through his temples.",
            "His pulse hammered against his ribs.",
            "Her pulse throbbed in her throat.",
        ]:
            self.assertIn("body-heartbeat", ids(analyze(text)), text)

    def test_jaw_muscle_verbs(self):
        for text in [
            "A muscle cramp seized his calf.",
            "The muscle ticked over like an old engine.",
            "She pulled a muscle in her back.",
            "He worked the stiffness out of his shoulder.",
        ]:
            self.assertNotIn("body-jaw", ids(analyze(text)), text)
        for text in [
            "A muscle ticked in his jaw.",
            "A muscle jumped along her jaw.",
            "A muscle feathered in his jaw as he listened.",
            "A muscle twitched at their jaw.",
            "The muscle in his jaw worked.",
        ]:
            self.assertIn("body-jaw", ids(analyze(text)), text)

    def test_hand_hair_verbs(self):
        for text in [
            "She raked the gravel path smooth.",
            "He dragged his hands through the cold stream.",
            "He shoved his hands into his pockets.",
            "She ran a comb through her hair.",
        ]:
            self.assertNotIn("body-hand-hair", ids(analyze(text)), text)
        for text in [
            "He raked a hand through his hair.",
            "She dragged her fingers through her hair.",
            "He scrubbed a hand over his face.",
            "I shoved both hands through my hair.",
            "He ran a hand through his hair.",
        ]:
            self.assertIn("body-hand-hair", ids(analyze(text)), text)

    def test_world_seemed_to_stop(self):
        for text in [
            "Around the world, traffic stopped.",
            "The natural world kept expanding.",
            "In a world that stopped caring, she kept going.",
            "She seemed to stop beside the world map.",
        ]:
            self.assertNotIn("body-time-stopped", ids(analyze(text)), text)
        for text in [
            "The world seemed to stop.",
            "The world around her seemed to stop.",
            "The world seemed to stop around her.",
            "The world seemed to fall away.",
            "The world seemed to fade.",
            "The world stopped.",
            "The world fell away.",
        ]:
            self.assertIn("body-time-stopped", ids(analyze(text)), text)

    def test_heart_flip(self):
        for text in [
            "The pancake did a flip in the pan.",
            "The heart of the city gave a little to the tourists.",
            "The gymnast did a flip.",
        ]:
            self.assertNotIn("body-heartbeat", ids(analyze(text)), text)
        for text in [
            "Her heart did a little flip.",
            "His heart gave a lurch.",
            "My heart did a somersault.",
        ]:
            self.assertIn("body-heartbeat", ids(analyze(text)), text)

    def test_heartbeat_noun(self):
        self.assertNotIn("body-heartbeat", ids(analyze("The drummer kept a steady heartbeat rhythm.")))
        for text in ["Her heartbeat quickened.", "His heartbeat stuttered."]:
            self.assertIn("body-heartbeat", ids(analyze(text)), text)

    def test_uniquely_him_near_misses(self):
        for text in [
            "She had something of her own to say.",
            "It was something so heavy that he dropped it.",
            "She wanted something all her own: a room.",
            "Every inch of the garden was covered in frost.",
            "Every cell in the spreadsheet was empty.",
            "The scent of pine drifted in through the window.",
        ]:
            self.assertNotIn("llm-uniquely-him", ids(analyze(text)), text)
        for text in [
            "He smelled of sandalwood and something uniquely him.",
            "The scent of pine and something distinctly him.",
            "It was something so her, he laughed.",
            "a musk that was purely him",
            "Every fiber of her being screamed at her to run.",
            "Every fibre of his being wanted to stay.",
        ]:
            self.assertIn("llm-uniquely-him", ids(analyze(text)), text)

    def test_electric_touch_literal_near_misses(self):
        for text in [
            "Electricity ran through the old wires in the barn.",
            "The storm knocked out the electricity across the valley.",
            "A jolt of electricity from the fence knocked him back.",
            "Electricity hummed through her house all night.",
            "His hand burned where the stove had caught it.",
        ]:
            self.assertNotIn("body-electric-touch", ids(analyze(text)), text)
        for text in [
            "When their hands brushed, a jolt of electricity shot up her arm.",
            "Electricity crackled between them.",
            "Electricity shot through her, and she stepped back.",
            "His touch sent sparks along her skin.",
            "Her wrist burned where his fingers had touched.",
        ]:
            self.assertIn("body-electric-touch", ids(analyze(text)), text)

    def test_butterflies_literal_near_misses(self):
        for text in [
            "Butterflies drifted over the meadow all afternoon.",
            "She pinned the butterflies into the display case.",
            "A cloud of white butterflies rose from the lavender.",
        ]:
            self.assertNotIn("body-stomach", ids(analyze(text)), text)
        for text in [
            "He had butterflies before the speech.",
            "Butterflies swirled in her stomach.",
            "Her stomach was full of butterflies.",
            "Seeing him again gave her butterflies.",
        ]:
            self.assertIn("body-stomach", ids(analyze(text)), text)

    def test_tapestry_literal_near_misses(self):
        for text in [
            "The old tapestry hung in the hall.",
            "She took the tapestries down to clean them.",
            "A moth had eaten through the corner of the tapestry.",
        ]:
            self.assertNotIn("llm-tapestry", ids(analyze(text)), text)
        for text in [
            "The city was a rich tapestry of voices.",
            "Their lives were woven into a tapestry of grief.",
            "It was a vibrant tapestry.",
            "The tapestry of the market changed by the hour.",
        ]:
            self.assertIn("llm-tapestry", ids(analyze(text)), text)

    def test_shiver_literal_vibration_near_misses(self):
        for text in [
            "The ice sent a shiver through the hull of the ship.",
            "A shiver ran through the deck as the engines started.",
            "The blast sent a tremor and a shiver through the building.",
        ]:
            self.assertNotIn("llm-shiver-down-spine", ids(analyze(text)), text)
        for text in [
            "A shiver ran down her spine.",
            "The noise sent a chill up his back.",
            "A shiver ran through her.",
            "His voice sent a chill through the room.",
        ]:
            self.assertIn("llm-shiver-down-spine", ids(analyze(text)), text)

    def test_symphony_of_with_the(self):
        for text in [
            "The symphony of birds outside woke her.",
            "The kaleidoscope of feelings would not settle.",
            "A symphony of smells drifted from the market.",
        ]:
            self.assertIn("llm-symphony-of", ids(analyze(text)), text)
        for text in [
            "The orchestra played a symphony by Mahler.",
            "She bought tickets for the symphony on Friday.",
            "He turned the kaleidoscope toward the window.",
        ]:
            self.assertNotIn("llm-symphony-of", ids(analyze(text)), text)

class DensityAndMetricTests(unittest.TestCase):
    def test_density_needs_min_words(self):
        short = "He stopped\u2014then ran\u2014and she followed\u2014slowly\u2014into the dark\u2014alone."
        self.assertNotIn("structure-em-dash-density", ids(analyze(short)))
        longer = short + "\n\n" + "The cat sat on the mat. " * 40
        self.assertIn("structure-em-dash-density", ids(analyze(longer)))

    def test_not_x_but_y_density(self):
        text = ("It wasn't fear, it was dread. It was not anger, but grief. Not just a door, but a threshold.\n\n"
                + "The cat sat on the mat. " * 40)
        self.assertIn("structure-not-x-but-y", ids(analyze(text)))

    def test_repeated_openers_run(self):
        text = "She ran. She hid. She waited. She slept. Then it rained."
        rep = analyze(text)
        f = [x for x in rep["files"][0]["findings"] if x["rule"] == "rep-sentence-openers-run"]
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0]["count"], 4)

    def test_staccato_streak(self):
        rep = analyze("It was dark. He ran. She hid. They fell. Nothing moved. Silence.")
        self.assertIn("rhythm-staccato-streak", ids(rep))

    def test_sentence_monotony(self):
        sent = "The harbor lights flickered on one by one tonight. "
        rep = analyze(sent * 12)
        self.assertIn("rhythm-sentence-monotony", ids(rep))

    def test_varied_rhythm_not_flagged(self):
        text = ("He ran. The corridor, long and lined with portraits of men who had never once smiled, bent left toward the kitchens. "
                "Stop. Why would anyone build a house like this? ") * 4
        self.assertNotIn("rhythm-sentence-monotony", ids(analyze(text)))

    def test_long_sentence(self):
        text = "He walked " + "and walked " * 30 + "home."
        self.assertIn("rhythm-long-sentence", ids(analyze(text)))

    def test_name_frequency(self):
        body = "Sarah looked at the sea. " * 3
        filler = "The wind was cold and the road was long. " * 30
        text = (body + filler + "Then Sarah left, and Sarah's bag stayed. ") * 3
        rep = analyze(text)
        self.assertIn("rep-name-frequency", ids(rep))

    def test_echo_words(self):
        rep = analyze("The lantern swung. Another lantern answered, and a third lantern joined them across the water.")
        self.assertIn("rep-echo-words", ids(rep))

    def test_abbreviations_do_not_split_sentences(self):
        doc = Doc("x", "Dr. Smith met Mr. Jones at St. Mary's. They talked.")
        self.assertEqual(len(doc.sentences), 2)
        doc = Doc("x", "J. K. Smith left. He did.")
        self.assertEqual(len(doc.sentences), 2)

    def test_dialogue_sentence_split(self):
        doc = Doc("x", '"Stop!" he said. "Go on." She went.')
        self.assertEqual(len(doc.sentences), 3)


class CorpusTests(unittest.TestCase):
    def test_ngram_across_chapter_files(self):
        files = [(p.name, p.read_text(encoding="utf-8")) for p in sorted((FIX / "manuscript").glob("*.md"))]
        rep = analyze_files(files)
        phrases = [f["phrase"] for f in rep["corpus"]]
        self.assertTrue(any("nobody crosses the salt flats" in p or "crosses the salt flats after dark" in p for p in phrases), phrases)
        top = rep["corpus"][0]
        self.assertEqual(top["count"], 3)
        self.assertEqual(len(top["locations"]), 3)

    def test_single_file_chapters_via_headings(self):
        text = "\n\n".join("# Chapter %d\n\nThe old clock tower struck midnight again." % i for i in range(1, 4))
        rep = analyze(text)
        self.assertEqual(rep["files"][0]["chapters"], ["Chapter 1", "Chapter 2", "Chapter 3"])
        self.assertTrue(rep["corpus"])

    def test_summary_totals(self):
        rep = analyze("Her heart pounded.\n")
        s = rep["summary"]
        self.assertEqual(s["findings"], 1)
        self.assertEqual(s["by_severity"]["warn"], 1)
        self.assertEqual(s["by_category"], {"body-cliche": 1})


if __name__ == "__main__":
    unittest.main()


class BreathDrawTests(unittest.TestCase):
    def test_drew_breath_forms(self):
        for text in ["She drew in a sudden breath.", "He pulled in a sharp breath."]:
            self.assertIn("body-breath-caught", ids(analyze(text)), text)
        for text in ["He drew a map of the coast.", "She drew a card from the deck."]:
            self.assertNotIn("body-breath-caught", ids(analyze(text)), text)


class BreathCameTests(unittest.TestCase):
    def test_breath_came_in_gasps(self):
        self.assertIn("body-breath-caught", ids(analyze("Her breath came in short gasps.")))
        self.assertNotIn("body-breath-caught", ids(analyze("The sea breath came in with the tide.")))


class BrowSubjectTests(unittest.TestCase):
    def test_subject_first_brow_forms(self):
        for text in [
            "Her brow furrowed.",
            "His brow creased.",
            "Her brows drew together.",
            "Her brows were furrowed.",
            "Their brows knitted.",
        ]:
            self.assertIn("body-eyes-gesture", ids(analyze(text)), text)
        for text in [
            "The farmer furrowed the field.",
            "Rain filled the furrow.",
            "His brow was smooth.",
            "She knitted a scarf.",
        ]:
            self.assertNotIn("body-eyes-gesture", ids(analyze(text)), text)


class ThroatLumpVerbTests(unittest.TestCase):
    def test_lump_rose_or_formed_in_throat(self):
        for text in [
            "A lump rose in her throat.",
            "A lump formed in his throat.",
            "A lump caught in her throat.",
            "A lump lodged in his throat.",
            "The lump rising in her throat made it hard to speak.",
            "A lump rose up in her throat.",
            "He felt a lump in his throat.",
        ]:
            self.assertIn("body-throat-lump", ids(analyze(text)), text)
        for text in [
            "A lump rose in the dough.",
            "She dropped a lump of sugar into the tea.",
            "A lump formed in the clay.",
            "The lump sat in the chair.",
        ]:
            self.assertNotIn("body-throat-lump", ids(analyze(text)), text)


class MouthCornerSearchingEyesVagueFlickerTests(unittest.TestCase):
    def test_mouth_corner_tugged_upward(self):
        for text in [
            "The corners of her mouth tugged upward.",
            "The corner of his mouth tilted up.",
            "One corner of my mouth kicked up.",
            "The corners of their lips curled.",
        ]:
            self.assertIn("body-lips-smile", ids(analyze(text)), text)
        for text in [
            "She tugged the corner of the rug.",
            "The corner of the map curled in the heat.",
        ]:
            self.assertNotIn("body-lips-smile", ids(analyze(text)), text)

    def test_eyes_searched_face(self):
        for text in [
            "His eyes searched hers.",
            "Her eyes searched his face for a lie.",
            "My eyes scanned her expression.",
            "His eyes roamed her features.",
        ]:
            self.assertIn("body-eyes-gesture", ids(analyze(text)), text)
        for text in [
            "The police searched his flat.",
            "She searched her bag for the keys.",
            "His eyes were tired.",
        ]:
            self.assertNotIn("body-eyes-gesture", ids(analyze(text)), text)

    def test_flicker_of_something_and_unspoken_understanding(self):
        for text in [
            "A flicker of something crossed his face.",
            "I saw a flash of something in her eyes.",
            "An unspoken understanding passed between them.",
            "An unspoken question hung between us.",
        ]:
            self.assertIn("telling-vague-something", ids(analyze(text)), text)
        for text in [
            "A flicker of candlelight crossed his face.",
            "The rule was unspoken but everyone followed it.",
            "A flash of lightning lit the barn.",
        ]:
            self.assertNotIn("telling-vague-something", ids(analyze(text)), text)


class HeartSqueezeChestTrustVoiceTests(unittest.TestCase):
    def test_heart_squeezed_or_twisted(self):
        for text in ["His heart squeezed.", "Her heart twisted at the sight of him."]:
            self.assertIn("body-heartbeat", ids(analyze(text)), text)
        for text in [
            "She squeezed the heart-shaped stress ball.",
            "The road twisted through the heart of the city.",
        ]:
            self.assertNotIn("body-heartbeat", ids(analyze(text)), text)

    def test_chest_tightened(self):
        for text in [
            "Her chest tightened.",
            "My chest constricted when the phone rang.",
            "A tightness in his chest made him stop.",
            "A tight band around her chest refused to loosen.",
        ]:
            self.assertIn("body-stomach", ids(analyze(text)), text)
        for text in [
            "He tightened the chest strap on his pack.",
            "The doctor listened to his chest.",
            "She felt a tightness in her hamstrings.",
            "The treasure chest squeezed into the hold.",
        ]:
            self.assertNotIn("body-stomach", ids(analyze(text)), text)

    def test_not_trusting_voice(self):
        for text in [
            "She nodded, not trusting her voice.",
            "He swallowed, not trusting his own voice to stay steady.",
            "He didn't trust himself to speak.",
            "I did not trust myself to answer.",
        ]:
            self.assertIn("body-voice-quality", ids(analyze(text)), text)
        for text in [
            "She kept talking, not trusting her voice assistant with the shopping list.",
            "He didn't trust himself around the dog.",
            "They did not trust the voice on the radio.",
        ]:
            self.assertNotIn("body-voice-quality", ids(analyze(text)), text)

class NailsPalmsStrayHairSingleTearTests(unittest.TestCase):
    def test_nails_palms_and_balled_fists(self):
        for text in [
            "Her nails dug into her palms.",
            "His fingernails bit into his palm.",
            "She stood still, digging her nails into her palms.",
            "His hands balled into tight fists.",
            "Her fists clenched at her sides.",
        ]:
            self.assertIn("body-knuckles-white", ids(analyze(text)), text)
        for text in [
            "He drove rusty nails into the fence post.",
            "The palm trees swayed beside the harbor.",
            "She clenched the rope with both hands.",
        ]:
            self.assertNotIn("body-knuckles-white", ids(analyze(text)), text)

    def test_tucking_stray_hair(self):
        for text in [
            "She tucked a stray lock of hair behind her ear.",
            "Tucking a stray strand of hair behind her ear, she looked away.",
            "He tucked a loose curl of hair behind her ear.",
        ]:
            self.assertIn("body-hand-hair", ids(analyze(text)), text)
        for text in [
            "He tucked the wool blanket under her chin.",
            "A stray dog trotted past the barber shop.",
        ]:
            self.assertNotIn("body-hand-hair", ids(analyze(text)), text)

    def test_fought_back_tears_and_single_tear(self):
        for text in [
            "She fought back tears at the podium.",
            "He was holding back his tears.",
            "I choked back the tears and kept walking.",
            "A single tear rolled down her cheek.",
            "A single tear slipped past her lashes.",
        ]:
            self.assertIn("body-tears", ids(analyze(text)), text)
        for text in [
            "They fought back at the bridge until dawn.",
            "She held back the heavy velvet curtain.",
            "There was a single tear in the jacket sleeve.",
        ]:
            self.assertNotIn("body-tears", ids(analyze(text)), text)

class DroppedJawColdBloodSilenceShoulderTests(unittest.TestCase):
    def test_body_jaw_extended(self):
        for text in ['Her jaw dropped when she opened the envelope.', 'His jaw fell open at the sight of the ship.', 'She gritted her teeth and lifted the crate.', 'He answered through clenched teeth.', 'Grinding his teeth, he waited for the verdict.']:
            self.assertIn('body-jaw', ids(analyze(text)), text)
        for text in ['The plumber dropped her wrench beside the pipe.', 'The jaws of the vise closed around the wooden board.', 'She ground his coffee beans before breakfast.', 'The child brushed her teeth through the whole song.']:
            self.assertNotIn('body-jaw', ids(analyze(text)), text)

    def test_body_chill_goosebumps_extended(self):
        for text in ['Her blood ran cold.', 'The scream made his blood turn to ice.', 'My blood froze in my veins.', 'A blood-curdling scream came from upstairs.']:
            self.assertIn('body-chill-goosebumps', ids(analyze(text)), text)
        for text in ['Her blood sample was stored in the cold room.', 'The nurse drew his blood and recorded the time.', 'Cold water ran through the basement pipes.', 'The soup curdled when he added lemon.']:
            self.assertNotIn('body-chill-goosebumps', ids(analyze(text)), text)

    def test_body_silence_extended(self):
        for text in ['Silence filled the kitchen.', 'The silence was broken by the doorbell.', 'The crowd fell completely silent.', 'An awkward silence followed his question.']:
            self.assertIn('body-silence', ids(analyze(text)), text)
        for text in ['The guest filled the kitchen kettle.', 'The room felt warm after the fire started.', 'She preferred silence while reading the newspaper.', 'The silent film played on a sheet in the yard.', 'A heavy suitcase blocked the doorway.']:
            self.assertNotIn('body-silence', ids(analyze(text)), text)

    def test_body_shoulders_tense_extended(self):
        for text in ['She felt her shoulders tense before the interview.', 'He let his shoulders drop.', 'Relaxing her shoulders, she sat down.', 'My shoulder muscles loosened in the warm water.']:
            self.assertIn('body-shoulders-tense', ids(analyze(text)), text)
        for text in ['She felt her shoulder bag slip off the chair.', 'He let his brother drop the parcel by the door.', 'Rain began to drop from the shoulders of the statue.', 'She brushed snow from her shoulders.']:
            self.assertNotIn('body-shoulders-tense', ids(analyze(text)), text)
