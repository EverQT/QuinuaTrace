import hashlib
import json


def serializar(objeto):
    """Convierte un diccionario en texto JSON ordenado para que siempre dé el mismo hash."""
    return json.dumps(
        objeto,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )


def sha256(texto):
    """Calcula la huella SHA-256 de un texto en 64 caracteres."""
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()
