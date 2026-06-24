import os
import sys
from playwright.sync_api import sync_playwright

def generate_session():
    print("==================================================")
    print("       Instagram Session Generator (Playwright)   ")
    print("==================================================")
    
    # Load default from daftar_akun.json if available
    default_username = "xenonthea"
    try:
        import json
        if os.path.exists("daftar_akun.json"):
            with open("daftar_akun.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                if data and isinstance(data, list) and len(data) > 0:
                    default_username = data[0].get("username", "xenonthea")
    except Exception:
        pass

    username = input(f"Masukkan nama akun Instagram (default: {default_username}): ").strip()
    if not username:
        username = default_username
        
    session_dir = "sessions"
    if not os.path.exists(session_dir):
        os.makedirs(session_dir)
        
    session_path = os.path.join(session_dir, f"{username}.json")
    
    print(f"\n[INFO] Menyiapkan browser Google Chrome asli...")
    print(f"[INFO] File sesi akan disimpan di: {session_path}")
    print("[INFO] Instagram akan terbuka otomatis. Silakan lakukan login secara manual.")
    print("[INFO] Jika ada verifikasi 2FA atau email, selesaikan di browser.")
    print("--------------------------------------------------")
    print("TOMBOL KONTROL:")
    print("Setelah berhasil masuk ke halaman beranda/feed Instagram Anda,")
    print("kembali ke terminal ini lalu tekan ENTER untuk menyimpan sesi.")
    print("--------------------------------------------------")
    
    try:
        with sync_playwright() as p:
            # Membuka Chrome asli secara headed (headed=True)
            browser = p.chromium.launch(
                channel="chrome",
                headless=False
            )
            
            # Membuat context baru
            context = browser.new_context(
                viewport={"width": 1280, "height": 800}
            )
            
            page = context.new_page()
            page.goto("https://www.instagram.com/", wait_until="domcontentloaded")
            
            # Menunggu input Enter di terminal dari pengguna
            input("\n>>> TEKAN ENTER DI SINI JIKA SUDAH BERHASIL LOGIN DI BROWSER <<<\n")
            
            # Menyimpan status sesi (cookies, localStorage, dll.)
            context.storage_state(path=session_path)
            print(f"[SUKSES] Sesi login berhasil disimpan ke: {session_path}")
            
            browser.close()
            
    except Exception as e:
        print(f"[ERROR] Terjadi kesalahan saat menjalankan browser: {e}", file=sys.stderr)
        print("[TIPS] Pastikan Google Chrome resmi sudah terinstal di komputer Anda.", file=sys.stderr)

if __name__ == "__main__":
    generate_session()
