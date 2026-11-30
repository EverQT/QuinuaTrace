# -----------------------------------------------------------------------------
# bloque.py — Un "eslabón" de la cadena
# -----------------------------------------------------------------------------
# Cada bloque guarda un evento de trazabilidad (datos), el enlace al bloque
# anterior y una prueba de trabajo (PoW) para hacer costoso falsificar la historia.

import time
from .serializacion import serializar, sha256


class Bloque:
    """Representa un bloque de la cadena con los datos de trazabilidad y prueba de trabajo."""

    def __init__(self, indice, datos, hash_previo, dificultad, marca_tiempo=None):
        # Posición del bloque en la cadena (0 = génesis)
        self.indice = indice
        # Momento del registro (si no viene de archivo, se usa la hora actual)
        self.marca_tiempo = marca_tiempo if marca_tiempo is not None else time.time()
        # Payload del negocio: lote, etapa, peso, actor, etc.
        self.datos = datos
        # Hash del bloque anterior: así se forma la cadena enlazada
        self.hash_previo = hash_previo
        # Cuántos ceros debe tener el hash al inicio (más dificultad = más trabajo)
        self.dificultad = dificultad
        # Número que se ajusta al minar hasta cumplir la dificultad
        self.nonce = 0
        # Huella del bloque (se recalcula si cambia nonce o cualquier campo)
        self.hash = self.calcular_hash()

    def contenido(self):
        """Devuelve los campos que participan en el cálculo del hash."""
        # Solo estos campos entran en el hash: si cambias datos sin reminar, se detecta
        return {
            "indice": self.indice,
            "marca_tiempo": self.marca_tiempo,
            "datos": self.datos,
            "hash_previo": self.hash_previo,
            "dificultad": self.dificultad,
            "nonce": self.nonce,
        }

    def calcular_hash(self):
        # Serializamos el contenido y aplicamos SHA-256
        return sha256(serializar(self.contenido()))

    def minar(self):
        """Prueba nonces hasta que el hash cumpla la dificultad (ceros iniciales)."""
        # Objetivo: hash que empiece con N ceros (N = dificultad)
        objetivo = "0" * self.dificultad
        self.nonce = 0
        self.hash = self.calcular_hash()
        # Búsqueda por fuerza bruta de un nonce válido (simulación simplificada de PoW)
        while not self.hash.startswith(objetivo):
            self.nonce += 1
            self.hash = self.calcular_hash()
        # Devuelve cuántos intentos hizo (útil para estadísticas en el notebook)
        return self.nonce + 1

    def a_dict(self):
        # Formato para guardar en JSON (incluye hash ya calculado)
        d = self.contenido()
        d["hash"] = self.hash
        return d

    @classmethod
    def desde_dict(cls, d):
        # Reconstruye un bloque leído desde archivo sin volver a minar
        b = cls(d["indice"], d["datos"], d["hash_previo"], d["dificultad"], d["marca_tiempo"])
        b.nonce = d["nonce"]
        b.hash = d["hash"]
        return b