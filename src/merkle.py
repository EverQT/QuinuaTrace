from .serializacion import serializar, sha256


def hash_par(izquierda, derecha):
    """Combina dos hashes y calcula su huella."""
    return sha256(izquierda + derecha)


def raiz_merkle(hojas):
    """Calcula la raíz de Merkle de una lista de hashes."""
    if not hojas:
        return sha256("")
    nivel = list(hojas)
    while len(nivel) > 1:
        if len(nivel) % 2 == 1:
            nivel.append(nivel[-1])
        nivel = [hash_par(nivel[i], nivel[i + 1]) for i in range(0, len(nivel), 2)]
    return nivel[0]


def prueba_merkle(hojas, posicion):
    """Devuelve el camino de hashes hermanos necesarios para demostrar una hoja."""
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
    for lado, hermana in camino:
        if lado == "derecha":
            actual = hash_par(actual, hermana)
        else:
            actual = hash_par(hermana, actual)
    return actual == raiz


def hash_evento(evento):
    return sha256(serializar(evento))
