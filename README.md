# yt-dlp Launcher — Optimización técnica y operación

Proyecto: lanzador gráfico para `yt-dlp` con foco en estabilidad, actualizaciones y comportamiento silencioso en Windows.

Este repositorio contiene la versión del lanzador que usa `tkinter` (archivo principal `yt_dlp_launcher.py`).

## Objetivo técnico
- Evitar ventanas CMD al ejecutar el programa y sus procesos hijos.
- Implementar actualización automática (opcional) de `yt-dlp` desde GitHub Releases.
- Mejorar manejo de errores: capturar condiciones comunes y mostrar mensajes claros en la UI.
- Mantener la interfaz actual sin cambios funcionales.

## Requisitos

- Windows 10/11 (recomendado) o Linux/macOS para uso como script
- Python 3.8+ (recomendado)
- Archivos binarios opcionales: `yt-dlp.exe`, `ffmpeg.exe` (si usas la versión .exe)

## Instalación

1. Crear y activar un entorno virtual (recomendado):

```powershell
python -m venv .venv
.venv\Scripts\activate
```

2. Instalar dependencias:

```powershell
pip install -r requirements.txt
```

3. Coloca `yt-dlp.exe` y `ffmpeg.exe` en la misma carpeta si quieres usar los binarios incluidos.

## Ejecutar

```powershell
# Desde el script Python (modo desarrollo)
python yt_dlp_launcher.py
```

## Compilar a .exe sin consola

Usa PyInstaller con la opción `--windowed` (o `--noconsole`) para que el ejecutable no abra una consola al iniciarse.

Ejemplo recomendado:

```powershell
python -m PyInstaller --onefile --windowed --name "yt-dlp Launcher" yt_dlp_launcher.py --add-binary "yt-dlp.exe;." --add-binary "ffmpeg.exe;."
```

Notas:
- `--windowed` / `--noconsole` evita la consola de la aplicación principal.
- El código del lanzador también configura `startupinfo` y `creationflags` en las llamadas a `subprocess.Popen` para que el proceso hijo `yt-dlp` tampoco muestre ventana negra en Windows.

## Funcionalidades técnicas implementadas

- Detección automática de `yt-dlp.exe` y `ffmpeg.exe` en la carpeta del script (o en la carpeta padre si se ejecuta desde `build_final`).
- Auto-update: al iniciar, la aplicación consulta la última release de `yt-dlp` en GitHub. Si detecta una versión más reciente, pregunta al usuario y descarga el binario para reemplazar el local.
- Subprocess silencioso: `subprocess.STARTUPINFO` y `CREATE_NO_WINDOW` se usan en Windows para evitar ventanas del proceso.
- Manejo de errores más robusto en la rutina de descarga: captura excepciones, detecta líneas con "ERROR" en la salida de `yt-dlp` y muestra mensajes en la UI.
- Threading: las descargas se ejecutan en hilos separados para no bloquear la interfaz.

## Lista de archivos recomendados para el repositorio

- `yt_dlp_launcher.py` — archivo principal (obligatorio)
- `app.py` — versión alternativa con UI moderna (opcional)
- `requirements.txt` — dependencias (obligatorio)
- `INICIO_RAPIDO.txt` — guía rápida (opcional)
- `README.md` — documentación (obligatorio)
- `.gitignore` — ignorar archivos binarios y entornos (obligatorio)

Archivos prescindibles que NO deben subirse al repo:

- `dist/`, `build/` (artefactos de PyInstaller)
- carpetas de entorno virtual (`.venv/`)
- la carpeta `descargas/` (opcionalmente, en `.gitignore`)
- binarios grandes si puedes descargarlos en install steps (ej. `yt-dlp.exe`, `ffmpeg.exe`) — opcionalmente incluir hashes y enlaces en el README en lugar de los binarios.

## Dependencias

Lista de `requirements.txt` (ejemplo):

```
customtkinter>=6.4
Pillow>=9.0
yt-dlp>=2024.12.1
pyinstaller>=6.0
requests>=2.28
```

## Manejo de actualizaciones de `yt-dlp`

La comprobación usa la API de GitHub para ver la última release y compara con la versión local (si existe). Si hay una versión nueva, se ofrece descargarla y reemplazar el binario (`yt-dlp.exe`). La operación guarda una copia de seguridad si es posible.

Limitaciones y consideraciones:
- Requiere conexión a Internet para comprobar/descargar actualizaciones.
- En entornos corporativos con proxy/autenticación HTTP, la descarga puede fallar.
- Se recomienda revisar cambios de seguridad antes de actualizar automáticamente en entornos productivos.

## Créditos

- `yt-dlp` — motor de descargas y compatibilidad con YouTube: https://github.com/yt-dlp/yt-dlp
- `FFmpeg` — procesamiento de audio/video: https://ffmpeg.org
- `tkinter` — GUI estándar de Python

---

Si quieres, puedo ahora:

- Ejecutar una prueba local del script `yt_dlp_launcher.py` (necesitaré permisos de red para la comprobación de actualizaciones).
- Generar un `.exe` con PyInstaller y probar que la ventana de consola no aparece.

