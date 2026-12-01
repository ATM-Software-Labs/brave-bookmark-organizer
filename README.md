# sort · Brave Bookmark Organizer

Organizador local y open-source de marcadores de Brave desarrollado por **ATM Software Labs**.

Web y configurador interactivo: [sort.trujillomingorance.com](https://sort.trujillomingorance.com)

## Características principales

- **Carpetas y subcarpetas por temática**: clasifica tus marcadores con una taxonomía editable (`reglas.json`) y agrupa automáticamente lo no clasificado por dominio o palabras clave.
- **Orden por uso real**: aprende en local qué enlaces y carpetas abres más (`perfil_uso.json`) y los sube arriba en cada ejecución.
- **Inactividad justa**: calcula los días sin acceso respecto a la última actividad registrada en Brave, sin penalizar pausas o vacaciones.
- **Comprobación HTTP opcional (`--check-urls`)**: detecta enlaces rotos o caídos en paralelo.
- **Modo demo y simulación**: prueba el organizador sin tocar tu navegador con `--demo` o `--dry-run`.
- **100% local y privado**: backup automático antes de modificar `Bookmarks`, sin telemetría ni servidores externos.

## Requisitos

- Python 3.10 o superior
- Brave Browser

## Uso rápido

```bash
# Probar con marcadores de ejemplo en una copia temporal
python ordenar_brave_pro.py --demo

# Simular sobre tu perfil actual sin modificar Brave
python ordenar_brave_pro.py --dry-run --show-stale

# Ordenar marcadores comprobando URLs rotas
python ordenar_brave_pro.py --check-urls
```

### Opciones CLI

| Opción | Descripción |
| --- | --- |
| `--demo` | Ordena marcadores de ejemplo en una carpeta temporal. |
| `--dry-run` | Simula la organización sin modificar Brave ni el historial. |
| `--bookmarks RUTA` | Ruta explícita a un archivo `Bookmarks` (otro perfil, macOS/Linux). |
| `--check-urls` | Comprueba si las URLs responden vía HTTP. |
| `--timeout N` | Tiempo máximo de espera por URL en segundos (por defecto `4.0`). |
| `--stale-days N` | Días sin uso para marcar como inactivo (por defecto `90`). |
| `--show-stale` | Muestra el listado de marcadores inactivos. |
| `--move-stale` | Mueve marcadores inactivos a la carpeta `Inactivos`. |
| `--move-broken` | Mueve URLs rotas a la carpeta `Rotos`. |
| `--config RUTA` | Ruta al archivo de reglas (por defecto `reglas.json`). |
| `--usage-file RUTA` | Ruta al archivo de aprendizaje (por defecto `perfil_uso.json`). |
| `--no-restart` | No reabre Brave automáticamente al terminar. |

## Estructura del proyecto

- `ordenar_brave_pro.py`: script principal de organización.
- `docs/`: landing page, demo en navegador, generador de scripts (`.bat`, `.ps1`, `.sh`) y editor de `reglas.json` publicados en GitHub Pages.
- `reglas.json` / `perfil_uso.json`: generados en local al ejecutar el script (ignorados en Git).

## Licencia

Licencia MIT. Consulta [LICENSE](LICENSE) para más detalles.
