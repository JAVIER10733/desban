from __future__ import annotations

import hashlib
import hmac
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from desban.domain.ports.cripto import Cripto


class AESGCMCripto(Cripto):
    _NONCE_BYTES = 12

    def __init__(self, key_hex: str, salt: str) -> None:
        key = bytes.fromhex(key_hex)
        if len(key) != 32:
            raise ValueError("key debe ser 32 bytes")
        self._aes = AESGCM(key)
        self._salt = salt.encode("utf-8")

    def cifrar(self, texto: str) -> bytes:
        nonce = os.urandom(self._NONCE_BYTES)
        ct = self._aes.encrypt(nonce, texto.encode("utf-8"), None)
        return nonce + ct

    def descifrar(self, cifrado: bytes) -> str:
        if len(cifrado) < self._NONCE_BYTES + 16:
            raise ValueError("cifrado demasiado corto")
        nonce = cifrado[: self._NONCE_BYTES]
        ct = cifrado[self._NONCE_BYTES :]
        pt = self._aes.decrypt(nonce, ct, None)
        return pt.decode("utf-8")

    def hash_busqueda(self, texto: str) -> str:
        return hmac.new(
            self._salt, texto.encode("utf-8"), hashlib.sha256
        ).hexdigest()