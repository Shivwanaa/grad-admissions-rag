import json
import logging
import re
import time
from pathlib import Path
import requests
import trafilatura
from bs4 import BeautifulSoup
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
CLEANED_DIR = DATA_DIR / "cleaned"
SOURCES_PATH = DATA_DIR / "sources.json"

RAW_DIR.mkdir(parents=True, exist_ok=True)
CLEANED_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}
def fetch_html(url: str) -> str | None:
    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=30,
            allow_redirects=True,
        )

        response.raise_for_status()

        response.encoding = response.apparent_encoding

        return response.text

    except Exception as e:
        logger.error("Failed to fetch %s", url)
        logger.error(str(e))
        return None
def clean_text(text: str) -> str:
    text = re.sub(r"\r\n", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
def trafilatura_extract(html: str) -> str:

    try:
        extracted = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=True,
            include_links=False,
            favor_precision=True,
        )

        if extracted:
            return clean_text(extracted)

    except Exception:
        pass

    return ""
def bs4_extract(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup([
        "script",
        "style",
        "noscript",
        "iframe",
        "svg",
        "footer",
        "nav",
        "header",
        "aside",
        "form",
    ]):
        tag.decompose()

    content = (
        soup.find("main")
        or soup.find("article")
        or soup.body
        or soup
    )

    text = content.get_text(
        separator="\n",
        strip=True,
    )

    return clean_text(text)
def extract_content(html: str) -> str:

    text = trafilatura_extract(html)

    if len(text) >= 500:
        return text

    logger.warning(
        "Trafilatura returned small document (%d chars), using fallback",
        len(text),
    )

    text = bs4_extract(html)

    return text
def process_document(doc: dict) -> bool:

    doc_id = doc["doc_id"]
    url = doc["source_url"]

    logger.info("[%s] Fetching", doc_id)

    html = fetch_html(url)

    if html is None:
        return False

    raw_file = RAW_DIR / f"{doc_id}.html"

    raw_file.write_text(
        html,
        encoding="utf-8",
    )

    extracted_text = extract_content(html)

    if len(extracted_text) < 300:
        logger.warning(
            "[%s] Very small extraction (%d chars)",
            doc_id,
            len(extracted_text),
        )

    clean_file = CLEANED_DIR / f"{doc_id}.txt"

    clean_file.write_text(
        extracted_text,
        encoding="utf-8",
    )

    logger.info(
        "[%s] Saved %d chars",
        doc_id,
        len(extracted_text),
    )

    return True
def ingest_all():

    with open(SOURCES_PATH, "r", encoding="utf-8") as f:
        sources = json.load(f)

    logger.info("Loaded %d sources", len(sources))

    success = []
    failed = []

    for doc in sources:

        try:

            ok = process_document(doc)

            if ok:
                success.append(doc["doc_id"])
            else:
                failed.append(doc["doc_id"])

        except Exception as e:

            logger.error(
                "[%s] Failed: %s",
                doc["doc_id"],
                str(e),
            )

            failed.append(doc["doc_id"])

        time.sleep(1)

    logger.info("=" * 60)
    logger.info("INGESTION COMPLETE")
    logger.info("SUCCESS: %d", len(success))
    logger.info("FAILED : %d", len(failed))

    if success:
        logger.info("Successful docs: %s", success)

    if failed:
        logger.info("Failed docs: %s", failed)
if __name__ == "__main__":
    ingest_all()