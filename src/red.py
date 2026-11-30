# -----------------------------------------------------------------------------
# red.py — Simulación de varios participantes con su propia copia de la cadena
# -----------------------------------------------------------------------------
# Cada actor (nodo) puede minar bloques locales; al difundir, adoptan la cadena
# con más "trabajo acumulado" si es válida y comparte el mismo génesis.

import copy


class Nodo:
    """Participante de la red con su propia copia de la cadena."""

    def __init__(self, nombre, cadena_base):
        self.nombre = nombre
        # Copia profunda: lo que mina un nodo no altera el original de otro
        self.cadena = copy.deepcopy(cadena_base)

    def minar(self, datos):
        """Añade y mina un bloque en la cadena local del nodo."""
        return self.cadena.agregar_bloque(datos)

    def recibir(self, otra):
        """Adopta otra cadena solo si comparte génesis, es válida y tiene más trabajo."""
        # Todas las ramas válidas deben nacer del mismo génesis (misma "red")
        if otra.bloques[0].hash != self.cadena.bloques[0].hash:
            return False, "rechaza: génesis diferente"
        ok, mensaje = otra.validar()
        if not ok:
            return False, f"rechaza: {mensaje}"
        # Regla simplificada de consenso: cadena más larga / más trabajo gana
        if otra.trabajo_acumulado() <= self.cadena.trabajo_acumulado():
            return False, "ignora: no tiene más trabajo acumulado"
        self.cadena = copy.deepcopy(otra)
        return True, "adopta: cadena con más trabajo acumulado"


class Red:
    """Simula la comunicación entre los nodos participantes."""

    def __init__(self):
        self.nodos = {}

    def agregar(self, nodo):
        self.nodos[nodo.nombre] = nodo

    def difundir(self, origen):
        """Un nodo envía su cadena a los demás; cada uno decide si la adopta."""
        resultados = {}
        cadena_origen = self.nodos[origen].cadena
        for nombre, nodo in self.nodos.items():
            if nombre != origen:
                _, motivo = nodo.recibir(cadena_origen)
                resultados[nombre] = motivo
        return resultados

    def en_consenso(self):
        """True si todos los nodos tienen el mismo hash en la punta de la cadena."""
        puntas = {n.cadena.ultimo().hash for n in self.nodos.values()}
        return len(puntas) == 1

    def estado(self):
        """Resumen legible: largo, punta y trabajo por nodo."""
        return {
            nombre: {
                "bloques": len(n.cadena.bloques),
                "punta": n.cadena.ultimo().hash,
                "trabajo": n.cadena.trabajo_acumulado(),
            }
            for nombre, n in self.nodos.items()
        }