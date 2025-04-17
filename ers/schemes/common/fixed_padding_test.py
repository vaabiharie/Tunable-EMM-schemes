import unittest

from ers.schemes.common.fixed_padding import FPEMMEngine


class TestEMMEngine(unittest.TestCase):

    def setUp(self):
        # Create an instance of the engine.
        self.engine = FPEMMEngine(max_x=10, max_y=10)
        self.key = self.engine.setup(security_parameter=16)

        # Create a plaintext multimap with variable length values.
        self.plaintext_mm = {
            b"label1": [b"short", b"much_longer_value"],
            b"label2": [b"mid"],
            b"apple": [b"fruit", b"red"],
            b"car": [b"vehicle"],
        }

        # Build the index.
        self.encrypted_db = self.engine.build_index(self.key, self.plaintext_mm)

    def test_all_ciphertexts_same_length(self):
        # Extract ciphertext lengths.
        ciphertext_lengths = [len(ct) for ct in self.encrypted_db.values()]
        print(f"cipher lengths: {ciphertext_lengths}")
        # Check that every ciphertext has the same length as the maximum ciphertext.
        self.assertTrue(
            all(length == ciphertext_lengths[0] for length in ciphertext_lengths),
            f"Expected all ciphertexts to have the same length, got lengths: {ciphertext_lengths}"
        )

    def test_padding_removal_during_decryption(self):
        # Choose a label to test.
        label = b"label1"
        token = self.engine.trapdoor(self.key, label)
        encrypted_results = self.engine.search(token, self.encrypted_db)
        # After decryption the padding should be removed.
        decrypted_results = self.engine.resolve(self.key, encrypted_results)

        # The expected plaintext values for label1.
        expected_results = {b"short", b"much_longer_value"}
        self.assertEqual(decrypted_results, expected_results)

    def test_setup_key_length(self):
        self.assertEqual(len(self.key), 16)

    def test_search_and_resolve(self):
        # Trapdoor for label 'apple'
        token = self.engine.trapdoor(self.key, b"apple")
        print(f"Tokens: {token}")

        # Search for encrypted values
        encrypted_results = self.engine.search(token, self.encrypted_db)
        print(f"encrypted_results: {encrypted_results}")

        # Decrypt results
        decrypted_results = self.engine.resolve(self.key, encrypted_results)
        print(f"decrypted_results: {decrypted_results}")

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
