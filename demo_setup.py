"""Inicialización del kernel para demo.ipynb (importar desde cualquier celda)."""

from __future__ import annotations

import inspect
import sys
from pathlib import Path

_FLAG = "_QUINUA_ENTORNO_OK"


def _find_root() -> Path:
    root = Path.cwd().resolve()
    for _ in range(8):
        if (root / "src" / "cadena.py").is_file():
            return root
        if root.parent == root:
            break
        root = root.parent
    raise RuntimeError(
        "No encuentro src/cadena.py. Abre la carpeta quinuatrace como workspace en Cursor."
    )


def _caller_globals() -> dict:
    try:
        from IPython import get_ipython

        ip = get_ipython()
        if ip is not None:
            return ip.user_ns
    except ImportError:
        pass
    frame = inspect.currentframe()
    if frame and frame.f_back:
        return frame.f_back.f_globals
    return globals()


def ensure_quinuatrace() -> None:
    """Carga imports y variables en el namespace del notebook."""
    g = _caller_globals()
    if g.get(_FLAG):
        return

    root = _find_root()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    import copy
    import json
    import time

    from src.cadena import Cadena
    from src.merkle import hash_evento, prueba_merkle, raiz_merkle, verificar_merkle
    from src.red import Nodo, Red
    from src.serializacion import serializar, sha256
    from src.trazabilidad import RegistroTrazabilidad

    datos = root / "datos"
    resultados = root / "resultados"
    datos.mkdir(exist_ok=True)
    resultados.mkdir(exist_ok=True)

    g.update(
        {
            "copy": copy,
            "json": json,
            "time": time,
            "Path": Path,
            "sys": sys,
            "ROOT": root,
            "DATOS": datos,
            "RESULTADOS": resultados,
            "Cadena": Cadena,
            "RegistroTrazabilidad": RegistroTrazabilidad,
            "hash_evento": hash_evento,
            "raiz_merkle": raiz_merkle,
            "prueba_merkle": prueba_merkle,
            "verificar_merkle": verificar_merkle,
            "Nodo": Nodo,
            "Red": Red,
            "serializar": serializar,
            "sha256": sha256,
            _FLAG: True,
        }
    )


def require_registro() -> None:
    g = _caller_globals()
    if "registro" not in g:
        raise RuntimeError(
            "Ejecuta la celda de la **sección 2** (minado con eventos_ejemplo.json) antes."
        )


def require_merkle_lote(lote: str = "QUI-001") -> None:
    """Crea eventos_lote, hojas y raiz si no corriste la celda Merkle anterior."""
    require_registro()
    ensure_quinuatrace()
    g = _caller_globals()
    if "eventos_lote" in g and "hojas" in g:
        return
    g["eventos_lote"] = g["registro"].historial_lote(lote)
    g["hojas"] = [g["hash_evento"](e) for e in g["eventos_lote"]]
    g["raiz"] = g["raiz_merkle"](g["hojas"])


def _corto(h: str, n: int = 10) -> str:
    return f"{h[:n]}…{h[-n:]}"


def demo_merkle_explicacion(eventos_lote, posicion: int = 2) -> dict:
    """
    Imprime una explicación paso a paso del árbol de Merkle para el notebook.
    Devuelve hojas, raiz y camino para reutilizar en otras celdas.
    """
    ensure_quinuatrace()
    from src.merkle import hash_evento, hash_par, prueba_merkle, raiz_merkle, verificar_merkle

    hojas = [hash_evento(e) for e in eventos_lote]
    raiz = raiz_merkle(hojas)

    print("=" * 70)
    print("ÁRBOL DE MERKLE — idea simple")
    print("=" * 70)
    print(
        """
Imagina un torneo de huellas digitales:
  • Cada evento del lote es una HOJA (hash del evento).
  • Se emparejan de a dos y se fusionan en un nodo padre (hash del par).
  • Se repite hasta quedar UNA sola huella arriba: la RAÍZ.
  • La raíz resume TODO el lote sin guardar otra copia gigante.

Analogía trazabilidad: con la raíz + una 'prueba' corta puedes demostrar
que un evento (p. ej. procesamiento) perteneció a ese lote, sin mostrar
todos los demás eventos al comprador.
"""
    )

    print("Paso 1 · HOJAS (un hash por evento)")
    print("-" * 70)
    print(f"Lote QUI-001: {len(eventos_lote)} eventos\n")
    for i, ev in enumerate(eventos_lote):
        print(
            f"  [{i}] {ev['evento']:<14} {ev['peso_kg']:>4} kg  {ev['actor']:<12}  {_corto(hojas[i])}"
        )

    print("\nPaso 2 · SUBIR NIVELES (emparejar y combinar)")
    print("-" * 70)
    nivel = list(hojas)
    niv = 0
    while len(nivel) > 1:
        if len(nivel) % 2 == 1:
            print(f"  Nivel {niv}: hay {len(nivel)} nodos (impar) → duplicamos el último")
            nivel.append(nivel[-1])
        print(f"  Nivel {niv} forma {len(nivel) // 2} padre(s):")
        nuevo = []
        for i in range(0, len(nivel), 2):
            izq, der = nivel[i], nivel[i + 1]
            padre = hash_par(izq, der)
            nuevo.append(padre)
            print(f"    • par {i // 2}: {_corto(izq)}  +  {_corto(der)}  →  {_corto(padre)}")
        nivel = nuevo
        niv += 1

    print(f"\nPaso 3 · RAÍZ (resumen del lote completo)")
    print("-" * 70)
    print(f"  raiz = {raiz}")

    print("\nPaso 4 · PRUEBA DE INCLUSIÓN (sin revelar todos los eventos)")
    print("-" * 70)
    ev = eventos_lote[posicion]
    camino = prueba_merkle(hojas, posicion)
    print(f"  Queremos probar el evento [{posicion}] {ev['evento']} ({ev['peso_kg']} kg)")
    print("  Solo damos: hash del evento + hashes hermanos del camino hacia arriba:\n")
    for paso, (lado, hermano) in enumerate(camino, 1):
        print(f"    paso {paso}: hermano a la {lado} → {_corto(hermano)}")
    valida = verificar_merkle(hojas[posicion], camino, raiz)
    print(f"\n  ¿Llega a la misma raíz? {'SÍ ✓' if valida else 'NO ✗'}  (esperado: SÍ)")

    hoja_falsa = hash_evento({**ev, "peso_kg": 999})
    print("\nPaso 5 · Si alguien altera el evento (peso 999 kg)")
    print("-" * 70)
    rechazada = not verificar_merkle(hoja_falsa, camino, raiz)
    print(f"  ¿La prueba antigua sigue valiendo? {'NO ✓ (rechazada)' if rechazada else 'SÍ (mal)'}")

    print("\nEsquema con 5 hojas (QUI-001):")
    print(
        """
                    [ RAÍZ ]
                   /        \\
              [N1-0]          [N1-1]
             /     \\         /     \\
        [0]cose [1]aco   [2]pro [3]tra
                              \\
                           [4]rec (dup)
        (5 hojas → se duplica recepción para emparejar)
"""
    )
    print("=" * 70)

    g = _caller_globals()
    g["eventos_lote"] = eventos_lote
    g["hojas"] = hojas
    g["raiz"] = raiz
    g["camino_merkle"] = camino

    return {"hojas": hojas, "raiz": raiz, "camino": camino, "posicion": posicion}