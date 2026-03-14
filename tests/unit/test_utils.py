import unittest

from project.utils.token_counter import count_tokens
from project.utils.validators import validate_non_empty_text


class UtilsTests(unittest.TestCase):
    def test_token_counter_counts_words(self):
        self.assertEqual(count_tokens("one two three"), 3)

    def test_validator_rejects_empty_text(self):
        with self.assertRaises(ValueError):
            validate_non_empty_text("   ")
