#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import messagebox, scrolledtext
import subprocess
import requests
import threading
import os
import sys
from pathlib import Path
from datetime import datetime


class YTDLPLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("yt-dlp Launcher Pro")
        self.root.geometry("1000x800")
        self.root.resizable(True, True)
        
        # Determinar la carpeta del script/ejecutable de forma robusta
        if getattr(sys, 'frozen', False):
            base_dir = Path(sys.executable).parent
        else:
            base_dir = Path(__file__).resolve().parent

        # Si el ejecutable está dentro de build_final, usar la carpeta padre como raíz del proyecto
        if base_dir.name.lower() == 'build_final':
            project_root = base_dir.parent
        else:
            project_root = base_dir

        self.script_dir = base_dir
        self.project_root = project_root

        # Detectar ejecutables buscando primero en la carpeta del ejecutable, luego en la raíz del proyecto
        yt_candidate = None
        ff_candidate = None
        for d in (self.script_dir, self.project_root):
            if d is None:
                continue
            if yt_candidate is None and (d / 'yt-dlp.exe').exists():
                yt_candidate = d / 'yt-dlp.exe'
            if ff_candidate is None and (d / 'ffmpeg.exe').exists():
                ff_candidate = d / 'ffmpeg.exe'
        self.yt_dlp_path = yt_candidate or (self.project_root / 'yt-dlp.exe')
        self.ffmpeg_path = ff_candidate or (self.project_root / 'ffmpeg.exe')
        
        # Verificar que existan los ejecutables
        if not self.yt_dlp_path.exists():
            messagebox.showerror("Error", f"yt-dlp.exe no encontrado en: {self.script_dir}\n\nAsegúrate de ejecutar el programa desde la carpeta que contiene yt-dlp.exe")
            self.root.destroy()
            return
        
        if not self.ffmpeg_path.exists():
            messagebox.showerror("Error", f"ffmpeg.exe no encontrado en: {self.script_dir}\n\nAsegúrate de ejecutar el programa desde la carpeta que contiene ffmpeg.exe")
            self.root.destroy()
            return
        
        # Intentar actualizar yt-dlp si hay una versión más reciente
        try:
            self.check_and_update_yt_dlp()
        except Exception:
            # No bloquear la app si falla la comprobación de actualización
            pass

        # Variable para controlar descarga en curso
        self.downloading = False
        self.current_format = "mp4"
        self.playlist = False
        self.process = None
        
        # Crear carpeta de descargas en la raíz del proyecto (si existe build_final, será la carpeta padre)
        self.downloads_dir = self.project_root / "descargas"
        self.downloads_dir.mkdir(parents=True, exist_ok=True)
        
        # Colores profesionales
        self.bg_dark = "#0d1117"
        self.bg_darker = "#010409"
        self.fg_light = "#c9d1d9"
        self.accent_primary = "#58a6ff"
        self.accent_secondary = "#79c0ff"
        self.accent_success = "#3fb950"
        self.accent_warning = "#d29922"
        self.accent_danger = "#f85149"
        self.accent_muted = "#6e7681"
        self.bg_input = "#0d1117"
        self.border_color = "#30363d"
        
        self.root.configure(bg=self.bg_dark)
        
        # Crear interfaz
        self.create_widgets()
        
        # Mostrar información de rutas detectadas
        self.log(f"✓ yt-dlp detectado: {self.yt_dlp_path.name}", level="success")
        self.log(f"✓ ffmpeg detectado: {self.ffmpeg_path.name}", level="success")
        self.log(f"✓ Carpeta de descargas: descargas/", level="success")
        self.log("="*80, level="info")
    
    def create_widgets(self):
        """Crear todos los widgets de la interfaz"""
        
        # Marco principal con scrollbar si es necesario
        main_frame = tk.Frame(self.root, bg=self.bg_dark)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # ===== TÍTULO =====
        title_frame = tk.Frame(main_frame, bg=self.bg_dark)
        title_frame.pack(fill=tk.X, pady=(0, 15))
        
        title = tk.Label(title_frame, text="▶ yt-dlp Launcher Pro", 
                        font=("Segoe UI", 18, "bold"),
                        bg=self.bg_dark, fg=self.accent_primary)
        title.pack(anchor="w")
        
        subtitle = tk.Label(title_frame, text="Descargador de videos de YouTube con interfaz gráfica",
                           font=("Segoe UI", 9),
                           bg=self.bg_dark, fg=self.accent_muted)
        subtitle.pack(anchor="w", pady=(5, 0))
        
        # ===== SECCIÓN URL =====
        url_section = tk.LabelFrame(main_frame, text="🔗 URL de Video/Playlist", 
                                   font=("Segoe UI", 11, "bold"),
                                   bg=self.bg_dark, fg=self.accent_primary,
                                   borderwidth=2, relief=tk.FLAT, padx=12, pady=12)
        url_section.pack(fill=tk.X, pady=(0, 15))
        
        self.url_text = tk.Text(url_section, height=3, wrap=tk.WORD,
                               font=("Consolas", 11),
                               bg=self.bg_input, fg=self.fg_light,
                               insertbackground=self.accent_secondary,
                               relief=tk.FLAT, padx=10, pady=8,
                               borderwidth=1, highlightthickness=0)
        self.url_text.pack(fill=tk.BOTH, expand=True)
        self.url_text.focus()
        
        hint = tk.Label(url_section, text="💡 Pega una URL de YouTube (video o playlist)",
                       font=("Segoe UI", 8),
                       bg=self.bg_dark, fg=self.accent_muted)
        hint.pack(anchor="w", pady=(8, 0))
        
        # ===== SECCIÓN OPCIONES =====
        options_section = tk.LabelFrame(main_frame, text="📥 Opciones de Descarga",
                                       font=("Segoe UI", 11, "bold"),
                                       bg=self.bg_dark, fg=self.accent_primary,
                                       borderwidth=2, relief=tk.FLAT, padx=12, pady=12)
        options_section.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Botones de formato
        format_label = tk.Label(options_section, text="Formato de Descarga:",
                              font=("Segoe UI", 10, "bold"),
                              bg=self.bg_dark, fg=self.fg_light)
        format_label.pack(anchor="w", pady=(0, 8))
        
        # Grid de botones formato
        format_frame = tk.Frame(options_section, bg=self.bg_dark)
        format_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.format_buttons = {}
        formats = [
            ("🎬 Mejor Calidad\n(MP4)", "mp4"),
            ("🎵 Solo Audio\n(MP3)", "mp3"),
            ("📱 1080p\n(MP4)", "1080p"),
            ("📺 720p\n(MP4)", "720p"),
            ("📹 480p\n(MP4)", "480p"),
        ]
        
        for label, format_key in formats:
            btn = tk.Button(format_frame, text=label,
                           font=("Segoe UI", 9, "bold"),
                           bg=self.bg_input, fg=self.fg_light,
                           activebackground=self.accent_secondary,
                           activeforeground=self.bg_dark,
                           relief=tk.FLAT, padx=12, pady=10,
                           borderwidth=1, highlightthickness=0,
                           command=lambda k=format_key: self.select_format(k))
            btn.pack(side=tk.LEFT, padx=5)
            self.format_buttons[format_key] = btn
        
        self.select_format("mp4")
        
        # Opciones adicionales
        options_checkbox_frame = tk.Frame(options_section, bg=self.bg_dark)
        options_checkbox_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.playlist_var = tk.BooleanVar(value=False)
        playlist_check = tk.Checkbutton(options_checkbox_frame,
                                       text="📂 Descargar como Playlist (si es aplicable)",
                                       variable=self.playlist_var,
                                       font=("Segoe UI", 9),
                                       bg=self.bg_dark, fg=self.fg_light,
                                       activebackground=self.bg_dark,
                                       activeforeground=self.accent_secondary,
                                       selectcolor=self.bg_input,
                                       highlightthickness=0)
        playlist_check.pack(anchor="w")
        
        # Botones de control
        control_frame = tk.Frame(options_section, bg=self.bg_dark)
        control_frame.pack(fill=tk.X)
        
        self.download_btn = tk.Button(control_frame, text="▶  DESCARGAR",
                                      font=("Segoe UI", 11, "bold"),
                                      bg=self.accent_success, fg="white",
                                      activebackground="#2ea043",
                                      activeforeground="white",
                                      relief=tk.FLAT, padx=20, pady=12,
                                      borderwidth=0, highlightthickness=0,
                                      command=self.start_download,
                                      cursor="hand2")
        self.download_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_btn = tk.Button(control_frame, text="⏹  DETENER",
                                 font=("Segoe UI", 10, "bold"),
                                 bg=self.accent_danger, fg="white",
                                 activebackground="#da3633",
                                 activeforeground="white",
                                 relief=tk.FLAT, padx=15, pady=12,
                                 borderwidth=0, highlightthickness=0,
                                 command=self.stop_download,
                                 cursor="hand2",
                                 state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT)
        
        # ===== SECCIÓN LOG =====
        log_section = tk.LabelFrame(main_frame, text="📋 Registro de Descarga",
                                   font=("Segoe UI", 11, "bold"),
                                   bg=self.bg_dark, fg=self.accent_primary,
                                   borderwidth=2, relief=tk.FLAT, padx=12, pady=12)
        log_section.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_section, height=12, wrap=tk.WORD,
                                                 font=("Consolas", 9),
                                                 bg=self.bg_input, fg=self.fg_light,
                                                 relief=tk.FLAT, padx=8, pady=8,
                                                 borderwidth=0, highlightthickness=0)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Configurar tags para colores en el log
        self.log_text.tag_config("info", foreground=self.accent_primary)
        self.log_text.tag_config("success", foreground=self.accent_success)
        self.log_text.tag_config("error", foreground=self.accent_danger)
        self.log_text.tag_config("warning", foreground=self.accent_warning)
        
        # Deshabilitar edición del log
        self.log_text.config(state=tk.DISABLED)
    
    def select_format(self, format_key):
        """Seleccionar formato y actualizar estado visual de botones"""
        self.current_format = format_key
        
        # Actualizar estilos de botones
        for key, btn in self.format_buttons.items():
            if key == format_key:
                btn.config(bg=self.accent_primary, fg=self.bg_dark)
            else:
                btn.config(bg=self.bg_input, fg=self.fg_light)
    
    def log(self, message, level="normal"):
        """Añadir mensaje al log"""
        self.log_text.config(state=tk.NORMAL)
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        full_message = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, full_message, level)
        self.log_text.see(tk.END)
        
        self.log_text.config(state=tk.DISABLED)
        self.root.update()
    
    def get_download_command(self):
        """Construir el comando de yt-dlp según las opciones seleccionadas"""
        url = self.url_text.get("1.0", tk.END).strip()
        
        if not url:
            messagebox.showerror("Error", "Por favor, ingresa una URL de YouTube")
            return None
        
        # Comando base
        command = [str(self.yt_dlp_path), url]
        
        # Agregar ubicación de ffmpeg
        command.extend(["--ffmpeg-location", str(self.script_dir)])
        
        # Seleccionar formato
        output_path = str(self.downloads_dir / "%(title)s.%(ext)s")
        
        if self.current_format == "mp4":
            command.extend(["-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"])
            command.extend(["-o", output_path])
        
        elif self.current_format == "mp3":
            command.extend(["-f", "bestaudio/best"])
            command.extend(["-x", "--audio-format", "mp3", "--audio-quality", "192"])
            command.extend(["-o", output_path])
        
        elif self.current_format == "1080p":
            command.extend(["-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]"])
            command.extend(["-o", output_path])
        
        elif self.current_format == "720p":
            command.extend(["-f", "bestvideo[height<=720]+bestaudio/best[height<=720]"])
            command.extend(["-o", output_path])
        
        elif self.current_format == "480p":
            command.extend(["-f", "bestvideo[height<=480]+bestaudio/best[height<=480]"])
            command.extend(["-o", output_path])
        
        # Playlist
        if self.playlist_var.get():
            command.append("--yes-playlist")
        else:
            command.append("--no-playlist")
        
        # Opciones adicionales
        command.extend(["--progress-template", "%(progress)s"])
        
        return command
    
    def start_download(self):
        """Iniciar descarga en un hilo separado"""
        command = self.get_download_command()
        
        if command is None:
            return
        
        if self.downloading:
            messagebox.showwarning("Advertencia", "Ya hay una descarga en curso")
            return
        
        self.downloading = True
        self.download_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.url_text.config(state=tk.DISABLED)
        
        self.log("▶ Iniciando descarga...", level="info")
        
        # Crear e iniciar hilo
        thread = threading.Thread(target=self.run_download, args=(command,), daemon=True)
        thread.start()
    
    def run_download(self, command):
        """Ejecutar el comando de yt-dlp en un proceso separado"""
        try:
            self.log(f"Ejecutando: {' '.join(command[:3])} ...", level="info")
            self.log("="*80, level="info")
            
            # Crear proceso y ocultar consola en Windows
            startupinfo = None
            creationflags = 0
            if os.name == 'nt':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                try:
                    creationflags = subprocess.CREATE_NO_WINDOW
                except Exception:
                    creationflags = 0

            self.process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                cwd=str(self.script_dir),
                startupinfo=startupinfo,
                creationflags=creationflags
            )
            
            # Leer línea por línea
            for line in self.process.stdout:
                if not self.downloading:
                    self.process.terminate()
                    break
                
                line = line.rstrip()
                if line:
                    self.log(line, level="normal")
            
            # Leer línea por línea y manejar errores conocidos
            for line in self.process.stdout:
                if not self.downloading:
                    try:
                        self.process.terminate()
                    except Exception:
                        pass
                    break
                line = line.rstrip()
                if line:
                    self.log(line, level="normal")
                    # Detectar mensajes de error comunes y reportarlos
                    if "ERROR:" in line or "error" in line.lower():
                        # Mostrar aviso al usuario (no bloquear loop)
                        self.log("Se detectó un posible error en la descarga.", level="warning")

            # Esperar a que termine
            try:
                returncode = self.process.wait()
            except Exception:
                returncode = -1

            self.log("="*80, level="info")

            if returncode == 0 and self.downloading:
                self.log("✓ Descarga completada exitosamente", level="success")
            elif self.downloading is False:
                self.log("✗ Descarga cancelada por el usuario", level="warning")
            else:
                self.log(f"✗ Error en la descarga (código: {returncode})", level="error")
        
        except Exception as e:
            # Capturar y mostrar errores en la interfaz
            self.log(f"✗ Error: {str(e)}", level="error")
            messagebox.showerror("Error", f"Ocurrió un error durante la descarga:\n{str(e)}")
        
        finally:
            self.downloading = False
            self.download_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.url_text.config(state=tk.NORMAL)

    def check_and_update_yt_dlp(self):
        """Comprueba la versión más reciente de yt-dlp y ofrece actualizarla.

        Busca la versión en GitHub Releases y compara con la versión local (si existe).
        Si hay una versión más reciente, descarga el binario `yt-dlp.exe` y lo reemplaza.
        """
        try:
            # Obtener versión remota via GitHub API
            api_url = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
            resp = requests.get(api_url, timeout=8)
            if resp.status_code != 200:
                return False
            data = resp.json()
            latest_tag = data.get('tag_name') or data.get('name')

            # Obtener versión local
            local_version = None
            if self.yt_dlp_path.exists():
                try:
                    out = subprocess.run([str(self.yt_dlp_path), "--version"], capture_output=True, text=True, timeout=5)
                    if out.returncode == 0:
                        local_version = out.stdout.strip()
                except Exception:
                    local_version = None

            # Si no hay local, proceder a descargar automáticamente
            if local_version is None or (latest_tag and local_version != latest_tag):
                # Preguntar al usuario antes de reemplazar
                ask = messagebox.askyesno("Actualizar yt-dlp", f"Se ha detectado una nueva versión de yt-dlp ({latest_tag}).\n¿Deseas descargarla y actualizar? (recomendado)")
                if not ask:
                    return False

                # Descargar binario desde enlace conocido
                download_url = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
                tmp_path = self.script_dir / "yt-dlp.new.exe"
                with requests.get(download_url, stream=True, timeout=60) as r:
                    r.raise_for_status()
                    with open(tmp_path, 'wb') as f:
                        for chunk in r.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)

                # Reemplazar el binario existente
                try:
                    if self.yt_dlp_path.exists():
                        backup = self.script_dir / f"yt-dlp.backup.{local_version or 'old'}.exe"
                        try:
                            self.yt_dlp_path.replace(backup)
                        except Exception:
                            # fallback remove
                            try:
                                self.yt_dlp_path.unlink()
                            except Exception:
                                pass
                    tmp_path.replace(self.yt_dlp_path)
                    messagebox.showinfo("Actualización completada", "yt-dlp se ha actualizado correctamente.")
                    return True
                except Exception as e:
                    # Intentar limpieza
                    try:
                        if tmp_path.exists():
                            tmp_path.unlink()
                    except Exception:
                        pass
                    messagebox.showwarning("Actualización fallida", f"No se pudo actualizar yt-dlp:\n{e}")
                    return False

        except Exception:
            return False
    
    def stop_download(self):
        """Detener la descarga en curso"""
        if self.downloading:
            self.downloading = False
            if self.process:
                self.process.terminate()
            self.log("⏹ Deteniendo descarga...", level="warning")


def main():
    root = tk.Tk()
    
    # Icono (opcional)
    try:
        root.iconbitmap(default='')
    except:
        pass
    
    app = YTDLPLauncher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
