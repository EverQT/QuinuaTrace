# -----------------------------------------------------------------------------
# merkle.py — Árbol de Merkle (prueba de que un evento pertenece a un conjunto)
# -----------------------------------------------------------------------------
# Útil para demostrar "este evento estaba en el lote X" sin mostrar todos los eventos.
# Complementa la cadena lineal; no reemplaza la validación de bloques.

from .serializacion import serializar, sha256


def hash_par(izquierda, derecha):
    """Combina dos hashes y calcula su huella."""
    # En un árbol Merkle, cada nodo padre es el hash de sus dos hijos concatenados
    return sha256(izquierda + derecha)


def raiz_merkle(hojas):
    """Calcula la raíz de Merkle de una lista de hashes."""
    if not hojas:
        return sha256("")
    nivel = list(hojas)
    # Subimos nivel a nivel hasta quedar un solo hash (la raíz)
    while len(nivel) > 1:
        # Si hay cantidad impar, duplicamos la última hoja (convención estándar)
        if len(nivel) % 2 == 1:
            nivel.append(nivel[-1])
        nivel = [hash_par(nivel[i], nivel[i + 1]) for i in range(0, len(nivel), 2)]
    return nivel[0]


def prueba_merkle(hojas, posicion):
    """Devuelve el camino de hashes hermanos necesarios para demostrar una hoja."""
    # Cada paso guarda si el hermano va a la izquierda o derecha al combinar
    camino = []
    nivel = list(hojas)
    while len(nivel) > 1:
        if len(nivel) % 2 == 1:
            nivel.append(nivel[-1])
        if posicion % 2 == 0:
            camino.append(("derecha", nivel[posicion + 1]))
        else:
            camino.append(("izquierda", nivel[posicion - 1]))
        nivel = [hash_par(nivel[i], nivel[i + 1]) for i in range(0, len(nivel), 2)]
        posicion //= 2
    return camino


def verificar_merkle(hoja, camino, raiz):
    """Verifica si una hoja llega a la raíz usando su camino de prueba."""
    actual = hoja
    # Reconstruimos hacia arriba con los hermanos del camino
    for lado, hermana in camino:
        if lado == "derecha":
            actual = hash_par(actual, hermana)
        else:
            actual = hash_par(hermana, actual)
    return actual == raiz


def hash_evento(evento):
    """Convierte un evento (dict) en una hoja del árbol."""
    return sha256(serializar(evento))