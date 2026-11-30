import json
import pytest
from src.serializacion import serializar, sha256
from src.cadena import Cadena
from src.trazabilidad import RegistroTrazabilidad
from src.merkle import hash_evento, raiz_merkle, prueba_merkle, verificar_merkle
from src.red import Nodo, Red


def evento_ejemplo():
    return {
        "lote": "QUI-001",
        "evento": "cosecha",
        "lugar": "Salinas de Garci Mendoza",
        "peso_kg": 500,
        "actor": "COOP-001",
        "fecha_evento": "2026-11-01",
        "observacion": "cosecha inicial",
    }


def test_hash_determinista():
    h1 = sha256(serializar({"lote": "QUI-001", "peso": 500}))
    h2 = sha256(serializar({"peso": 500, "lote": "QUI-001"}))
    assert h1 == h2 and len(h1) == 64


def test_cadena_valida_y_pow():
    c = Cadena(dificultad=2)
    b = c.agregar_bloque(evento_ejemplo())
    assert c.es_valida() and b.hash.startswith("00")


def test_detecta_manipulacion():
    c = Cadena(dificultad=1)
    c.agregar_bloque(evento_ejemplo())
    c.bloques[1].datos["peso_kg"] = 999
    ok, mensaje = c.validar()
    assert not ok and "Bloque 1" in mensaje


def test_reglas_trazabilidad():
    reg = RegistroTrazabilidad(Cadena(dificultad=1))
    reg.registrar_evento(evento_ejemplo())
    assert reg.lotes() == ["QUI-001"]

    # Debe rechazar etapa fuera de orden (saltar de cosecha a transporte)
    malo = evento_ejemplo()
    malo["evento"] = "transporte"
    malo["actor"] = "EXPORT-001"
    with pytest.raises(ValueError):
        reg.registrar_evento(malo)


def test_persistencia_json(tmp_path):
    c = Cadena(dificultad=1)
    c.agregar_bloque(evento_ejemplo())
    archivo = tmp_path / "cadena.json"
    c.guardar(archivo)

    recuperada = Cadena.cargar(archivo)
    assert recuperada.ultimo().hash == c.ultimo().hash

    # Si alteran el archivo JSON debe fallar
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    datos["bloques"][1]["datos"]["peso_kg"] = 800
    archivo.write_text(json.dumps(datos), encoding="utf-8")
    with pytest.raises(ValueError):
        Cadena.cargar(archivo)


def test_merkle_inclusion():
    eventos = [{"evento": f"etapa_{i}"} for i in range(5)]
    hojas = [hash_evento(e) for e in eventos]
    raiz = raiz_merkle(hojas)
    camino = prueba_merkle(hojas, 2)
    assert verificar_merkle(hojas[2], camino, raiz)
    assert not verificar_merkle(hash_evento({"evento": "falso"}), camino, raiz)


def test_red_consenso():
    base = Cadena(dificultad=1)
    red = Red()
    n1 = Nodo("COOP-001", base)
    n2 = Nodo("ACOPIO-001", base)
    n3 = Nodo("EXPORT-001", base)
    for n in (n1, n2, n3):
        red.agregar(n)

    n1.minar({"evento": "rama_A1"})
    n1.minar({"evento": "rama_A2"})
    n2.minar({"evento": "rama_B1"})
    assert not red.en_consenso()

    red.difundir("COOP-001")
    assert red.en_consenso()
