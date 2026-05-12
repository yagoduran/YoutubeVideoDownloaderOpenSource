#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import threading
import subprocess
import sys
import os
from pathlib import Path
from datetime import datetime

import tkinter as tk
from tkinter import filedialog, messagebox

try:
    import customtkinter as ctk
except Exception:
    raise SystemExit("La dependencia 'customtkinter' no está instalada. Instálala con: pip install customtkinter")


class YTApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("yt-dlp Launcher — Modern UI")
        self.geometry("1000x700")
        self.minsize(860, 600)

        # Detect script dir robustamente (evitar depender de cwd)
        self.script_dir = Path(__file__).resolve().parent
        # Si estamos dentro de build_final, subir un nivel para usar la raíz del proyecto
        if self.script_dir.name.lower() == "build_final":
            self.root_dir = self.script_dir.parent
        else:
            self.root_dir = self.script_dir

        self.yt_dlp_path = (self.script_dir / "yt-dlp.exe")
        self.ffmpeg_path = (self.script_dir / "ffmpeg.exe")

        # Descargas -> carpeta en raíz del proyecto
        self.downloads_dir = self.root_dir / "descargas"
        self.downloads_dir.mkdir(parents=True, exist_ok=True)

        # Estado
        self.downloading = False
        self.process = None
        self.current_format = "mp4"
        self.playlist = False

        # Theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.create_ui()

    def create_ui(self):
        # Layout: sidebar + main
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        sidebar = ctk.CTkFrame(self, width=260, corner_radius=12)
        sidebar.grid(row=0, column=0, sticky="nsw", padx=16, pady=16)
        sidebar.grid_propagate(False)

        main = ctk.CTkFrame(self, corner_radius=12)
        main.grid(row=0, column=1, sticky="nsew", padx=(0,16), pady=16)

        # Sidebar content
        ctk.CTkLabel(sidebar, text="Ajustes", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(12, 6))

        # Folder selector
        self.folder_var = tk.StringVar(value=str(self.downloads_dir))
        ctk.CTkLabel(sidebar, text="Carpeta de Descargas", anchor="w").pack(fill="x", padx=12)
        folder_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        folder_frame.pack(fill="x", padx=12, pady=(6,12))
        self.folder_entry = ctk.CTkEntry(folder_frame, textvariable=self.folder_var, width=1)
        self.folder_entry.pack(side="left", expand=True, fill="x")
        ctk.CTkButton(folder_frame, text="Cambiar", width=80, command=self.select_folder).pack(side="left", padx=8)

        # Theme toggle
        self.theme_var = tk.StringVar(value="dark")
        ctk.CTkLabel(sidebar, text="Tema", anchor="w").pack(fill="x", padx=12)
        theme_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        theme_frame.pack(fill="x", padx=12, pady=(6,12))
        self.theme_switch = ctk.CTkSwitch(theme_frame, text="Modo Claro", command=self.toggle_theme)
        self.theme_switch.pack(anchor="w")

        # Executables info
        exe_label = ctk.CTkLabel(sidebar, text=f"yt-dlp: {self.yt_dlp_path.name if self.yt_dlp_path.exists() else 'no encontrado'}", anchor="w", wraplength=220)
        exe_label.pack(fill="x", padx=12, pady=(20,2))
        ff_label = ctk.CTkLabel(sidebar, text=f"ffmpeg: {self.ffmpeg_path.name if self.ffmpeg_path.exists() else 'no encontrado'}", anchor="w", wraplength=220)
        ff_label.pack(fill="x", padx=12)

        # Spacer
        ctk.CTkLabel(sidebar, text=" ").pack(expand=True)

        # Main content
        header = ctk.CTkLabel(main, text="yt-dlp Launcher", font=ctk.CTkFont(size=20, weight="bold"))
        header.pack(anchor="w", padx=18, pady=(18,6))
        desc = ctk.CTkLabel(main, text="Pega la URL y selecciona opciones. Interfaz moderna y silenciosa.")
        desc.pack(anchor="w", padx=18)

        # URL entry
        url_frame = ctk.CTkFrame(main, fg_color="transparent")
        url_frame.pack(fill="x", padx=18, pady=(12,8))
        self.url_entry = ctk.CTkEntry(url_frame, placeholder_text="Pega URL de YouTube aquí...", height=36)
        self.url_entry.pack(fill="x", side="left", expand=True)

        # Format buttons
        fmt_frame = ctk.CTkFrame(main, fg_color="transparent")
        fmt_frame.pack(fill="x", padx=18, pady=(8,12))
        ctk.CTkLabel(fmt_frame, text="Formato:").pack(anchor="w")
        btns = ctk.CTkFrame(fmt_frame, fg_color="transparent")
        btns.pack(anchor="w", pady=6)
        self.btn_mp4 = ctk.CTkButton(btns, text="Video (MP4)", command=lambda: self.select_format('mp4'))
        self.btn_mp3 = ctk.CTkButton(btns, text="Audio (MP3)", command=lambda: self.select_format('mp3'))
        self.btn_max = ctk.CTkButton(btns, text="Máx. Calidad", command=lambda: self.select_format('best'))
        self.btn_mp4.pack(side="left", padx=6)
        self.btn_mp3.pack(side="left", padx=6)
        self.btn_max.pack(side="left", padx=6)
        self.select_format('mp4')

        # Playlist checkbox
        self.playlist_var = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(main, text="Descargar playlist (si aplica)", variable=self.playlist_var).pack(anchor="w", padx=18, pady=(6,12))

        # Progress and controls
        control_frame = ctk.CTkFrame(main, fg_color="transparent")
        control_frame.pack(fill="x", padx=18, pady=(6,12))
        self.progress = ctk.CTkProgressBar(control_frame)
        self.progress.set(0)
        self.progress.pack(fill="x", pady=(0,8))
        self.status_label = ctk.CTkLabel(control_frame, text="Estado: listo", anchor="w")
        self.status_label.pack(anchor="w")

        action_frame = ctk.CTkFrame(main, fg_color="transparent")
        action_frame.pack(fill="x", padx=18, pady=(12,18))
        self.download_btn = ctk.CTkButton(action_frame, text="Descargar", fg_color="#3fb950", hover_color="#2ea043", command=self.start_download)
        self.stop_btn = ctk.CTkButton(action_frame, text="Detener", fg_color="#f85149", hover_color="#da3633", command=self.stop_download, state="disabled")
        self.download_btn.pack(side="left", padx=(0,12))
        self.stop_btn.pack(side="left")

        # Small log (optional)
        self.log_text = ctk.CTkTextbox(main, height=160)
        self.log_text.pack(fill="both", padx=18, pady=(6,18), expand=True)
        self.log_text.configure(state="disabled")

    def select_folder(self):
        folder = filedialog.askdirectory(initialdir=str(self.downloads_dir))
        if folder:
            self.folder_var.set(folder)
            self.downloads_dir = Path(folder)

    def toggle_theme(self):
        # Simple toggling
        current = ctk.get_appearance_mode()
        ctk.set_appearance_mode("light" if current == "dark" else "dark")

    def select_format(self, fmt):
        self.current_format = fmt
        # Visual feedback
        for w in (self.btn_mp4, self.btn_mp3, self.btn_max):
            w.configure(fg_color=None)
        if fmt == 'mp4':
            self.btn_mp4.configure(fg_color="#58a6ff")
        elif fmt == 'mp3':
            self.btn_mp3.configure(fg_color="#58a6ff")
        else:
            self.btn_max.configure(fg_color="#58a6ff")

    def log(self, msg):
        now = datetime.now().strftime("%H:%M:%S")
        line = f"[{now}] {msg}\n"
        self.log_text.configure(state="normal")
        self.log_text.insert("end", line)
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def build_command(self, url):
        # Determine root for executables (prefer script_dir or parent)
        script_dir = self.script_dir
        command = [str(self.yt_dlp_path if self.yt_dlp_path.exists() else 'yt-dlp'), url]
        command.extend(["--ffmpeg-location", str(script_dir)])

        output_path = str((self.downloads_dir / "%(title)s.%(ext)s"))

        if self.current_format == 'mp3':
            command.extend(["-f", "bestaudio/best", "-x", "--audio-format", "mp3", "--audio-quality", "192", "-o", output_path])
        elif self.current_format == 'best':
            command.extend(["-f", "bestvideo+bestaudio/best", "-o", output_path])
        else:
            command.extend(["-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best", "-o", output_path])

        if self.playlist_var.get():
            command.append("--yes-playlist")
        else:
            command.append("--no-playlist")

        # Use a simple progress template that prints percentage
        command.extend(["--newline"])  # ensure progress lines are flushed

        return command

    def start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showerror("Error", "Por favor ingresa una URL de YouTube")
            return

        if self.downloading:
            messagebox.showwarning("Advertencia", "Ya hay una descarga en curso")
            return

        self.download_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.status_label.configure(text="Estado: iniciando descarga...")
        self.progress.set(0)
        self.log("Iniciando descarga")

        cmd = self.build_command(url)
        thread = threading.Thread(target=self.run_download, args=(cmd,), daemon=True)
        self.downloading = True
        thread.start()

    def run_download(self, command):
        try:
            self.log(f"Ejecutando: {' '.join(command[:3])} ...")

            startupinfo = None
            creationflags = 0
            if os.name == 'nt':
                # Oculta la ventana del proceso en Windows
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                creationflags = subprocess.CREATE_NO_WINDOW

            self.process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1,
                cwd=str(self.script_dir),
                startupinfo=startupinfo,
                creationflags=creationflags
            )

            # Leer salida y buscar porcentaje
            percent_re = re.compile(r"(\d{1,3}\.\d|\d{1,3})%")
            for raw in self.process.stdout:
                if not self.downloading:
                    break
                line = raw.strip()
                if not line:
                    continue
                self.log(line)
                m = percent_re.search(line)
                if m:
                    try:
                        val = float(m.group(1)) / 100.0
                        self.progress.set(max(0.001, min(val, 1.0)))
                        self.status_label.configure(text=f"Estado: descargando — {m.group(1)}%")
                    except Exception:
                        pass

            if self.process:
                rc = self.process.wait()
            else:
                rc = -1

            if not self.downloading:
                self.log("Descarga cancelada por el usuario")
                self.status_label.configure(text="Estado: cancelado")
            elif rc == 0:
                self.log("Descarga completada")
                self.status_label.configure(text="Estado: completado")
                self.progress.set(1.0)
            else:
                self.log(f"Error en descarga (código {rc})")
                self.status_label.configure(text="Estado: error")

        except Exception as e:
            self.log(f"Error: {e}")
            self.status_label.configure(text="Estado: error")

        finally:
            self.downloading = False
            self.download_btn.configure(state="normal")
            self.stop_btn.configure(state="disabled")

    def stop_download(self):
        if self.downloading and self.process:
            try:
                self.process.terminate()
            except Exception:
                pass
        self.downloading = False
        self.status_label.configure(text="Estado: detenido")
        self.log("Solicitud de detención enviada")


def main():
    app = YTApp()
    app.mainloop()


if __name__ == '__main__':
    main()
