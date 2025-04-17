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

import struct

class FPEMMEngine:
    def __init__(self, max_x: int, max_y: int):
        self.MAX_X = max_x
        self.MAX_Y = max_y

    def setup(self, security_parameter: int) -> bytes:
        return SecureRandom(security_parameter)

    def build_index(
        self, key: bytes, plaintext_mm: Dict[bytes, List[bytes]]
    ) -> Dict[bytes, bytes]:
        hmac_key = HashKDF(key, PURPOSE_HMAC)
        enc_key = HashKDF(key, PURPOSE_ENCRYPT)

        print("Encrypting with Pi_bas...")
        if not DO_NOT_ENCRYPT:
            encrypted_db = {}
            for label, values in tqdm(plaintext_mm.items()):
                token = HMAC(hmac_key, label)
                for index, value in enumerate(values):
                    ct_label = Hash(token + bytes(index))
                    # Get the ciphertext which already includes the IV at the end.
                    ct_full = SymmetricEncrypt(enc_key, value)
                    # Separate the ciphertext and the IV.
                    ct, iv = ct_full[:-16], ct_full[-16:]
                    # Create a header (4 bytes) storing the length of the ciphertext (before IV).
                    header = struct.pack("!I", len(ct))
                    # Combine the header with the ciphertext.
                    record = header + ct  # record now starts with the 4-byte length
                    # (We'll pad this record; the IV will be reattached later.)
                    encrypted_db[ct_label] = (record, iv)

            # First, compute the maximum length among records.
            # (We pad only the "record" part; the IV remains fixed.)
            max_len = max(len(record) for record, _ in encrypted_db.values())
            block_size = 16
            if max_len % block_size != 0:
                padded_max_len = max_len + (block_size - (max_len % block_size))
            else:
                padded_max_len = max_len

            # Now pad each record with a unique padding pattern that we know won't occur naturally.
            # Since we have the header, we can add extra bytes that we later disregard.
            # For example, we can use a byte value like 0xFF for padding.
            padding_byte = b"\xFF"
            for ct_label, (record, iv) in encrypted_db.items():
                if len(record) < padded_max_len:
                    pad_len = padded_max_len - len(record)
                    record += padding_byte * pad_len
                # Reattach the IV.
                encrypted_db[ct_label] = record + iv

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
        index = 0
        while True:
            ct_label = Hash(search_token + bytes(index))
            if ct_label in encrypted_db:
                results.add(encrypted_db[ct_label])
            else:
                break
            index += 1
        return results

    def resolve(self, key: bytes, results: Set[bytes]) -> Set[bytes]:
        enc_key = HashKDF(key, PURPOSE_ENCRYPT)
        pt_values = set()
        for full_record in results:
            # full_record = padded_record + iv
            iv = full_record[-16:]
            padded_record = full_record[:-16]
            # Remove our extra padding.
            # We know that the first 4 bytes is a header containing the true record length.
            actual_length = struct.unpack("!I", padded_record[:4])[0]
            # Retrieve only the header and the actual ciphertext.
            record = padded_record[:4 + actual_length]
            # Reconstruct the original encrypted data (ciphertext || iv)
            ct_full = record[4:] + iv
            # Now decrypt.
            pt = SymmetricDecrypt(enc_key, ct_full)
            pt_values.add(pt)
        return pt_values
