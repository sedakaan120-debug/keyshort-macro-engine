import customtkinter as ctk
import keyboard
import webbrowser
import os
import json
import threading
import pystray
from PIL import Image, ImageDraw
import sys

# Tema ayarları (Siyah ve Gri)
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

DATA_FILE = "shortcuts.json"

class KeyShortApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Kaan Yıldırım Keyshort")
        self.geometry("500x400")
        self.resizable(False, False)
        
        # Pencere kapatma davranışını değiştir (Arka plana al)
        self.protocol("WM_DELETE_WINDOW", self.hide_window)

        self.shortcuts = self.load_shortcuts()
        self.tray_icon = None

        # --- ARAYÜZ (UI) ---
        self.main_frame = ctk.CTkFrame(self, fg_color="#1a1a1a") # Koyu siyah/gri
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Üst Kısım: Yeni Kısayol Ekleme
        self.entry_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.entry_frame.pack(fill="x", pady=10, padx=10)

        self.hotkey_entry = ctk.CTkEntry(self.entry_frame, placeholder_text="Kısayol (örn: ctrl+shift+alt+y)", width=180)
        self.hotkey_entry.grid(row=0, column=0, padx=5)

        self.target_entry = ctk.CTkEntry(self.entry_frame, placeholder_text="URL veya .exe Yolu", width=180)
        self.target_entry.grid(row=0, column=1, padx=5)

        self.add_btn = ctk.CTkButton(self.entry_frame, text="Ekle", width=60, fg_color="#333333", hover_color="#555555", command=self.add_shortcut)
        self.add_btn.grid(row=0, column=2, padx=5)

        # Orta Kısım: Kısayol Listesi
        self.list_frame = ctk.CTkScrollableFrame(self.main_frame, fg_color="#2b2b2b")
        self.list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.refresh_list()

        # Alt Kısım: İmza
        self.signature = ctk.CTkLabel(self.main_frame, text="Kaan Yıldırım keyshort v1", text_color="#555555", font=("Arial", 12, "bold"))
        self.signature.pack(side="bottom", anchor="e", padx=5, pady=5)

        # Klavye dinleyicisini başlat
        self.register_all_hotkeys()

    def load_shortcuts(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        return {}

    def save_shortcuts(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.shortcuts, f)

    def execute_action(self, target):
        if target.startswith("http://") or target.startswith("https://") or "www." in target:
            webbrowser.open(target)
        else:
            try:
                os.startfile(target)
            except Exception as e:
                print(f"Açılamadı: {e}")

    def register_all_hotkeys(self):
        keyboard.unhook_all()
        for hotkey, target in self.shortcuts.items():
            try:
                # Lambda ile hedefi hapsediyoruz ki doğru link açılsın
                keyboard.add_hotkey(hotkey, lambda t=target: self.execute_action(t))
            except Exception as e:
                print(f"Kısayol atanamadı ({hotkey}): {e}")

    def add_shortcut(self):
        hotkey = self.hotkey_entry.get().lower()
        target = self.target_entry.get()

        if hotkey and target:
            self.shortcuts[hotkey] = target
            self.save_shortcuts()
            self.register_all_hotkeys()
            self.hotkey_entry.delete(0, "end")
            self.target_entry.delete(0, "end")
            self.refresh_list()

    def delete_shortcut(self, hotkey):
        if hotkey in self.shortcuts:
            del self.shortcuts[hotkey]
            self.save_shortcuts()
            self.register_all_hotkeys()
            self.refresh_list()

    def refresh_list(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        for hotkey, target in self.shortcuts.items():
            row_frame = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=2)

            # 1. Silme butonunu ÖNCE sağa ekliyoruz ki uzun yazı onu dışarı itemesin
            del_btn = ctk.CTkButton(row_frame, text="Sil", width=50, fg_color="#8b0000", hover_color="#ff0000", command=lambda k=hotkey: self.delete_shortcut(k))
            del_btn.pack(side="right", padx=5)

            # 2. Dosya yolu çok uzunsa arayüzde taşmaması için kısaltıyoruz
            display_target = target if len(target) <= 35 else target[:32] + "..."
            
            # 3. Yazıyı sola ekleyip, kalan tüm boşluğu doldurmasını istiyoruz
            lbl = ctk.CTkLabel(row_frame, text=f"{hotkey}  ->  {display_target}", anchor="w")
            lbl.pack(side="left", fill="x", expand=True, padx=5)
            
    # --- ARKA PLAN (SYSTEM TRAY) İŞLEMLERİ ---
    def create_image(self):
        # Sağ alt köşe için basit bir siyah/gri ikon oluşturuyoruz
        image = Image.new('RGB', (64, 64), color=(43, 43, 43))
        draw = ImageDraw.Draw(image)
        draw.rectangle((16, 16, 48, 48), fill=(200, 200, 200))
        return image

    def show_window(self, icon, item):
        self.tray_icon.stop()
        self.deiconify() # Pencereyi tekrar göster

    def quit_app(self, icon, item):
        self.tray_icon.stop()
        keyboard.unhook_all()
        self.destroy()
        sys.exit()

    def hide_window(self):
        self.withdraw() # Pencereyi gizle
        image = self.create_image()
        menu = pystray.Menu(
            pystray.MenuItem("Arayüzü Aç", self.show_window),
            pystray.MenuItem("Çıkış", self.quit_app)
        )
        self.tray_icon = pystray.Icon("Keyshort", image, "Kaan Yıldırım Keyshort", menu)
        # Tepsiyi ayrı bir thread'de çalıştır ki ana döngü donmasın
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

if __name__ == "__main__":
    app = KeyShortApp()
    app.mainloop()