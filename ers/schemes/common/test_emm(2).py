import unittest

from ers.schemes.common.emm_engine import EMMEngine


class TestEMMEngine(unittest.TestCase):
    def setUp(self):
        self.engine = EMMEngine(max_x=10, max_y=10)
        self.key = self.engine.setup(security_parameter=16)

        # Simple plaintext multimap: label → list of values
        self.plaintext_mm = {
            b"apple": [b"fruit", b"red"],
            b"car": [b"vehicle"],
        }

        self.encrypted_db = self.engine.build_index(self.key, self.plaintext_mm)

    def test_setup_key_length(self):
        self.assertEqual(len(self.key), 16)

    def test_search_and_resolve(self):
        # Trapdoor for label 'apple'
        token = self.engine.trapdoor(self.key, b"apple")

        # Search for encrypted values
        encrypted_results = self.engine.search(token, self.encrypted_db)

        # Decrypt results
        decrypted_results = self.engine.resolve(self.key, encrypted_results)

        # Expected plaintext values
        expected_results = {b"fruit", b"red"}
        self.assertEqual(decrypted_results, expected_results)

    def test_search_single_value(self):
        token = self.engine.trapdoor(self.key, b"car")
        results = self.engine.resolve(self.key, self.engine.search(token, self.encrypted_db))
        self.assertEqual(results, {b"vehicle"})

    def test_search_nonexistent_label(self):
        token = self.engine.trapdoor(self.key, b"banana")
        results = self.engine.search(token, self.encrypted_db)
        self.assertEqual(results, set())  # Should return empty set

if __name__ == "__main__":
    unittest.main()
