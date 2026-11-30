# -----------------------------------------------------------------------------
# trazabilidad.py — Reglas del negocio (quinua), antes de escribir en blockchain
# -----------------------------------------------------------------------------
# No todo evento puede ser un bloque: hay etapas en orden, actores permitidos y campos.

from .cadena import Cadena

# Ciclo de vida de un lote: una sola vez cada etapa, en este orden
ETAPAS = ["cosecha", "acopio", "procesamiento", "transporte", "recepcion"]

# Quién puede registrar qué etapa (simula cooperativa, centro de acopio, exportador)
ROLES = {
    "COOP-001": ["cosecha"],
    "ACOPIO-001": ["acopio", "procesamiento"],
    "EXPORT-001": ["transporte", "recepcion"],
}


class RegistroTrazabilidad:
    """Valida las reglas básicas de cada lote de quinua antes de guardarlo en la cadena."""

    # Todos los eventos deben traer estos campos (formulario estándar)
    CAMPOS = ["lote", "evento", "lugar", "peso_kg", "actor", "fecha_evento", "observacion"]

    def __init__(self, cadena=None):
        # Puede reutilizar una cadena existente o crear una nueva con dificultad 2
        self.cadena = cadena if cadena is not None else Cadena(dificultad=2)

    def _eventos_lote(self, codigo):
        # Eventos ya registrados para un lote (ignora el bloque génesis)
        return [b.datos for b in self.cadena.bloques[1:] if b.datos.get("lote") == codigo]

    def validar_evento(self, evento):
        # --- Formato básico ---
        for campo in self.CAMPOS:
            if campo not in evento:
                raise ValueError(f"Falta el campo obligatorio: {campo}")

        if evento["evento"] not in ETAPAS:
            raise ValueError(f"Etapa desconocida: {evento['evento']}")

        # --- Permisos por actor ---
        actor = evento["actor"]
        if actor not in ROLES or evento["evento"] not in ROLES[actor]:
            raise ValueError(f"El participante {actor} no está autorizado para {evento['evento']}.")

        if evento["peso_kg"] <= 0:
            raise ValueError("El peso debe ser mayor a cero.")

        # --- Orden del flujo para este lote ---
        anteriores = self._eventos_lote(evento["lote"])
        if len(anteriores) >= len(ETAPAS):
            raise ValueError(f"El lote {evento['lote']} ya completó todas las etapas.")

        # La siguiente etapa obligatoria depende de cuántos eventos ya tiene el lote
        etapa_esperada = ETAPAS[len(anteriores)]
        if evento["evento"] != etapa_esperada:
            raise ValueError(f"Orden incorrecto para {evento['lote']}: se esperaba '{etapa_esperada}'.")

    def registrar_evento(self, evento):
        # Primero reglas de negocio; solo si pasan, se mina un bloque nuevo
        self.validar_evento(evento)
        return self.cadena.agregar_bloque(dict(evento))

    def historial_lote(self, codigo):
        """Lista cronológica de eventos de un lote (copia de los datos)."""
        return [dict(e) for e in self._eventos_lote(codigo)]

    def lotes(self):
        """Códigos de lote distintos que aparecen en la cadena."""
        return sorted({b.datos["lote"] for b in self.cadena.bloques[1:]})