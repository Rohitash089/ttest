import os
import shutil
import zipfile
import stat
import sys
import requests

# --- CONFIGURATION ---
VERSION = "143.0.7499.169"
BASE_URL = f"https://storage.googleapis.com/chrome-for-testing-public/{VERSION}/linux64"
CHROME_ZIP = "chrome-linux64.zip"
DRIVER_ZIP = "chromedriver-linux64.zip"

CHROME_URL = f"{BASE_URL}/{CHROME_ZIP}"
DRIVER_URL = f"{BASE_URL}/{DRIVER_ZIP}"

def download_file(url, filename):
    print(f"[+] Downloading {filename}...")
    try:
        # Stream the download to handle large files efficiently
        with requests.get(url, stream=True) as r:
            r.raise_for_status() # Check for HTTP errors
            total_size = int(r.headers.get('content-length', 0))
            downloaded = 0
            
            with open(filename, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
                    downloaded += len(chunk)
                    # Optional: Simple progress indicator
                    if total_size > 0:
                        percent = int((downloaded / total_size) * 100)
                        sys.stdout.write(f"\r    Progress: {percent}%")
                        sys.stdout.flush()
            print() # New line after progress
    except Exception as e:
        print(f"\n[-] Error downloading {url}: {e}")
        sys.exit(1)

def set_executable(path):
    st = os.stat(path)
    os.chmod(path, st.st_mode | stat.S_IEXEC)

def main():
    print(f"[*] Setting up Portable Chrome Environment (Version {VERSION})...")
    
    # 1. Download
    download_file(CHROME_URL, CHROME_ZIP)
    download_file(DRIVER_URL, DRIVER_ZIP)

    # 2. Extract Chrome Browser
    print("[+] Extracting Chrome Browser...")
    with zipfile.ZipFile(CHROME_ZIP, 'r') as zip_ref:
        zip_ref.extractall(".")

    # 3. Extract ChromeDriver
    print("[+] Extracting ChromeDriver...")
    with zipfile.ZipFile(DRIVER_ZIP, 'r') as zip_ref:
        zip_ref.extractall(".")

    # 4. Organize Files (Move chromedriver to root)
    print("[+] Positioning files...")
    
    # The zip extracts to a folder named 'chromedriver-linux64', we need to move the binary out
    source_driver_folder = "chromedriver-linux64"
    source_driver_bin = os.path.join(source_driver_folder, "chromedriver")
    dest_driver = "chromedriver"
    
    if os.path.exists(source_driver_bin):
        if os.path.exists(dest_driver):
            os.remove(dest_driver) # Remove old driver if exists
        shutil.move(source_driver_bin, dest_driver)
    else:
        print("[-] Error: chromedriver binary not found in extracted folder.")
        sys.exit(1)

    # 5. Cleanup
    print("[+] Cleaning up temporary files...")
    if os.path.exists(CHROME_ZIP): os.remove(CHROME_ZIP)
    if os.path.exists(DRIVER_ZIP): os.remove(DRIVER_ZIP)
    if os.path.exists(source_driver_folder): shutil.rmtree(source_driver_folder)

    # 6. Set Permissions
    print("[+] Setting executable permissions...")
    chrome_bin = os.path.join("chrome-linux64", "chrome")
    
    if os.path.exists(dest_driver):
        set_executable(dest_driver)
    
    if os.path.exists(chrome_bin):
        set_executable(chrome_bin)

    print("-" * 50)
    print("[✔] SUCCESS! Environment is ready.")
    print(f"    - Browser: {os.path.abspath(chrome_bin)}")
    print(f"    - Driver:  {os.path.abspath(dest_driver)}")
    print("\nYou can now run your main script.")

if __name__ == "__main__":
    main()
