import hashlib


def calculate_sha256(file_bytes):
    """
    Calculate the SHA-256 hash of file content.
    """
    sha256_hash = hashlib.sha256()
    sha256_hash.update(file_bytes)
    return sha256_hash.hexdigest()


def compare_hashes(current_hash, reference_hash):
    """
    Compare the current hash with a trusted reference hash.
    """
    return current_hash.strip().lower() == reference_hash.strip().lower()