# yt-dlp Launcher — Modern GUI

Interfaz moderna para `yt-dlp` basada en `customtkinter` (Windows/macOS-like).

Características principales:
- Interfaz moderna con sidebar y ajustes
- Selector de carpeta de descargas
- Opción audio (MP3) o video (MP4 / máxima calidad)
- Barra de progreso dinámica y estado
- Descargas en segundo plano (threading)
- Evita mostrar la consola de `yt-dlp` en Windows

Instalación rápida (entorno virtual recomendado):

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

Ejecutar en modo desarrollo:

```bash
python app.py
```

Compilar a .exe con PyInstaller (Windows):

```powershell
python -m PyInstaller --onefile --windowed --name "yt-dlp Launcher" app.py --add-binary "yt-dlp.exe;." --add-binary "ffmpeg.exe;."
```

Notas:
- El programa busca `yt-dlp.exe` y `ffmpeg.exe` en la misma carpeta que el ejecutable. Si lo colocas en `build_final`, el programa guardará las descargas en la carpeta raíz del proyecto `descargas/`.
- Para ocultar la consola del proceso de `yt-dlp`, el programa usa opciones de `subprocess` (Windows) y debe compilarse con `--windowed`/`--noconsole` en PyInstaller.
# yt-dlp Launcher - Guía de Uso

## Descripción
Lanzador gráfico profesional para **yt-dlp** con interfaz moderna en modo oscuro. Permite descargar videos de YouTube de forma sencilla sin usar línea de comandos.

## Requisitos Previos
- **Opción Recomendada (Ejecutable)**: No requiere nada, es un .exe independiente
- **Opción Script Python**: Python 3.6+ instalado en Windows
- **Archivos necesarios**: yt-dlp.exe y ffmpeg.exe en la misma carpeta (ya incluidos)

## Archivos Incluidos
- `yt_dlp_launcher.py` - Programa principal en Python (ejecutor)
- `Ejecutar_Launcher.bat` - Acceso directo para ejecutar el script Python
- `Ejecutar_EXE.bat` - Acceso directo para ejecutar el .exe compilado (Recomendado)
- `dist/` - Carpeta con el ejecutable compilado
  - `yt-dlp Launcher.exe` - Programa compilado (no requiere Python)
  - `yt-dlp.exe` - Herramienta de descarga
  - `ffmpeg.exe` y `ffprobe.exe` - Procesamiento de video/audio
  - `Ejecutar.bat` - Ejecutor alternativo dentro de dist/
- `README.md` - Este archivo

## Cómo Usar

### Opción 1: Ejecutable Compilado (Recomendado) ⭐
1. Abre el archivo `Ejecutar_EXE.bat` con doble clic
2. O entra a la carpeta `dist/` y abre `yt-dlp Launcher.exe` directamente
3. **No necesitas Python instalado**

### Opción 2: Script Python
1. Abre el archivo `Ejecutar_Launcher.bat` con doble clic
2. Se abrirá la ventana de la aplicación automáticamente
3. Requiere Python 3.6+ instalado

### Opción 3: Línea de comandos
```bash
python yt_dlp_launcher.py
```

## Características

### Interfaz
- **Campo de URL**: Pega aquí el enlace de YouTube que quieres descargar
- **Selector de Formato**: Elige entre:
  - **Mejor Video (MP4)**: Máxima calidad en formato MP4
  - **Solo Audio (MP3)**: Extrae solo el audio en MP3 a 192 kbps
  - **Calidad 1080p**: Video en 1080p máximo
- **Checkbox de Playlist**: Marca para descargar playlists completas
- **Botón DESCARGAR**: Inicia la descarga
- **Botón DETENER**: Cancela una descarga en curso
- **Log de Descarga**: Muestra el progreso en tiempo real

### Tema
- Interfaz oscura moderna y profesional
- Colores contrastados para fácil lectura
- Código de colores en el log:
  - 🔵 Azul: Información
  - 🟢 Verde: Éxito
  - 🔴 Rojo: Errores
  - 🟠 Naranja: Advertencias

## Funcionalidad Técnica

### Detección Automática
El programa detecta automáticamente:
- `yt-dlp.exe` en la carpeta actual
- `ffmpeg.exe` para procesamiento de audio/video

### Ejecución Sin Bloqueo
- Usa **threading** (hilos) para no congelar la interfaz
- Puedes escribir URLs nuevas mientras se descarga
- Muestra el progreso en tiempo real en el log

### Comandos yt-dlp Utilizados
El programa utiliza estos parámetros automáticamente:
- `--ffmpeg-location .` - Usa ffmpeg de la carpeta actual
- `--yes-playlist` / `--no-playlist` - Control de playlists
- Selección de formato según tu elección
- Convención de nombres: `%(title)s.%(ext)s`

## Ejemplos de Uso

### Descargar un video en mejor calidad MP4
1. Copia la URL del video de YouTube
2. Pégala en el campo "URL de YouTube"
3. Selecciona "Mejor Video (MP4)"
4. Deja desmarcado "Descargar como Playlist"
5. Haz clic en "DESCARGAR"

### Extraer audio como MP3
1. Pega la URL del video
2. Selecciona "Solo Audio (MP3)"
3. Haz clic en "DESCARGAR"
4. Se guardará como MP3 con el título del video

### Descargar una playlist completa
1. Pega el enlace de la playlist
2. Marca "Descargar como Playlist"
3. Selecciona el formato que prefieras
4. Haz clic en "DESCARGAR"

## Carpeta de Descargas
Por defecto, los archivos se guardan en la misma carpeta donde se ejecuta el programa (`c:\Youtube\`).

## Solución de Problemas

### "yt-dlp.exe no encontrado"
- Asegúrate de que `yt-dlp.exe` está en la misma carpeta que el script Python
- Verifica que el archivo no está descargado como ZIP (debe extraerse)

### "ffmpeg.exe no encontrado"
- Descarga ffmpeg desde: https://ffmpeg.org/download.html
- Extrae el contenido en la misma carpeta de este launcher

### La descarga va lenta
- Depende de tu conexión a Internet y la calidad del video
- Los videos 4K o muy largos tardarán más

### Error de reproducción del video descargado
- Asegúrate de tener un reproductor de video actualizado
- Para MP4 necesitas un reproductor compatible (VLC, Windows Media Player, etc.)

## Notas Técnicas

- Lenguaje: Python 3
- GUI: tkinter (incluido con Python)
- Subprocess: Para ejecutar yt-dlp
- Threading: Para no bloquear la interfaz
- Codificación: UTF-8 para caracteres especiales

## Licencia y Créditos
- **yt-dlp**: https://github.com/yt-dlp/yt-dlp
- **FFmpeg**: https://ffmpeg.org
- **tkinter**: Parte de Python Standard Library

---
**¿Preguntas o problemas?** Asegúrate de que Python está instalado correctamente en tu sistema.
