# Brave Bookmark Organizer

Organizador **local y open source** de marcadores de Brave, por [ATM Software Labs](https://github.com/ATM-Software-Labs). Agrupa por temática, ordena por uso real y detecta enlaces rotos o abandonados. Sin cuentas, sin nube.

🌐 **Configurador de reglas:** [sort.trujillomingorance.com](https://sort.trujillomingorance.com)

## Características

- **Carpetas y subcarpetas por temática**, ordenadas de mayor a menor uso real.
- **Inactividad justa:** los días sin acceso se miden contra la última actividad registrada en Brave, no contra el calendario.
- **Comprobación HTTP opcional** (`--check-urls`) para detectar enlaces caídos. Omite `localhost` y redes privadas.
- **Aprendizaje local:** recuerda qué dominios abres para clasificar mejor la próxima vez.
- **Seguro:** backup automático, escritura atómica, `--dry-run` y confirmación antes de cerrar Brave. Los marcadores excluidos o internos (`brave://`) nunca se borran.
- **Multiplataforma:** Windows, macOS y Linux.

## Requisitos

Python 3.8 o superior y Brave. No tiene dependencias externas.

## Uso

```bash
python ordenar_brave_pro.py --dry-run                  # simula, no modifica nada
python ordenar_brave_pro.py                            # organiza (pide confirmación)
python ordenar_brave_pro.py --check-urls --show-stale  # informe de rotos e inactivos
python ordenar_brave_pro.py --move-stale --move-broken # los aparta en «Inactivos» y «Rotos»
python ordenar_brave_pro.py --scope all                # barra + Otros + Móvil
python ordenar_brave_pro.py --profile "Profile 1"      # otro perfil de Brave
```

| Opción | Descripción |
|---|---|
| `--dry-run` | Simula sin tocar Brave ni el historial de uso |
| `--scope bar\|all` | `bar` (por defecto) solo la barra; `all` consolida también «Otros» y «Móvil» |
| `--profile NOMBRE` | Carpeta del perfil (`Default`, `Profile 1`…). Por defecto, el último usado |
| `--check-urls` / `--timeout S` | Comprueba URLs por HTTP (timeout en segundos) |
| `--stale-days N` / `--show-stale` | Umbral de inactividad y listado |
| `--move-stale` / `--move-broken` | Mueve inactivos / rotos a su carpeta |
| `--no-restart` / `--yes` | No reabrir Brave / no pedir confirmación |
| `--config` / `--usage-file` | Rutas de `reglas.json` y `perfil_uso.json` |

> **Privacidad:** el script no envía datos a ningún servidor. La única excepción es `--check-urls`, que contacta con cada sitio de tus marcadores para ver si responde.

## Reglas personalizadas

En la primera ejecución se crea `reglas.json` junto al script con la configuración por defecto (la misma que muestra la [web](https://sort.trujillomingorance.com), en `docs/presets/default.json`). Edítalo a mano o genéralo desde el configurador.

Las palabras clave con punto (`github.com`) coinciden con el dominio y sus subdominios; el resto, con el título o la URL.

## Archivos

| Archivo | Función |
|---|---|
| `ordenar_brave_pro.py` | Script principal |
| `reglas.json` | Tu configuración (se crea sola, ignorado por git) |
| `perfil_uso.json` | Historial de uso aprendido (ignorado por git) |
| `docs/` | Web en GitHub Pages |

## Información legal

- **Licencia:** [MIT](LICENSE), © 2026 ATM Software Labs.
- **Sin garantía:** se ofrece «tal cual». Haz una copia de seguridad propia y prueba con `--dry-run`. Ver [DISCLAIMER.md](DISCLAIMER.md).
- **Marcas:** proyecto independiente, sin afiliación con Brave Software, Inc. «Brave» es marca de su titular.
- **Privacidad:** [PRIVACY.md](PRIVACY.md) · **Seguridad:** [SECURITY.md](SECURITY.md) · **Contribuir:** [CONTRIBUTING.md](CONTRIBUTING.md) · [Código de conducta](CODE_OF_CONDUCT.md) · [Cambios](CHANGELOG.md)
