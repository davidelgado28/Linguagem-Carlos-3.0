import unittest

from src.transpiler import transpile_line, validate_indentation


class TranspileLineTests(unittest.TestCase):
    def test_adds_statement_terminator_before_inline_comment(self):
        self.assertEqual(
            transpile_line("bool ativo = true // comentario"),
            "bool ativo = true; // comentario",
        )

    def test_keeps_comment_markers_inside_string(self):
        self.assertEqual(
            transpile_line('string url = "https://example.com"'),
            'string url = "https://example.com";',
        )

    def test_translates_match_fallback_without_terminating_case_label(self):
        self.assertEqual(transpile_line("match(opcao) {"), "switch(opcao) {")
        self.assertEqual(transpile_line("case _:"),
                         "default:")

    def test_translates_elif_and_for_separators(self):
        self.assertEqual(transpile_line("elif (nota >= 70) {"),
                         "else if (nota >= 70) {")
        self.assertEqual(transpile_line("for (int i = 0, i < 5, i++) {"),
                         "for (int i = 0; i < 5; i++) {")

    def test_validates_four_space_blocks_and_case_bodies(self):
        source = (
            "int main() {\n"
            "    match (opcao) {\n"
            "        case 1:\n"
            "            cout << \"um\"\n"
            "            break\n"
            "        case _:\n"
            "            cout << \"outro\"\n"
            "            break\n"
            "    }\n"
            "    return 0\n"
            "}\n"
        )
        validate_indentation(source)

    def test_rejects_incorrect_block_indentation(self):
        with self.assertRaisesRegex(ValueError, "linha 2"):
            validate_indentation("int main() {\n  return 0\n}")


if __name__ == "__main__":
    unittest.main()
