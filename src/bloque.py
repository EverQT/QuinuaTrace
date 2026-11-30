import time
from .serializacion import serializar, sha256


class Bloque:
    """Representa un bloque de la cadena con los datos de trazabilidad y prueba de trabajo."""

    def __init__(self, indice, datos, hash_previo, dificultad, marca_tiempo=None):
        self.indice = indice
        self.marca_tiempo = marca_tiempo if marca_tiempo is not None else time.time()
        self.datos = datos
        self.hash_previo = hash_previo
        self.dificultad = dificultad
        self.nonce = 0
        self.hash = self.calcular_hash()

    def contenido(self):
        """Devuelve los campos que participan en el cálculo del hash."""
        return {
            "indice": self.indice,
            "marca_tiempo": self.marca_tiempo,
            "datos": self.datos,
            "hash_previo": self.hash_previo,
            "dificultad": self.dificultad,
            "nonce": self.nonce,
        }

    def calcular_hash(self):
        return sha256(serializar(self.contenido()))

    def minar(self):
        """Prueba nonces hasta que el hash empiece con la cantidad de ceros de la dificultad."""
        objetivo = "0" * self.dificultad
        self.nonce = 0
        self.hash = self.calcular_hash()
        while not self.hash.startswith(objetivo):
            self.nonce += 1
            self.hash = self.calcular_hash()
        return self.nonce + 1

    def a_dict(self):
        d = self.contenido()
        d["hash"] = self.hash
        return d

    @classmethod
    def desde_dict(cls, d):
        b = cls(d["indice"], d["datos"], d["hash_previo"], d["dificultad"], d["marca_tiempo"])
        b.nonce = d["nonce"]
        b.hash = d["hash"]
        return b
