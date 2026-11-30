# Brave Bookmark Organizer

Organizador local y open-source de marcadores de Brave desarrollado por ATM Software Labs.

## Descripción general y enfoque local/privado

Brave Bookmark Organizer es una herramienta diseñada para organizar y mejorar la gestión de marcadores en el navegador Brave. Se enfoca en proporcionar una solución local y privada, sin recopilar ni compartir datos personales. La herramienta permite a los usuarios clasificar y ordenar sus marcadores de manera eficiente, mejorando la navegación y la productividad.

## Características principales

- **Carpetas y subcarpetas por temática ordenadas por uso real**: Agrupa marcadores en carpetas y subcarpetas basadas en temáticas predefinidas y las ordena de mayor a menor uso real.
- **Cálculo de inactividad por última visita registrada en Brave**: Mide los días sin acceso respecto a la última actividad registrada en Brave, permitiendo identificar marcadores que no se utilizan frecuentemente.
- **Comprobación HTTP opcional con --check-urls**: Detecta enlaces rotos o caídos utilizando la opción `--check-urls`, asegurando que los marcadores apuntan a URLs válidas.
- **Web configuradora en [sort.trujillomingorance.com](https://sort.trujillomingorance.com)**: Proporciona una interfaz web para configurar y personalizar las reglas de organización de marcadores.

## Requisitos y preparación en local

Para utilizar Brave Bookmark Organizer, asegúrate de tener instalado:

- Python 3.8 o superior
- Brave Browser

## Uso y ejemplos de comandos

### Ejemplo básico

```
python ordenar_brave_pro.py
```

### Ejemplo con simulación (dry-run)

```
python ordenar_brave_pro.py --dry-run
```

### Ejemplo con comprobación de URLs

```
python ordenar_brave_pro.py --check-urls
```

## Funcionamiento interno y estructura del proyecto

### Archivos principales

- **ordenar_brave_pro.py**: Script principal que realiza la organización de marcadores.
- **README.md**: Documentación del proyecto.
- **config.json**: Archivo de configuración por defecto.
- **usage.json**: Archivo que registra el historial de uso de los marcadores.

### Persistencia local

La herramienta utiliza archivos JSON para almacenar la configuración y el historial de uso, garantizando que los datos se conserven entre ejecuciones.

### Uso seguro

La herramienta se enfoca en la privacidad y la seguridad, evitando el envío de datos personales o sensibles a servidores externos.

## Web / GitHub Pages

La configuración y personalización de Brave Bookmark Organizer se pueden gestionar a través de la web en [sort.trujillomingorance.com](https://sort.trujillomingorance.com).

## Licencia MIT

Este proyecto está licenciado bajo la Licencia MIT. Para más detalles, consulta el archivo [LICENSE](LICENSE).

Organizador local y open-source de marcadores de Brave desarrollado por ATM Software Labs.

## Funcionalidades

- **Carpetas y subcarpetas**: Agrupa marcadores por temática y los ordena de mayor a menor uso real.
- **Inactividad por último acceso**: Mide los días sin acceso respecto a la última actividad registrada en Brave.
- **Comprobación HTTP opcional**: Detecta enlaces rotos o caídos utilizando la opción `--check-urls`.
- **Web configuradora**: Disponible en [sort.trujillomingorance.com](https://sort.trujillomingorance.com).

## Uso rápido

