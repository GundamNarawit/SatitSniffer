import requests
import re
import os
import platform
from bs4 import BeautifulSoup
from urllib.parse import urljoin

TEACHER_BASE_URL = "https://cmud-lms-teacher.edu.cmu.ac.th/online/files/assignment/teacher/"
STUDENT_BASE_URL = "https://cmud-lms.edu.cmu.ac.th/online/public/files/assignment/student/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
print("Satit Sniffer by gundam - {Private}")
def clear_screen():
    os.system("cls" if platform.system() == "Windows" else "clear")

def download_file(url, filename):
    try:
        save_path = os.path.join(SCRIPT_DIR, filename)

        r = requests.get(url, headers=HEADERS, stream=True)
        r.raise_for_status()

        content_type = r.headers.get("Content-Type", "")
        if "pdf" not in content_type and "image" not in content_type:
            print(f"❌ Not a PDF/PNG file: {filename}")
            return

        with open(save_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        print(f"✅ Downloaded to: {save_path}")

    except requests.exceptions.RequestException as e:
        print(f"❌ Download error: {e}")

def search_files(base_url, user_id):
    try:
        r = requests.get(base_url, headers=HEADERS)
        r.raise_for_status()

        soup = BeautifulSoup(r.text, "html.parser")
        links = soup.find_all("a", href=True)

        matched = []

        for link in links:
            href = link["href"]

            if not href.lower().endswith((".pdf", ".png")):
                continue

            filename = os.path.basename(href)

            # 🔒 ID must be at the start of the filename
            if filename.startswith(user_id):
                full_url = urljoin(base_url, href)
                matched.append((filename, full_url))

        return matched

    except requests.exceptions.RequestException as e:
        print(f"❌ Access error: {e}")
        return []


def run_program():
    print("Choose user type:")
    print("A) Student")
    print("B) Teacher")

    choice = input("Enter A or B: ").strip().upper()

    if choice == "A":
        student_id = input("Enter 6-digit Student ID: ").strip()

        if not re.fullmatch(r"\d{6}", student_id):
            print("❌ Student ID must be exactly 6 digits.")
            return

        print("\n🔍 Searching student files...")
        files = search_files(STUDENT_BASE_URL, student_id)

    elif choice == "B":
        teacher_id = input("Enter 5-digit Teacher ID: ").strip()

        if not re.fullmatch(r"\d{5}", teacher_id):
            print("❌ Teacher ID must be exactly 5 digits.")
            return

        print("\n🔍 Searching teacher files...")
        files = search_files(TEACHER_BASE_URL, teacher_id)

    else:
        print("❌ Invalid choice.")
        return

    if not files:
        print("❌ No PDF or PNG files found.")
        return

    print("\n📂 Files found:")
    for i, (name, _) in enumerate(files, start=1):
        print(f"{i}) {name}")

    selection = input("\nSelect file number to download (0 to cancel): ").strip()

    if not selection.isdigit() or int(selection) < 1 or int(selection) > len(files):
        print("❌ Cancelled.")
        return

    filename, file_url = files[int(selection) - 1]
    download_file(file_url, filename)

def main():
    while True:
        clear_screen()
        run_program()

        again = input("\n🔁 Run again? (Y/N): ").strip().upper()
        if again != "Y":
            print("\n👋 Goodbye!")
            break

if __name__ == "__main__":
    main()
