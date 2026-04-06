from pathlib import Path
from bs4 import BeautifulSoup
from bs4 import XMLParsedAsHTMLWarning
import warnings
warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
from config import RAW_DIR, PROCESSED_DIR


# Takes raw HTML as a string and returns clean text — this is the core logic, pure input/output with no file reading or writing
def clean_html_to_text(html_10k: str) -> str:
    soup = BeautifulSoup(html_10k, features="lxml")

    tags_to_remove = ["script", "style", "head", "ix:header", "ix:hidden"]

    for tag in soup(tags_to_remove):
        tag.decompose()

    text = soup.get_text(separator=" ")

    cleaned_text = " ".join(text.split())

    return cleaned_text

# Reads a single raw HTML file, calls the cleaning function, and saves the result to data/processed/
def process_file(file_path: Path) -> None:
    content = file_path.read_text(encoding="utf-8")

    cleaned_content = clean_html_to_text(content)

    output = PROCESSED_DIR / f"{file_path.stem}.txt"

    if output.exists():
        print(f"{file_path.stem} already processed, skipping")
        return

    with open(output, "w", encoding="utf-8") as f:
        f.write(cleaned_content)

    print(f"Processed {file_path.stem}")

# Loops over all files in data/raw/ and processes each one
def process_all_files():
    for file in RAW_DIR.glob("*.html"):
        process_file(file)