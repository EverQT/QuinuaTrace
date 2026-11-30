# -----------------------------------------------------------------------------
# serializacion.py — Convertir datos a texto y calcular su "huella" digital
# -----------------------------------------------------------------------------
# Antes de hashear, hay que escribir los datos siempre de la misma manera.
# Si no, el mismo evento podría dar hashes distintos y la cadena no sería fiable.

import hashlib
import json


def serializar(objeto):
    """Convierte un diccionario en texto JSON ordenado para que siempre dé el mismo hash."""
    # sort_keys: mismo contenido, mismo orden de claves → mismo texto → mismo hash
    # ensure_ascii=False: respeta tildes y eñes (importante en nombres de lugares)
    # separators compactos: sin espacios extra que cambien el hash
    return json.dumps(
        objeto,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )


def sha256(texto):
    """Calcula la huella SHA-256 de un texto en 64 caracteres."""
    # SHA-256 es una función unidireccional: del texto sale un código fijo;
    # un cambio mínimo en el texto cambia por completo el código (detecta alteraciones).
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()