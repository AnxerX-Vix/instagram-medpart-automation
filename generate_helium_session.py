import os
import sys
import json
from playwright.sync_api import sync_playwright

def generate_session():
    print("==================================================")
    print("       Instagram Session Generator via Helium     ")
    print("==================================================")
    
    # Load default dari daftar_akun.json jika tersedia
    default_username = "m.iisya"
    try:
        if os.path.exists("daftar_akun.json"):
            with open("daftar_akun.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                if data and isinstance(data, list) and len(data) > 0:
                    default_username = data[0].get("username", "m.iisya")
    except Exception:
        pass

    username = input(f"Masukkan nama akun Instagram (default: {default_username}): ").strip()
    if not username:
        username = default_username
        
    session_dir = "sessions"
    if not os.path.exists(session_dir):
        os.makedirs(session_dir)
        
    session_path = os.path.join(session_dir, f"{username}.json")
    
    user_data_dir = r"C:\Users\DELL\AppData\Local\imput\Helium\User Data"
    executable_path = r"C:\Users\DELL\AppData\Local\imput\Helium\Application\chrome.exe"
    
    print(f"\n[INFO] Menyiapkan browser Helium...")
    print(f"[INFO] File sesi akan disimpan di: {session_path}")
    print(f"[PENTING] PASTIKAN BROWSER HELIUM SUDAH DITUTUP SEPENUHNYA.")
    print("--------------------------------------------------")
    print("TOMBOL KONTROL:")
    print("Setelah browser terbuka, periksa apakah Anda sudah login di Instagram.")
    print("Jika belum login, silakan lakukan login manual terlebih dahulu.")
    print("Setelah berhasil masuk ke halaman beranda Instagram Anda,")
    print("kembali ke terminal ini lalu tekan ENTER untuk menyimpan sesi.")
    print("--------------------------------------------------")
    
    try:
        with sync_playwright() as p:
            # Membuka Chromium standar bawaan Playwright dengan data profil Helium Anda
            context = p.chromium.launch_persistent_context(
                user_data_dir=user_data_dir,
                headless=False,
                viewport={"width": 1280, "height": 800}
            )
            
            page = context.new_page()
            page.goto("https://www.instagram.com/", wait_until="domcontentloaded")
            
            # Menunggu input Enter di terminal dari pengguna
            input("\n>>> TEKAN ENTER DI SINI JIKA SUDAH BERHASIL LOGIN / SUDAH DI BERANDA INSTAGRAM <<<\n")
            
            # Menyimpan status sesi (cookies, localStorage, dll.)
            context.storage_state(path=session_path)
            print(f"[SUKSES] Sesi login berhasil disimpan ke: {session_path}")
            
            context.close()
            
    except Exception as e:
        print(f"[ERROR] Terjadi kesalahan saat menjalankan browser: {e}", file=sys.stderr)
        print("[TIPS] Pastikan browser Helium sudah terinstal dan DITUTUP sepenuhnya (tidak ada jendela Helium yang aktif).", file=sys.stderr)

if __name__ == "__main__":
    generate_session()
