"""Write each paper's title, authors and keywords into its PDF's document properties.

Google Scholar and reference managers (Zotero, Mendeley) read these fields, so a PDF
found on its own is still identified correctly. Values come from the paper files
in _papers/<edition>/, so run this again after editors correct a title or author list.

Usage (from the repository root):
    python tools/set_pdf_metadata.py --edition 1

Needs: pip install pypdf
"""
import argparse, glob, json, os, re, sys
from pypdf import PdfReader, PdfWriter

VOLUME = {
    "1": ("Proceedings of the Research Colloquium in Computer Sciences 2026", "2026"),
}


def front_matter(path):
    text = open(path, encoding="utf-8").read()
    fm = text.split("---", 2)[1]
    def get(key):
        m = re.search(rf"^{key}:\s*(.*?)\s*(#.*)?$", fm, re.M)
        return m.group(1) if m else ""
    return {
        "paper_id": get("paper_id"),
        "title": json.loads(get("title")),
        "authors": json.loads(get("authors")),
        "keywords": json.loads(get("keywords") or "[]"),
        "pages": json.loads(get("pages")),
        "pdf": get("pdf"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--edition", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--volume-title", help="defaults to the known title for the edition")
    a = ap.parse_args()
    vol_title, year = VOLUME.get(a.edition, (a.volume_title or "Proceedings of the Research Colloquium in Computer Sciences", ""))
    if a.volume_title:
        vol_title = a.volume_title
    done = 0
    for md in sorted(glob.glob(os.path.join(a.root, "_papers", a.edition, "*.md"))):
        p = front_matter(md)
        pdf = os.path.join(a.root, p["pdf"].lstrip("/"))
        reader = PdfReader(pdf)
        writer = PdfWriter(clone_from=reader)
        writer.add_metadata({
            "/Title": p["title"],
            "/Author": "; ".join(p["authors"]),
            "/Subject": f"{vol_title}, pp. {p['pages'][0]}-{p['pages'][1]}. Paper {p['paper_id']}.",
            "/Keywords": "; ".join(p["keywords"]),
            "/Creator": "ReCCoS, FSKM UiTM Cawangan Perlis",
            "/Producer": "tools/set_pdf_metadata.py (pypdf)",
        })
        tmp = pdf + ".tmp"
        with open(tmp, "wb") as f:
            writer.write(f)
        os.replace(tmp, pdf)
        done += 1
    print(f"{done} PDFs updated in assets/pdf/{a.edition}/")


if __name__ == "__main__":
    sys.exit(main())
