from ...util.crypto import (
    SecureRandom,
    HashKDF,
    HMAC,
    Hash,
    SymmetricEncrypt,
    SymmetricDecrypt,
)

from typing import List, Dict, Set
from tqdm import tqdm

PURPOSE_HMAC = "hmac"
PURPOSE_ENCRYPT = "encryption"

DO_NOT_ENCRYPT = False

class FPEMMEngine:
    def __init__(self, max_x: int, max_y: int):
        self.MAX_X = max_x
        self.MAX_Y = max_y

    def setup(self, security_parameter: int) -> bytes:
        """
        Outputs secret key k.
        """
        return SecureRandom(security_parameter)

    def build_index(
        self, key: bytes, plaintext_mm: Dict[bytes, List[bytes]]
    ) -> Dict[bytes, bytes]:
        """
        Outputs an encrypted index I where all ciphertexts are padded to a length which is the next
        multiple of the block size (16 bytes by default) above the longest ciphertext.
        """
        hmac_key = HashKDF(key, PURPOSE_HMAC)
        enc_key = HashKDF(key, PURPOSE_ENCRYPT)

        print("Encrypting with Pi_bas...")
        if not DO_NOT_ENCRYPT:
            encrypted_db = {}
            for label, values in tqdm(plaintext_mm.items()):
                token = HMAC(hmac_key, label)
                for index, value in enumerate(values):
                    ct_label = Hash(token + bytes(index))
                    ct_value = SymmetricEncrypt(enc_key, value)
                    encrypted_db[ct_label] = ct_value

            # Determine the maximum ciphertext length among all records.
            max_len = max(len(ct) for ct in encrypted_db.values())
            # Ensure that the maximum length is a multiple of the block size.
            block_size = 16  # Adjust if the cipher uses a different block size.
            if max_len % block_size != 0:
                padded_max_len = max_len + (block_size - (max_len % block_size))
            else:
                padded_max_len = max_len

            # Pad all ciphertexts with b'\x00' to reach the padded_max_len.
            for ct_label, ct_value in encrypted_db.items():
                if len(ct_value) < padded_max_len:
                    padding = b'\x00' * (padded_max_len - len(ct_value))
                    encrypted_db[ct_label] = ct_value + padding

            return encrypted_db
        else:
            print("WARNING: Not encrypting!")
            return {}

    def trapdoor(self, key: bytes, label: bytes) -> bytes:
        hmac_key = HashKDF(key, PURPOSE_HMAC)
        return HMAC(hmac_key, label)

    def search(
        self, search_token: bytes, encrypted_db: Dict[bytes, bytes]
    ) -> Set[bytes]:
        results = set()
        # Iterate until no more matching ciphertext labels are found:
        index = 0
        while True:
            ct_label = Hash(search_token + bytes(index))
            if ct_label in encrypted_db:
                data = encrypted_db[ct_label]
                # In case of multiple records stored in a list.
                if not isinstance(data, list):
                    data = [data]
                results.update(data)
            else:
                break
            index += 1

        return results

    def resolve(self, key: bytes, results: Set[bytes]) -> Set[bytes]:
        """
        Decrypts the results. It first removes the trailing padding (b'\x00')
        that was added during build_index.
        """
        enc_key = HashKDF(key, PURPOSE_ENCRYPT)
        pt_values = set()
        for ct_value in results:
            # Remove trailing null-byte padding.
            ct_value_trimmed = ct_value.rstrip(b'\x00')
            pt_values.add(SymmetricDecrypt(enc_key, ct_value_trimmed))
        return pt_values
