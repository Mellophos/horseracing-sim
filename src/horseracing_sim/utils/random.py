import hashlib
import secrets


def random_seed() -> int:
    """Generate a random seed."""
    return secrets.randbits(64)


def derive_seed(master_seed: int, *identifiers: str | int) -> int:
    """Derive a deterministic seed from a master seed and identifiers."""
    data = ":".join(map(str, (master_seed, *identifiers)))
    digest = hashlib.sha256(data.encode("utf-8")).digest()

    return int.from_bytes(digest[:8], byteorder="big")
