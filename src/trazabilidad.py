from .cadena import Cadena

ETAPAS = ["cosecha", "acopio", "procesamiento", "transporte", "recepcion"]

ROLES = {
    "COOP-001": ["cosecha"],
    "ACOPIO-001": ["acopio", "procesamiento"],
    "EXPORT-001": ["transporte", "recepcion"],
}


class RegistroTrazabilidad:
    """Valida las reglas básicas de cada lote de quinua antes de guardarlo en la cadena."""

    CAMPOS = ["lote", "evento", "lugar", "peso_kg", "actor", "fecha_evento", "observacion"]

    def __init__(self, cadena=None):
        self.cadena = cadena if cadena is not None else Cadena(dificultad=2)

    def _eventos_lote(self, codigo):
        return [b.datos for b in self.cadena.bloques[1:] if b.datos.get("lote") == codigo]

    def validar_evento(self, evento):
        for campo in self.CAMPOS:
            if campo not in evento:
                raise ValueError(f"Falta el campo obligatorio: {campo}")

        if evento["evento"] not in ETAPAS:
            raise ValueError(f"Etapa desconocida: {evento['evento']}")

        actor = evento["actor"]
        if actor not in ROLES or evento["evento"] not in ROLES[actor]:
            raise ValueError(f"El participante {actor} no está autorizado para {evento['evento']}.")

        if evento["peso_kg"] <= 0:
            raise ValueError("El peso debe ser mayor a cero.")

        anteriores = self._eventos_lote(evento["lote"])
        if len(anteriores) >= len(ETAPAS):
            raise ValueError(f"El lote {evento['lote']} ya completó todas las etapas.")

        etapa_esperada = ETAPAS[len(anteriores)]
        if evento["evento"] != etapa_esperada:
            raise ValueError(f"Orden incorrecto para {evento['lote']}: se esperaba '{etapa_esperada}'.")

    def registrar_evento(self, evento):
        self.validar_evento(evento)
        return self.cadena.agregar_bloque(dict(evento))

    def historial_lote(self, codigo):
        return [dict(e) for e in self._eventos_lote(codigo)]

    def lotes(self):
        return sorted({b.datos["lote"] for b in self.cadena.bloques[1:]})
