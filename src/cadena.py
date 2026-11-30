# -----------------------------------------------------------------------------
# cadena.py — La blockchain en sí: lista ordenada de bloques
# -----------------------------------------------------------------------------
# Crea el bloque génesis, añade eventos minados, valida integridad y guarda/carga JSON.

import json
from pathlib import Path
from .bloque import Bloque


class Cadena:
    """Administra el bloque génesis, nuevos bloques, validación y guardado en JSON."""

    # Primer bloque fijo del sistema (mismo mensaje y tiempo para todos los participantes)
    GENESIS_DATOS = {"mensaje": "Génesis QuinuaTrace"}
    GENESIS_TIEMPO = 1795737600.0

    def __init__(self, dificultad=2):
        # La dificultad limita el PoW: valores altos = minado más lento (demo entre 1 y 5)
        if dificultad < 1 or dificultad > 5:
            raise ValueError("La dificultad debe estar entre 1 y 5.")
        self.dificultad = dificultad
        # La cadena siempre empieza con génesis en bloques[0]
        self.bloques = [self.crear_genesis()]

    def crear_genesis(self):
        # Bloque 0: sin datos de lote, hash_previo en ceros, se mina una vez
        g = Bloque(0, dict(self.GENESIS_DATOS), "0" * 64, 1, self.GENESIS_TIEMPO)
        g.minar()
        return g

    def ultimo(self):
        """Devuelve el bloque más reciente (punta de la cadena)."""
        return self.bloques[-1]

    def agregar_bloque(self, datos):
        # Cada nuevo bloque enlaza al hash del anterior y se mina con la dificultad actual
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
            # 1) El hash guardado debe coincidir con recalcular (detecta datos tocados)
            if b.hash != b.calcular_hash():
                return False, f"Bloque {i}: el hash no coincide con el contenido (dato alterado)."
            # 2) Debe cumplir PoW (ceros iniciales según dificultad)
            if not b.hash.startswith("0" * b.dificultad):
                return False, f"Bloque {i}: no cumple la prueba de trabajo."
            # 3) Génesis debe ser idéntico al que el sistema generaría hoy
            if i == 0:
                if b.hash != self.crear_genesis().hash:
                    return False, "Bloque 0: el bloque génesis fue alterado."
                continue
            # 4) Enlace con el bloque anterior
            if b.hash_previo != self.bloques[i - 1].hash:
                return False, f"Bloque {i}: el enlace con el bloque {i - 1} está roto."
            # 5) El índice debe coincidir con su posición en la lista
            if b.indice != i:
                return False, f"Bloque {i}: el índice no coincide con su posición."
        return True, f"Cadena válida: {len(self.bloques)} bloques verificados."

    def es_valida(self):
        """Atajo booleano: True si la cadena pasa todas las comprobaciones."""
        return self.validar()[0]

    def trabajo_acumulado(self):
        # Métrica para elegir "la mejor cadena" en la red: más dificultad acumulada = más trabajo
        return sum(16 ** b.dificultad for b in self.bloques)

    def guardar(self, ruta):
        # Persistencia: un archivo JSON con dificultad global y lista de bloques
        contenido = {
            "dificultad": self.dificultad,
            "bloques": [b.a_dict() for b in self.bloques],
        }
        Path(ruta).parent.mkdir(parents=True, exist_ok=True)
        Path(ruta).write_text(json.dumps(contenido, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def cargar(cls, ruta):
        # Al cargar, se valida todo: un JSON editado a mano debe rechazarse
        contenido = json.loads(Path(ruta).read_text(encoding="utf-8"))
        cadena = cls(dificultad=contenido["dificultad"])
        cadena.bloques = [Bloque.desde_dict(d) for d in contenido["bloques"]]
        ok, mensaje = cadena.validar()
        if not ok:
            raise ValueError(f"Archivo rechazado: {mensaje}")
        return cadena