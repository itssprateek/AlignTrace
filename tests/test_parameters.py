import unittest
from alignment.parameters import expand_outline, match_pattern
import test_packet
from alignment.packet import build_packet

OUTLINE = '''Scenario Outline: Add a heading specifying level
 Given a document having built-in styles
 When I add a heading specifying level=<level>
 Then the style of the last paragraph is '<style>'
 Examples: Heading level styles
 | level | style |
 | 0 | Title |
 | 1 | Heading 1 |
 | 2 | Heading 2 |
 | 5 | Heading 5 |
 | 9 | Heading 9 |
'''


class ParameterTests(unittest.TestCase):
    def test_heading_expansion(self):
        cases = expand_outline(OUTLINE)
        self.assertEqual(len(cases), 5)
        self.assertIn("level=1", cases[1]["gherkin"])
        self.assertIn("is 'Heading 1'", cases[1]["gherkin"])

    def test_different_names_across_examples_and_decorator(self):
        self.assertEqual(match_pattern("the style is '{style_name}'", "the style is 'Heading 1'"), {"style_name": "Heading 1"})

    def test_literal_regex_characters_escaped(self):
        self.assertIsNone(match_pattern("Document()", "DocumentXX"))

    def test_unsupported_typed_fields_and_adjacent_fields(self):
        self.assertIsNone(match_pattern("value {n:d}", "value 1"))
        self.assertIsNone(match_pattern("{a}{b}", "abc"))

    def test_repeated_name_must_agree(self):
        self.assertEqual(match_pattern("{x}/{x}", "a/a"), {"x": "a"})
        self.assertIsNone(match_pattern("{x}/{x}", "a/b"))

    def test_bad_tables_fail(self):
        for text in (OUTLINE.replace("| 0 | Title |", "| 0 |"),
                     OUTLINE.replace("<level>", "<missing>"),
                     "Scenario Outline: empty"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                expand_outline(text)

    def test_multiple_tables_preserve_distinct_row_ids(self):
        cases = expand_outline(OUTLINE + "Examples: more\n|level|style|\n|1|Heading 1|\n")
        self.assertEqual((cases[-1]["table"], cases[-1]["row"]), (2, 1))

    def test_packet_parent_family_and_parameter_assertions(self):
        source = test_packet.PacketTests().source("steps/document.py", '''from behave import given, when, then
@given("a document having built-in styles")
def setup(c):
    c.document = Document()
@when("I add a heading specifying level={level}")
def action(c, level):
    c.document.add_heading(level=int(level))
@then("the style of the last paragraph is '{style_name}'")
def check(c, style_name):
    assert c.document.paragraphs[-1].style.name == style_name
''')
        record = {"instance_id": "heading:14", "dataset_revision": "data-rev",
                  "test_source_ids": [source["source_id"]], "source_record": {
                      "base_commit": "rev", "feature_commit": "rev",
                      "feature": {"file_path": "heading.feature", "background": None},
                      "scenario": {"kind": "outline", "line": 14, "gherkin": OUTLINE}}}
        packet = build_packet(record, {source["source_id"]: source})
        self.assertEqual(len(packet["example_cases"]), 5)
        self.assertEqual(len({c["parent_family_id"] for c in packet["example_cases"]}), 1)
        for case in packet["example_cases"]:
            self.assertEqual([s["match_status"] for s in case["steps"]],
                             ["literal_candidate", "parameter_candidate", "parameter_candidate"])
            self.assertEqual(len(case["steps"][2]["candidates"][0]["assertions"]), 1)
            self.assertIsNone(case["human_review"]["completeness"])
