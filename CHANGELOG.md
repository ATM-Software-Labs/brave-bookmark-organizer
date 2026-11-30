# Registro de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

## [2.0.0] - 2026-11-30

### Añadido
- Soporte para macOS y Linux; opciones `--scope`, `--profile`, `--yes` y `--version`.
- Confirmación antes de cerrar Brave y escritura atómica del archivo de marcadores.
- Documentación legal: `LICENSE`, `DISCLAIMER.md`, `PRIVACY.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`.
- Nueva web (modo claro/oscuro) con páginas de privacidad y aviso legal; reglas por defecto compartidas en `docs/presets/default.json`.

### Cambiado
- Por defecto solo se reorganiza la barra de marcadores (`--scope bar`).
- Clasificación por dominio (evita falsos positivos); `reddit_a_home` desactivado por defecto.
- Reglas por defecto sin datos personales.

### Corregido
- Los marcadores excluidos o internos (`brave://`) ya no se eliminan.
- Fechas e identificadores de las carpetas creadas; duplicados al consolidar «Otros».
- Compatibilidad real con Python 3.8.
