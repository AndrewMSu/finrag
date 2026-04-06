import time
import requests
from pathlib import Path
from config import SEC_SUBMISSIONS_URL, SEC_HEADERS, RAW_DIR, COMPANY_CIKS

# Fetches and returns the submissions JSON for a given CIK
def fetch_submissions(cik: str) -> dict:
    url = SEC_SUBMISSIONS_URL.format(cik=cik)
    response = requests.get(url, headers=SEC_HEADERS)

    if response.status_code != 200:
        raise Exception(f"Failed to fetch submissions for CIK {cik}")
    else:
        time.sleep(1)
        return response.json()

# Takes that submissions JSON and returns the most recent 10-K accession number
def get_latest_10k_accession(submissions: dict) -> str:
    recent_fillings = submissions['filings']['recent']
    forms = recent_fillings['form']
    accession_numbers = recent_fillings['accessionNumber']

    for i, form in enumerate(forms):
        if form == "10-K":
            return accession_numbers[i]
    
    raise ValueError(f"No 10-K found in submissions")

# Takes an accession number and CIK and returns the URL to the actual 10-K document
def get_10k_document_url(cik: str, submissions: dict) -> str:
    recent_filings = submissions['filings']['recent']
    forms = recent_filings['form']
    accession_num = recent_filings['accessionNumber']
    primary_docs = recent_filings['primaryDocument']

    for i, form in enumerate(forms):
        if form == "10-K":
            accession_num = accession_num[i]
            accession_num_no_dashes = accession_num.replace("-", "")
            cik_stripped = str(int(cik))
            primary_doc = primary_docs[i]
            index_url = f"https://www.sec.gov/Archives/edgar/data/{cik_stripped}/{accession_num_no_dashes}/{primary_doc}"
            return index_url
        
    raise ValueError(f"No 10-K document found in filing index")


# Fetches and saves the document to disk
def fetch_and_save_10k(company_name: str, cik: str, submissions: dict) -> None:
    file_path = RAW_DIR / f"{company_name}_10k.html"

    if file_path.exists():
        print(f"{company_name} 10-K already exists, skipping download")
        return

    url = get_10k_document_url(cik, submissions)
    response = requests.get(url, headers=SEC_HEADERS)

    if response.status_code != 200:
        raise Exception(f"Failed to fetch 10-K document")

    time.sleep(1)
    html_10k = response.text

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(html_10k)
    
    print(f"Saved {company_name} 10-K to {file_path}")


# Loops over all companies in your COMPANY_CIKS config and calls the above in sequence
def fetch_all_10ks() -> None:
    for company_name, cik in COMPANY_CIKS.items():
        submissions = fetch_submissions(cik)
        fetch_and_save_10k(company_name, cik, submissions)