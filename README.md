# QuinuaTrace

**Proyecto (Modalidad B)** · Trazabilidad de lotes de quinua boliviana con blockchain elemental.

| Campo | Detalle |
|--------|---------|
| **Asignatura** | Blockchain / trazabilidad |
| **Grupo** | *QUINUA TRACE* |
| **Integrantes** | *PEÑALOZA LOPEZ ALFIO PABLO
                     POLO SERRANO MARCO
                     QUISPE TORREZ * |
| **Repositorio** | https://github.com/EverQT/QuinuaTrace |

## Descripción

Prototipo modular en Python: cadena enlazada con PoW, reglas de trazabilidad por etapas, persistencia JSON, árbol de Merkle y simulación de red entre nodos. La lógica vive en `src/`; `demo.ipynb` muestra el flujo completo sin duplicar código.

## Estructura del proyecto

```text
quinuatrace/                    (proyecto-<nombre-del-grupo>)
├── README.md                   ← este archivo (portada)
├── requirements.txt            ← dependencias (usar venv local, no subir .venv)
├── .gitignore
├── demo_setup.py               ← ayuda para ejecutar celdas del notebook
├── src/
│   ├── serializacion.py
│   ├── bloque.py
│   ├── cadena.py
│   ├── trazabilidad.py
│   ├── merkle.py               ← extensión A
│   └── red.py                  ← extensión B
├── tests/
│   └── test_quinuatrace.py
├── demo.ipynb
├── datos/
│   ├── eventos_ejemplo.json
│   └── cadena_quinua.json
└── informe/
    └── informe_quinuatrace.pdf ← informe técnico (entregar PDF)
```

## Requisitos

- Python 3.10 o superior (probado con 3.12)
- Git

## Instalación

```powershell
cd ruta\a\quinuatrace
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Ejecución

### Pruebas automáticas

```powershell
$env:PYTHONPATH = (Get-Location).Path
python -m pytest tests/ -v
```

### Demostración (Jupyter)

1. Abrir la carpeta del proyecto como workspace en Cursor/VS Code.
2. Abrir `demo.ipynb`.
3. Ejecutar **Run All** (o celda 1 → 2 → … en orden).
4. El notebook usa `demo_setup.py` para preparar imports en cada celda.

### Datos de ejemplo

- `datos/eventos_ejemplo.json` — eventos para registrar en cadena.
- `datos/cadena_quinua.json` — cadena persistida (validación al cargar).

## Licencia y uso académico

Proyecto educativo del curso. Consultar lineamientos del docente para citación y entrega.