"""Secure PIN hashing and verification. Raw PINs are never persisted or logged."""
import hashlib, hmac, os
class PINManager:
    def __init__(self, salt=None, stored_hash=None, n=2**14, r=8, p=1):
        self.salt = salt or os.urandom(16)
        self._hash = stored_hash
        self.n, self.r, self.p = n, r, p
    @property
    def is_configured(self):
        return self._hash is not None
    @staticmethod
    def _valid(pin):
        return isinstance(pin, str) and 4 <= len(pin) <= 12 and pin.isdigit()
    def set_pin(self, pin):
        if not self._valid(pin): raise ValueError("PIN must contain 4-12 digits.")
        self._hash = hashlib.scrypt(pin.encode(), salt=self.salt, n=self.n, r=self.r, p=self.p)
        return self.export_verifier()
    def verify(self, pin):
        if self._hash is None or not self._valid(pin): return False
        candidate = hashlib.scrypt(pin.encode(), salt=self.salt, n=self.n, r=self.r, p=self.p)
        return hmac.compare_digest(candidate, self._hash)
    def export_verifier(self):
        if self._hash is None: return None
        return {"salt": self.salt.hex(), "hash": self._hash.hex(), "n": self.n, "r": self.r, "p": self.p}
    @classmethod
    def from_verifier(cls, data):
        salt = bytes.fromhex(data["salt"])
        stored_hash = bytes.fromhex(data["hash"])
        n = int(data.get("n", 2**14))
        r = int(data.get("r", 8))
        p = int(data.get("p", 1))
        if (len(salt) < 16 or len(stored_hash) != 64
                or n < 2 or n > 2**18 or n & (n - 1)
                or not 1 <= r <= 32 or not 1 <= p <= 16):
            raise ValueError("Invalid PIN verifier.")
        return cls(salt, stored_hash, n, r, p)
