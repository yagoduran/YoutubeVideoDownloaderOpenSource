#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import messagebox, scrolledtext
import subprocess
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
        
        # Obtener la carpeta actual (donde se ejecuta el programa)
        self.script_dir = Path.cwd()
        
        # Detectar ejecutables
        self.yt_dlp_path = self.script_dir / "yt-dlp.exe"
        self.ffmpeg_path = self.script_dir / "ffmpeg.exe"
        
        # Si no encuentra en la carpeta actual, buscar en la carpeta padre
        if not self.yt_dlp_path.exists() and not self.ffmpeg_path.exists():
            parent_dir = self.script_dir.parent
            self.yt_dlp_path = parent_dir / "yt-dlp.exe"
            self.ffmpeg_path = parent_dir / "ffmpeg.exe"
            self.script_dir = parent_dir
        
        # Verificar que existan los ejecutables
        if not self.yt_dlp_path.exists():
            messagebox.showerror("Error", f"yt-dlp.exe no encontrado en: {self.script_dir}\n\nAsegúrate de ejecutar el programa desde la carpeta que contiene yt-dlp.exe")
            self.root.destroy()
            return
        
        if not self.ffmpeg_path.exists():
            messagebox.showerror("Error", f"ffmpeg.exe no encontrado en: {self.script_dir}\n\nAsegúrate de ejecutar el programa desde la carpeta que contiene ffmpeg.exe")
            self.root.destroy()
            return
        
        # Variable para controlar descarga en curso
        self.downloading = False
        self.current_format = "mp4"
        self.playlist = False
        self.process = None
        
        # Crear carpeta de descargas en la raíz (no en la carpeta de ejecución)
        self.downloads_dir = self.script_dir / "descargas"
        self.downloads_dir.mkdir(exist_ok=True)
        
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
            
            # Crear proceso
            self.process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                cwd=str(self.script_dir)
            )
            
            # Leer línea por línea
            for line in self.process.stdout:
                if not self.downloading:
                    self.process.terminate()
                    break
                
                line = line.rstrip()
                if line:
                    self.log(line, level="normal")
            
            # Esperar a que termine
            returncode = self.process.wait()
            
            self.log("="*80, level="info")
            
            if returncode == 0:
                self.log("✓ Descarga completada exitosamente", level="success")
            elif self.downloading is False:
                self.log("✗ Descarga cancelada por el usuario", level="warning")
            else:
                self.log(f"✗ Error en la descarga (código: {returncode})", level="error")
        
        except Exception as e:
            self.log(f"✗ Error: {str(e)}", level="error")
        
        finally:
            self.downloading = False
            self.download_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.url_text.config(state=tk.NORMAL)
    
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
