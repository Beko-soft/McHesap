import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys
import shutil
import winshell
from win32com.client import Dispatch

class McInstaller:
    def __init__(self, root):
        self.root = root
        self.root.title("McHesap Kurulum Sihirbazı")
        self.root.geometry("500x400")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e1e")

        # Minecraft theme colors
        self.bg_color = "#1e1e1e"
        self.text_color = "#ffffff"
        self.accent_color = "#5ba339" # Grass green

        self.setup_ui()

    def setup_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg="#3c3c3c", height=80)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="McHESAP KURULUMU", font=("Arial", 18, "bold"), 
                 bg="#3c3c3c", fg=self.text_color).pack(pady=20)

        # Content
        content_frame = tk.Frame(self.root, bg=self.bg_color)
        content_frame.pack(fill="both", expand=True, padx=30, pady=20)

        tk.Label(content_frame, text="Bu sihirbaz McHesap uygulamasını bilgisayarınıza kuracaktır.", 
                 wraplength=440, justify="left", bg=self.bg_color, fg=self.text_color, font=("Arial", 10)).pack(anchor="w", pady=10)

        self.install_dir = os.path.join(os.environ.get("LOCALAPPDATA", "C:\\"), "McHesap")
        tk.Label(content_frame, text=f"Kurulum Dizini: {self.install_dir}", 
                 bg=self.bg_color, fg="#aaaaaa", font=("Arial", 9)).pack(anchor="w", pady=5)

        # Progress
        self.prog_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Yüklemeye hazır...")
        
        self.progress = ttk.Progressbar(content_frame, variable=self.prog_var, maximum=100)
        self.progress.pack(fill="x", pady=20)
        
        tk.Label(content_frame, textvariable=self.status_var, bg=self.bg_color, fg=self.text_color).pack()

        # Footer
        footer_frame = tk.Frame(self.root, bg="#3c3c3c", height=60)
        footer_frame.pack(fill="x", side="bottom")

        self.install_btn = tk.Button(footer_frame, text="KUR", font=("Arial", 10, "bold"), 
                                    bg=self.accent_color, fg="white", width=12, command=self.start_install)
        self.install_btn.pack(side="right", padx=10, pady=10)

        tk.Button(footer_frame, text="İleride", font=("Arial", 10), 
                  bg="#7e7e7e", fg="white", width=10, command=self.root.quit).pack(side="right", padx=10, pady=10)

    def start_install(self):
        self.install_btn.config(state="disabled")
        self.prog_var.set(10)
        self.status_var.set("Klasörler oluşturuluyor...")
        self.root.after(500, self.step1)

    def step1(self):
        try:
            if not os.path.exists(self.install_dir):
                os.makedirs(self.install_dir)
            self.prog_var.set(30)
            self.status_var.set("Dosyalar kopyalanıyor...")
            self.root.after(500, self.step2)
        except Exception as e:
            messagebox.showerror("Hata", f"Dizin oluşturulamadı: {e}")

    def step2(self):
        # In a real scenario, we copy the exe from the bundle
        # For this logic, let's assume we are copying everything in current dir
        files_to_copy = ["McHesap.exe", "mchesapicon.ico", "Minecraft.ttf", "mchesapicon.png"]
        
        try:
            # Note: This installer itself would be bundled with these files
            base_path = getattr(sys, '_MEIPASS', os.path.abspath("."))
            for f in files_to_copy:
                src = os.path.join(base_path, f)
                if os.path.exists(src):
                    shutil.copy2(src, self.install_dir)
            
            self.prog_var.set(70)
            self.status_var.set("Kısayollar oluşturuluyor...")
            self.root.after(500, self.step3)
        except Exception as e:
            messagebox.showerror("Hata", f"Dosyalar kopyalanamadı: {e}")

    def step3(self):
        try:
            exe_path = os.path.join(self.install_dir, "McHesap.exe")
            icon_path = os.path.join(self.install_dir, "mchesapicon.ico")
            
            # Desktop Shortcut
            desktop = winshell.desktop()
            path = os.path.join(desktop, "McHesap.lnk")
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(path)
            shortcut.Targetpath = exe_path
            shortcut.WorkingDirectory = self.install_dir
            shortcut.IconLocation = icon_path
            shortcut.save()
            
            self.prog_var.set(100)
            self.status_var.set("Kurulum Tamamlandı!")
            messagebox.showinfo("Başarılı", "McHesap başarıyla kuruldu! Masaüstündeki kısayolu kullanabilirsiniz.")
            self.root.quit()
        except Exception as e:
            messagebox.showerror("Kısayol Hatası", f"Kısayol oluşturulamadı: {e}")
            self.root.quit()

if __name__ == "__main__":
    if os.name != 'nt':
        print("Bu yükleyici sadece Windows içindir.")
        # Minimal mock for demo
        root = tk.Tk()
        tk.Label(root, text="Sadece Windows'ta çalışır").pack()
        root.mainloop()
    else:
        root = tk.Tk()
        McInstaller(root)
        root.mainloop()
