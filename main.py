import json
import time
from src.ned_source import NedSource

def run():
    print("🚀 Starting Nigeria Thesis Library Crawler...")
    source = NedSource()
    print(f"🔎 Crawling source: {source.name}")
    
    urls = source.discover()
    print(f"✅ Discovered {len(urls)} potential PDF links.")
    
    results = []
    for url in urls:
        valid = source.is_valid_pdf(url)
        print(f"Link: {url} | Valid: {valid}")
        if valid:
            results.append({
                "source": source.name,
                "pdf_url": url,
                "checked_at": time.strftime("%Y-%m-%d %H:%M:%S")
            })

    with open("discovered_pdfs.json", "w") as f:
        json.dump(results, f, indent=2)
    print("🎉 Finished! Output saved to discovered_pdfs.json")

if __name__ == "__main__":
    run()
