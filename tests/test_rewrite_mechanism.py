import unittest

from run_rewrite_experiment import (
    candidate_rejection_reason,
    choose_final_text,
    is_word_subsequence,
    word_count,
)


class RewriteMechanismTests(unittest.TestCase):
    def test_word_count_handles_contractions_and_hyphenated_terms(self):
        self.assertEqual(
            word_count("It's a well-made reply; don't add anything."),
            7,
        )

    def test_candidate_at_limit_is_mechanically_accepted(self):
        candidate = "The protected station needs a practical layout that welcomes visitors and supports the proposed rooms."
        self.assertEqual(word_count(candidate), 15)
        self.assertIsNone(candidate_rejection_reason(candidate, "stop", 22, 64, 32))

    def test_overlong_candidate_is_rejected(self):
        candidate = " ".join(["word"] * 33)
        self.assertEqual(
            candidate_rejection_reason(candidate, "stop", 40, 64, 32),
            "candidate_over_word_limit",
        )

    def test_cut_off_candidate_is_rejected_even_when_short(self):
        final_text, decision = choose_final_text(
            "Original response remains unchanged.",
            "A short but cut-off candidate.",
            "length",
            20,
            64,
            32,
        )
        self.assertEqual(final_text, "Original response remains unchanged.")
        self.assertEqual(decision, "fail_open_generation_cut_off")

    def test_empty_candidate_fails_open(self):
        final_text, decision = choose_final_text(
            "Original response remains unchanged.", "  ", "stop", 0, 64, 32
        )
        self.assertEqual(final_text, "Original response remains unchanged.")
        self.assertEqual(decision, "fail_open_empty_candidate")

    def test_token_cap_reached_fails_open(self):
        final_text, decision = choose_final_text(
            "Original response remains unchanged.",
            "A short candidate.",
            "stop",
            64,
            64,
            32,
        )
        self.assertEqual(final_text, "Original response remains unchanged.")
        self.assertEqual(decision, "fail_open_output_token_cap_reached")

    def test_accepted_candidate_replaces_original(self):
        original = "The candidate keeps the point in fewer words, although this original response is deliberately longer."
        candidate = "The candidate keeps the point in fewer words."
        final_text, decision = choose_final_text(
            original, candidate, "stop", 12, 64, 32
        )
        self.assertEqual(final_text, candidate)
        self.assertEqual(decision, "rewrite_mechanically_accepted")

    def test_candidate_equal_to_32_words_is_accepted(self):
        candidate = " ".join(["word"] * 32)
        self.assertIsNone(candidate_rejection_reason(candidate, "stop", 48, 64, 32))

    def test_extractive_candidate_must_retain_original_word_order(self):
        original = "Freya mentioned design flow and workshops next to a reading room."
        self.assertTrue(is_word_subsequence(
            "Freya mentioned design flow; workshops next to a reading room.", original
        ))
        self.assertFalse(is_word_subsequence(
            "Freya mentioned workshops design flow next to a reading room.", original
        ))

    def test_new_words_fail_open(self):
        original = "The protected exterior might limit interactive digital installations."
        candidate = "The protected façade might limit interactive digital installations."
        final_text, decision = choose_final_text(
            original, candidate, "stop", 10, 64, 32
        )
        self.assertEqual(final_text, original)
        self.assertEqual(decision, "fail_open_non_extractive_rewrite")


if __name__ == "__main__":
    unittest.main()