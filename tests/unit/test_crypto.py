from __future__ import annotations

from desban.infrastructure.security.crypto import AESGCMCripto


def test_cifrar_descifrar_roundtrip(cripto: AESGCMCripto) -> None:
    original = "+593991459589"
    ct = cripto.cifrar(original)
    assert ct != original.encode()
    assert cripto.descifrar(ct) == original


def test_hash_es_determinista(cripto: AESGCMCripto) -> None:
    h1 = cripto.hash_busqueda("+593991459589")
    h2 = cripto.hash_busqueda("+593991459589")
    assert h1 == h2
    assert len(h1) == 64


def test_hash_distinto_para_distintos_numeros(cripto: AESGCMCripto) -> None:
    h1 = cripto.hash_busqueda("+593991459589")
    h2 = cripto.hash_busqueda("+593991459580")
    assert h1 != h2


def test_cifrado_distinto_cada_vez(cripto: AESGCMCripto) -> None:
    a = cripto.cifrar("+593991459589")
    b = cripto.cifrar("+593991459589")
    assert a != b  # nonce aleatorio