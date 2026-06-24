import os
import sys
import json
import random
import time
import re
from playwright.sync_api import sync_playwright

def load_json(filepath):
    """Membaca file JSON dan mengembalikan datanya."""
    if not os.path.exists(filepath):
        print(f"[ERROR] File {filepath} tidak ditemukan!", file=sys.stderr)
        return None
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"[ERROR] Gagal membaca {filepath}: {e}", file=sys.stderr)
        return None

def process_bot():
    print("==================================================")
    print("        Instagram Media Partner Bot (Playwright)  ")
    print("==================================================")
    
    # Load konfigurasi akun
    daftar_akun = load_json("daftar_akun.json")
    if not daftar_akun:
        print("[ERROR] Konfigurasi daftar_akun.json tidak valid atau tidak ditemukan. Keluar.", file=sys.stderr)
        sys.exit(1)

    print("\nPilih Mode Target:")
    print("1. Gunakan daftar dari file target_medpart.json")
    print("2. Masukkan target baru secara manual (interaktif)")
    pilihan = input("Masukkan pilihan (1/2, default: 1): ").strip()

    if pilihan == "2":
        targets = []
        while True:
            nama_medpart = input("\nMasukkan nama Media Partner (atau ketik 'selesai' untuk mulai menjalankan): ").strip()
            if not nama_medpart or nama_medpart.lower() == 'selesai':
                if not targets:
                    print("[INFO] Tidak ada target yang dimasukkan. Keluar.", file=sys.stderr)
                    sys.exit(0)
                break
            
            instagram_targets = []
            while True:
                target_username = input(f" -> Masukkan username Instagram target untuk [{nama_medpart}] (tanpa @): ").strip()
                if not target_username:
                    print(" -> Username tidak boleh kosong.")
                    continue
                
                like_count_input = input(f" -> Jumlah postingan teratas @{target_username} yang ingin di-like (default: 0): ").strip()
                try:
                    like_count = int(like_count_input) if like_count_input else 0
                except ValueError:
                    like_count = 0
                
                instagram_targets.append({
                    "username": target_username,
                    "like_count": like_count
                })
                
                tambah_akun = input(f" -> Apakah ada akun Instagram lain untuk [{nama_medpart}]? (y/n, default: n): ").strip().lower()
                if tambah_akun != 'y':
                    break
            
            targets.append({
                "nama_medpart": nama_medpart,
                "instagram_targets": instagram_targets
            })
            
            tambah_medpart = input("\nApakah ingin menambah Media Partner lain? (y/n, default: y): ").strip().lower()
            if tambah_medpart == 'n':
                break
        
        # Opsi untuk menyimpan ke file json
        simpan = input("\nApakah Anda ingin menyimpan daftar target ini ke target_medpart.json untuk penggunaan berikutnya? (y/n, default: n): ").strip().lower()
        if simpan == 'y':
            try:
                with open("target_medpart.json", "w", encoding="utf-8") as f:
                    json.dump(targets, f, indent=2, ensure_ascii=False)
                print("[SUKSES] Target disimpan ke target_medpart.json.")
            except Exception as e:
                print(f"[ERROR] Gagal menyimpan target: {e}", file=sys.stderr)
    else:
        targets = load_json("target_medpart.json")
        if not targets:
            print("[ERROR] Konfigurasi target_medpart.json tidak valid atau tidak ditemukan. Keluar.", file=sys.stderr)
            sys.exit(1)

    print(f"[INFO] Berhasil memuat {len(daftar_akun)} akun dan {len(targets)} target medpart.")

    print("\n--- PENGATURAN EKSEKUSI BOT ---")
    enable_ss_input = input("Apakah ingin mengambil dan menyimpan screenshot bukti? (y/n, default: y): ").strip().lower()
    enable_ss = enable_ss_input != 'n'

    delay_input = input("Masukkan rentang delay acak setelah klik dalam detik (contoh: 10-30, atau 0 untuk tanpa delay, default: 10-30): ").strip()
    if delay_input == "0":
        min_delay, max_delay = 0, 0
    elif "-" in delay_input:
        try:
            min_delay, max_delay = map(int, delay_input.split("-"))
        except ValueError:
            min_delay, max_delay = 10, 30
    else:
        min_delay, max_delay = 10, 30
    
    for akun in daftar_akun:
        username = akun.get("username")
        session_file = akun.get("session_file", f"sessions/{username}.json")
        
        print(f"\n--------------------------------------------------")
        print(f"Memproses untuk akun: {username}")
        print(f"--------------------------------------------------")
        
        # Cek ketersediaan file sesi
        if not os.path.exists(session_file):
            print(f"[WARNING] Sesi untuk {username} belum dibuat ({session_file} tidak ada).")
            print(f"[TIPS] Jalankan 'python generate_session.py' terlebih dahulu untuk membuat sesi.")
            continue
            
        # Jalankan browser dengan session state
        try:
            with sync_playwright() as p:
                print(f"[INFO] Membuka browser Helium dengan sesi {username}...")
                browser = p.chromium.launch(
                    executable_path=r"C:\Users\DELL\AppData\Local\imput\Helium\Application\chrome.exe",
                    headless=False
                )
                
                # Load context dengan session storage state
                context = browser.new_context(
                    storage_state=session_file,
                    viewport={"width": 1280, "height": 800}
                )
                
                page = context.new_page()
                
                # Proses target medpart satu per satu
                for idx, medpart in enumerate(targets):
                    nama_medpart = medpart.get("nama_medpart", f"Medpart_{idx+1}")
                    instagram_targets = medpart.get("instagram_targets", [])
                    
                    if not instagram_targets:
                        print(f"[{nama_medpart}] Tidak ada target Instagram. Dilewati.")
                        continue
                    
                    # Manajemen Folder Bukti Terstruktur
                    # Bukti instagram/{username}/{nama_medpart}/
                    medpart_dir = os.path.join(r"C:\Users\DELL\Downloads\Kuliah\The ACE\medpart", nama_medpart)
                    if not os.path.exists(medpart_dir):
                        os.makedirs(medpart_dir)
                        print(f"[{nama_medpart}] Membuat subfolder bukti: {medpart_dir}/")
                        
                    print(f"\n>>> [PROSES] Medpart: {nama_medpart} (Target IG: {len(instagram_targets)})")
                    
                    # Target sekarang merupakan list of dicts: [{"username": "...", "like_count": ...}]
                    for target_obj in instagram_targets:
                        if not isinstance(target_obj, dict):
                            print(f"[{nama_medpart}] Format data target tidak valid (harus objek): {target_obj}. Dilewati.")
                            continue
                            
                        target_username = target_obj.get("username")
                        like_count = target_obj.get("like_count", 0)
                        
                        if not target_username:
                            print(f"[{nama_medpart}] Username target kosong. Dilewati.")
                            continue
                            
                        target_url = f"https://www.instagram.com/{target_username}/"
                        print(f"[{nama_medpart}] Mengunjungi profil @{target_username} ({target_url})...")
                        
                        try:
                            page.goto(target_url, wait_until="domcontentloaded")
                            page.wait_for_timeout(6000) # Tunggu halaman stabil
                        except Exception as e:
                            print(f"[{nama_medpart}] Gagal memuat profil @{target_username}: {e}. Melanjutkan ke target berikutnya.")
                            continue
                        
                        # --- PROSES FOLLOW ---
                        # Cari tombol follow secara dinamis
                        buttons = page.locator("button").all()
                        follow_btn = None
                        already_following = False
                        
                        for btn in buttons:
                            try:
                                if not btn.is_visible():
                                    continue
                                text = btn.inner_text().strip().lower()
                                if not text:
                                    continue
                                # Kategori follow
                                if text in ["follow", "ikuti", "follow back", "ikuti balik"]:
                                    follow_btn = btn
                                    break
                                # Kategori sudah follow / requested
                                elif text in ["following", "mengikuti", "requested", "diminta"]:
                                    already_following = True
                                    break
                            except Exception:
                                continue
                                
                        screenshot_follow_path = os.path.join(medpart_dir, f"{username}_{target_username}_follow.png")
                        
                        if already_following:
                            print(f"[{nama_medpart}] Akun sudah ter-follow sebelumnya. Melewatkan klik dan mengambil screenshot bukti...")
                            if enable_ss:
                                page.screenshot(path=screenshot_follow_path)
                                print(f"[{nama_medpart}] Bukti disimpan ke: {screenshot_follow_path}")
                        elif follow_btn:
                            print(f"[{nama_medpart}] Menemukan tombol Follow untuk @{target_username}. Mengklik...")
                            follow_btn.click()
                            
                            # Jeda statis agar UI terupdate sebelum screenshot
                            page.wait_for_timeout(3000 if enable_ss else 500)
                            
                            # Ambil screenshot bukti
                            if enable_ss:
                                page.screenshot(path=screenshot_follow_path)
                                print(f"[{nama_medpart}] Bukti follow disimpan ke: {screenshot_follow_path}")
                            
                            # Jeda acak setelah aksi klik untuk anti-spam
                            if max_delay > 0:
                                delay = random.randint(min_delay, max_delay)
                                print(f"[{nama_medpart}] Menunggu delay acak selama {delay} detik...")
                                page.wait_for_timeout(delay * 1000)
                        else:
                            # Jika tidak terdeteksi langsung, lakukan pencarian tombol alternatif
                            # Ini mencakup skenario tombol dinamis lain yang mungkin terlewat
                            alt_buttons = page.locator("button").all()
                            alt_found = False
                            for btn in alt_buttons:
                                try:
                                    if not btn.is_visible():
                                        continue
                                    text = btn.inner_text().strip().lower()
                                    if text in ["following", "mengikuti", "requested", "diminta"]:
                                        alt_found = True
                                        break
                                except Exception:
                                    continue
                            
                            if alt_found:
                                print(f"[{nama_medpart}] Akun sudah ter-follow sebelumnya. Melewatkan klik dan mengambil screenshot bukti...")
                            else:
                                print(f"[{nama_medpart}] Tombol Follow tidak terdeteksi (kemungkinan private atau kendala pemuatan). Mengambil screenshot bukti...")
                                
                            if enable_ss:
                                page.screenshot(path=screenshot_follow_path)
                                print(f"[{nama_medpart}] Bukti disimpan ke: {screenshot_follow_path}")
                            
                        # --- PROSES LIKE ---
                        if like_count > 0:
                            print(f"[{nama_medpart}] Mulai proses Like untuk {like_count} postingan teratas @{target_username}...")
                            
                            # Dapatkan postingan di grid
                            post_elements = page.locator("a[href*='/p/'], a[href*='/reel/']").all()
                            
                            if not post_elements:
                                print(f"[{nama_medpart}] Tidak menemukan postingan di profil @{target_username} (kemungkinan akun private atau nol postingan).")
                            else:
                                modal_opened = False
                                # Coba buka postingan pertama untuk memicu modal
                                try:
                                    print(f"[{nama_medpart}] Mengklik postingan pertama untuk membuka modal...")
                                    post_elements[0].click()
                                    # Tunggu dialog modal muncul
                                    page.locator("div[role='dialog']").wait_for(state="visible", timeout=8000)
                                    modal_opened = True
                                except Exception as e:
                                    print(f"[{nama_medpart}] Gagal membuka modal postingan: {e}. Menggunakan fallback navigasi langsung URL.")
                                    modal_opened = False
                                    
                                if modal_opened:
                                    print(f"[{nama_medpart}] Modal terbuka. Memproses Like secara sekuensial dengan tombol Next...")
                                    
                                    for i in range(like_count):
                                        dialog = page.locator("div[role='dialog']")
                                        
                                        # Cari tombol Like hanya di bagian action bar (elemen section teratas) dalam modal yang terlihat
                                        like_btn = None
                                        already_liked = False
                                        
                                        try:
                                            # Membatasi pencarian pada section pertama (action bar utama postingan)
                                            action_section = dialog.locator("section").first
                                            svgs = action_section.locator("svg").all()
                                            
                                            for svg in svgs:
                                                if not svg.is_visible():
                                                    continue
                                                label = svg.get_attribute("aria-label")
                                                if not label:
                                                    continue
                                                label_lower = label.lower()
                                                if label_lower in ["like", "suka", "sukai"]:
                                                    like_btn = svg
                                                    break
                                                elif label_lower in ["unlike", "batal suka", "batal sukai"]:
                                                    already_liked = True
                                                    break
                                        except Exception as section_err:
                                            # Fallback ke pencarian seluruh dialog jika section tidak terdeteksi
                                            print(f"[{nama_medpart}] Peringatan: Gagal membatasi selektor pada section ({section_err}). Mencari di seluruh modal...")
                                            svgs = dialog.locator("svg").all()
                                            for svg in svgs:
                                                if not svg.is_visible():
                                                    continue
                                                label = svg.get_attribute("aria-label")
                                                if not label:
                                                    continue
                                                label_lower = label.lower()
                                                if label_lower in ["like", "suka", "sukai"]:
                                                    like_btn = svg
                                                    break
                                                elif label_lower in ["unlike", "batal suka", "batal sukai"]:
                                                    already_liked = True
                                                    break
                                                
                                        screenshot_like_path = os.path.join(medpart_dir, f"{username}_{target_username}_like_{i+1}.png")
                                        
                                        if already_liked:
                                            print(f"[{nama_medpart}] Postingan ke-{i+1} sudah disukai sebelumnya. Lewati klik.")
                                            if enable_ss:
                                                page.screenshot(path=screenshot_like_path)
                                                print(f"[{nama_medpart}] Bukti disukai disimpan ke: {screenshot_like_path}")
                                        elif like_btn:
                                            print(f"[{nama_medpart}] Menyukai postingan ke-{i+1}...")
                                            like_btn.click()
                                            
                                            # Delay statis agar animasi hati merah muncul sepenuhnya sebelum screenshot
                                            page.wait_for_timeout(4000 if enable_ss else 500)
                                            if enable_ss:
                                                page.screenshot(path=screenshot_like_path)
                                                print(f"[{nama_medpart}] Bukti like disimpan ke: {screenshot_like_path}")
                                            
                                            # Jeda acak setelah klik Like untuk anti-spam
                                            if max_delay > 0:
                                                delay = random.randint(min_delay, max_delay)
                                                print(f"[{nama_medpart}] Menunggu delay acak selama {delay} detik...")
                                                page.wait_for_timeout(delay * 1000)
                                        else:
                                            print(f"[{nama_medpart}] Tombol Like tidak ditemukan pada postingan ke-{i+1}.")
                                            if enable_ss:
                                                page.screenshot(path=screenshot_like_path)
                                            
                                        # Beralih ke postingan berikutnya jika belum mencapai target like terakhir
                                        if i < like_count - 1:
                                            next_btn = None
                                            # Cari tombol Next secara dinamis
                                            next_candidates = dialog.locator("svg[aria-label='Next'], svg[aria-label='Selanjutnya'], svg[aria-label='Berikutnya'], button[aria-label='Next'], button[aria-label='Selanjutnya'], button[aria-label='Berikutnya']").all()
                                            
                                            if next_candidates:
                                                next_btn = next_candidates[0]
                                            else:
                                                try:
                                                    btn = dialog.get_by_role("button", name=re.compile(r"^(Next|Selanjutnya|Berikutnya)$", re.IGNORECASE))
                                                    if btn.count() > 0:
                                                        next_btn = btn
                                                except Exception:
                                                    pass
                                                    
                                            if next_btn:
                                                print(f"[{nama_medpart}] Mengklik Next untuk postingan ke-{i+2}...")
                                                next_btn.click()
                                                time.sleep(3) # Jeda transisi load post baru
                                            else:
                                                print(f"[{nama_medpart}] Tombol Next tidak ditemukan. Postingan profil mungkin sudah habis.")
                                                break
                                                
                                    # Tutup modal post
                                    print(f"[{nama_medpart}] Menutup modal postingan...")
                                    page.keyboard.press("Escape")
                                    time.sleep(1)
                                    
                                else:
                                    # Fallback: Jika modal gagal terbuka, navigasi manual ke URL postingan satu per satu
                                    print(f"[{nama_medpart}] Memulai fallback navigasi langsung URL postingan...")
                                    post_hrefs = []
                                    for post in post_elements:
                                        try:
                                            href = post.get_attribute("href")
                                            if href:
                                                if href.startswith("/"):
                                                    href = "https://www.instagram.com" + href
                                                if href not in post_hrefs:
                                                    post_hrefs.append(href)
                                        except Exception:
                                            continue
                                            
                                    target_hrefs = post_hrefs[:like_count]
                                    print(f"[{nama_medpart}] Mengunjungi {len(target_hrefs)} postingan secara manual...")
                                    
                                    for idx_fallback, url in enumerate(target_hrefs):
                                        print(f"[{nama_medpart}] Membuka URL postingan: {url}")
                                        try:
                                            page.goto(url, wait_until="domcontentloaded")
                                            page.wait_for_timeout(4000)
                                        except Exception as page_err:
                                            print(f"[{nama_medpart}] Gagal membuka postingan {url}: {page_err}")
                                            continue
                                        
                                        like_btn = None
                                        already_liked = False
                                        
                                        try:
                                            # Membatasi pada section pertama halaman postingan tunggal
                                            action_section = page.locator("section").first
                                            svgs = action_section.locator("svg").all()
                                            
                                            for svg in svgs:
                                                if not svg.is_visible():
                                                    continue
                                                label = svg.get_attribute("aria-label")
                                                if not label:
                                                    continue
                                                label_lower = label.lower()
                                                if label_lower in ["like", "suka", "sukai"]:
                                                    like_btn = svg
                                                    break
                                                elif label_lower in ["unlike", "batal suka", "batal sukai"]:
                                                    already_liked = True
                                                    break
                                        except Exception:
                                            # Fallback
                                            svgs = page.locator("svg").all()
                                            for svg in svgs:
                                                if not svg.is_visible():
                                                    continue
                                                label = svg.get_attribute("aria-label")
                                                if not label:
                                                    continue
                                                label_lower = label.lower()
                                                if label_lower in ["like", "suka", "sukai"]:
                                                    like_btn = svg
                                                    break
                                                elif label_lower in ["unlike", "batal suka", "batal sukai"]:
                                                    already_liked = True
                                                    break
                                                
                                        screenshot_like_path = os.path.join(medpart_dir, f"{username}_{target_username}_like_{idx_fallback+1}.png")
                                        
                                        if already_liked:
                                            print(f"[{nama_medpart}] Postingan ke-{idx_fallback+1} sudah disukai. Lewati klik.")
                                            if enable_ss:
                                                page.screenshot(path=screenshot_like_path)
                                        elif like_btn:
                                            print(f"[{nama_medpart}] Menyukai postingan ke-{idx_fallback+1}...")
                                            like_btn.click()
                                            
                                            # Delay statis wajib 4 detik
                                            page.wait_for_timeout(4000 if enable_ss else 500)
                                            if enable_ss:
                                                page.screenshot(path=screenshot_like_path)
                                                print(f"[{nama_medpart}] Bukti like disimpan ke: {screenshot_like_path}")
                                            
                                            # Delay acak
                                            if max_delay > 0:
                                                delay = random.randint(min_delay, max_delay)
                                                print(f"[{nama_medpart}] Menunggu delay acak selama {delay} detik...")
                                                page.wait_for_timeout(delay * 1000)
                                        else:
                                            print(f"[{nama_medpart}] Tombol like tidak ditemukan.")
                                            if enable_ss:
                                                page.screenshot(path=screenshot_like_path)
                
                # Tutup browser untuk akun ini
                browser.close()
                print(f"[INFO] Selesai memproses untuk akun: {username}")
                
        except Exception as e:
            print(f"[ERROR] Terjadi kesalahan saat memproses akun {username}: {e}", file=sys.stderr)

    print("\n==================================================")
    print("      Otomatisasi Instagram Selesai Dijalankan    ")
    print("==================================================")

if __name__ == "__main__":
    process_bot()
