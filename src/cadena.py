import json
from pathlib import Path
from .bloque import Bloque


class Cadena:
    """Administra el bloque génesis, nuevos bloques, validación y guardado en JSON."""

    GENESIS_DATOS = {"mensaje": "Génesis QuinuaTrace"}
    GENESIS_TIEMPO = 1795737600.0

    def __init__(self, dificultad=2):
        if dificultad < 1 or dificultad > 5:
            raise ValueError("La dificultad debe estar entre 1 y 5.")
        self.dificultad = dificultad
        self.bloques = [self.crear_genesis()]

    def crear_genesis(self):
        g = Bloque(0, dict(self.GENESIS_DATOS), "0" * 64, 1, self.GENESIS_TIEMPO)
        g.minar()
        return g

    def ultimo(self):
        return self.bloques[-1]

    def agregar_bloque(self, datos):
        nuevo = Bloque(
            indice=len(self.bloques),
            datos=datos,
            hash_previo=self.ultimo().hash,
            dificultad=self.dificultad,
        )
        nuevo.minar()
        self.bloques.append(nuevo)
        return nuevo

    def validar(self):
        """Revisa que todos los bloques mantengan su hash, enlace y prueba de trabajo."""
        for i, b in enumerate(self.bloques):
            if b.hash != b.calcular_hash():
                return False, f"Bloque {i}: el hash no coincide con el contenido (dato alterado)."
            if not b.hash.startswith("0" * b.dificultad):
                return False, f"Bloque {i}: no cumple la prueba de trabajo."
            if i == 0:
                if b.hash != self.crear_genesis().hash:
                    return False, "Bloque 0: el bloque génesis fue alterado."
                continue
            if b.hash_previo != self.bloques[i - 1].hash:
                return False, f"Bloque {i}: el enlace con el bloque {i - 1} está roto."
            if b.indice != i:
                return False, f"Bloque {i}: el índice no coincide con su posición."
        return True, f"Cadena válida: {len(self.bloques)} bloques verificados."

    def es_valida(self):
        return self.validar()[0]

    def trabajo_acumulado(self):
        return sum(16 ** b.dificultad for b in self.bloques)

    def guardar(self, ruta):
        contenido = {
            "dificultad": self.dificultad,
            "bloques": [b.a_dict() for b in self.bloques],
        }
        Path(ruta).parent.mkdir(parents=True, exist_ok=True)
        Path(ruta).write_text(json.dumps(contenido, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def cargar(cls, ruta):
        contenido = json.loads(Path(ruta).read_text(encoding="utf-8"))
        cadena = cls(dificultad=contenido["dificultad"])
        cadena.bloques = [Bloque.desde_dict(d) for d in contenido["bloques"]]
        ok, mensaje = cadena.validar()
        if not ok:
            raise ValueError(f"Archivo rechazado: {mensaje}")
        return cadena
