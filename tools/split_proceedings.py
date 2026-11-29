"""Split a ReCCoS proceedings volume into per-paper PDFs and Jekyll paper files.

Usage (from the repository root):
    python tools/split_proceedings.py VOLUME.pdf --edition 2 --out .

Writes, for every paper found in VOLUME.pdf:
    assets/pdf/<edition>/rc<edition>-NNN.pdf    the paper's own pages
    _papers/<edition>/rc<edition>-NNN.md        front matter + abstract

The .md files are drafts. Before committing, editors check each title, the
author order, the APA fields and fill in `track`.

A paper starts on any page with an "Abstract" heading and a "Keywords:" line.
Printed page numbers come from each page's footer, so papers of any length work.
Tested on the ReCCoS 1.0 volume (175 PDF pages): 82 papers, printed pp. 1-164.

Needs: pip install pdfplumber pypdfium2
"""
import argparse, os, re, sys
import pdfplumber, pypdfium2 as pdfium

HEADER = ("Proceedings of the Research", "ISBN:")

# Words kept as written when titles are converted from ALL CAPS to Title Case.
# Add new acronyms and product names here when a volume needs them.
KEEP = {
    "IOT": "IoT", "AIOT": "AIoT", "AI": "AI", "UITM": "UiTM", "GPS": "GPS", "SQL": "SQL", "XSS": "XSS",
    "VPN": "VPN", "PCA": "PCA", "DDOS": "DDoS", "(DDOS)": "(DDoS)", "5G": "5G", "DOS": "DoS", "ARP": "ARP",
    "SIEM": "SIEM", "(SIEM)": "(SIEM)", "MITRE": "MITRE", "ATT&CK": "ATT&CK", "OWASP": "OWASP", "ZAP": "ZAP",
    "VANET": "VANET", "(VANET)": "(VANET)", "AODV": "AODV", "MANET": "MANET", "ESP32": "ESP32",
    "ESP-NOW": "ESP-NOW", "LPG": "LPG", "OMNET++": "OMNeT++", "N8N": "n8n", "IP": "IP", "ADS": "Ads",
    "(ADS)": "(Ads)", "PI": "Pi", "BI": "BI", "OSSIM": "OSSIM", "MOBILENETV2": "MobileNetV2",
    "I-TRAVEL:": "i-Travel:", "E-MERIT": "E-Merit", "E-COMMERCE": "E-Commerce", "E-BOOK": "E-Book",
    "CHI-SQUARE": "Chi-Square", "WIREGUARD": "WireGuard", "OPENVPN": "OpenVPN", "IPSEC": "IPsec",
    "VIRUSTOTAL": "VirusTotal", "ALIENVAULT": "AlienVault", "K-MEANS": "K-Means", "WI-FI": "Wi-Fi",
    "PLEUROTUS": "Pleurotus", "OSTREATUS": "ostreatus",
    "MALAYSIA’S": "Malaysia’s", "WOMEN’S": "Women’s", "ADULTS’": "Adults’",
    "PERLIS’S": "Perlis’s", "APPLICATION’S": "Application’s", "CAFÉ": "Café",
}
SMALL = {"a", "an", "and", "as", "at", "by", "for", "in", "of", "on", "or", "the", "to", "with", "vs",
         "via", "from", "between", "among", "over", "through", "against", "into"}
# Proper nouns that keep their capital in APA sentence case.
PROPER = {"Malaysia", "Malaysia’s", "India", "Mandarin", "Android", "Raspberry", "Pi", "Cloudflare",
          "VirusTotal", "Wazuh", "AlienVault", "Nikto", "Cowrie", "Apache", "Hive", "Google", "WireGuard",
          "OpenVPN", "IPsec", "Perlis", "Perlis’s", "Arau", "Malay-Centric", "Jernih", "Blynk", "Siamese",
          "Bluetooth", "Gen", "Z", "Kenaf", "Pleurotus", "Eco-Varsity", "Tempeh", "Atomic", "Red", "Team"}
SKIP_NAME = {"bin", "binti", "b.", "bt."}


def clean(s):
    return re.sub(r"\s+", " ", s).strip()


def yq(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def title_case(t):
    """ALL CAPS title -> Title Case, keeping known acronyms and names."""
    out = []
    for i, w in enumerate(t.split(" ")):
        if w in KEEP:
            out.append(KEEP[w]); continue
        parts = []
        for j, p in enumerate(w.split("-")):
            if p in KEEP:
                parts.append(KEEP[p]); continue
            if not p.isupper():          # already mixed case, e.g. PersonaTrip:
                parts.append(p); continue
            low = p.lower()
            after_break = bool(out) and (out[-1].endswith(":") or out[-1] in ("–", "-"))
            first = (i == 0 and j == 0) or (j == 0 and after_break)
            parts.append(low if (low in SMALL and not first) else low[:1].upper() + low[1:])
        out.append("-".join(parts))
    return " ".join(out)


def apa_title(t):
    """Title Case -> APA sentence case (first word, word after a colon, acronyms, proper nouns)."""
    w = t.split(" ")
    res = []
    for i, x in enumerate(w):
        prev = w[i - 1] if i else ""
        starts = i == 0 or prev.endswith(":") or prev == "–"
        if x in PROPER or (x == "Power" and i + 1 < len(w) and w[i + 1] == "BI"):
            res.append(x); continue
        parts = []
        for j, p in enumerate(x.split("-")):
            keep = (j == 0 and starts) or p in PROPER or p in ("Wi", "Fi") \
                or re.search(r"[A-Z].*[A-Z]|\d", p)
            parts.append(p if keep else p.lower())
        res.append("-".join(parts))
    return " ".join(res)


def apa_name(n):
    parts = [p for p in clean(n).split(" ") if p.lower() not in SKIP_NAME]
    fam = parts.pop()
    ini = " ".join(p[0].upper() + "." for p in parts)
    return f"{fam}, {ini}" if ini else fam


def apa_authors(names):
    n = [apa_name(x) for x in names]
    if len(n) == 1:
        return n[0]
    return ", ".join(n[:-1]) + ", & " + n[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--edition", required=True, help="edition number, e.g. 1 or 2")
    ap.add_argument("--out", required=True, help="root folder of the Jekyll site")
    ap.add_argument("--keep-caps", action="store_true", help="keep titles exactly as printed")
    a = ap.parse_args()
    pdf_dir = os.path.join(a.out, "assets", "pdf", a.edition)
    doc_dir = os.path.join(a.out, "_papers", a.edition)
    os.makedirs(pdf_dir, exist_ok=True)
    os.makedirs(doc_dir, exist_ok=True)

    starts, info, numbered = [], {}, []
    with pdfplumber.open(a.pdf) as doc:
        n = len(doc.pages)
        for i, page in enumerate(doc.pages):
            t = page.extract_text() or ""
            lines = [l.strip() for l in t.split("\n") if l.strip() and not l.startswith(HEADER)]
            if lines and lines[-1].isdigit():
                numbered.append(i)  # arabic folio = body page (front matter uses roman)
            if "Abstract" in lines and re.search(r"Keywords?:", t):
                ab = lines.index("Abstract")
                head = lines[:ab]
                fac = next(k for k, l in enumerate(head) if l.startswith("Faculty"))
                kw_at = next(k for k, l in enumerate(lines) if re.match(r"Keywords?:", l))
                kw = re.search(r"Keywords?:\s*(.+?)\n\s*1\s", t, re.S)
                keywords = [clean(k).strip("[]. ") for k in re.split(r"[,;]", kw.group(1))] if kw else []
                starts.append(i)
                info[i] = dict(
                    title=clean(re.sub(r"-\n", "-", "\n".join(head[:fac - 1]))),
                    authors=[clean(x) for x in head[fac - 1].split(",") if x.strip()],
                    abstract=clean(" ".join(lines[ab + 1:kw_at])),
                    keywords=[k for k in keywords if k],
                    first=int(lines[-1]) if lines[-1].isdigit() else None,
                )

    src = pdfium.PdfDocument(a.pdf)
    last_body = max(numbered)
    for k, s in enumerate(starts):
        e = starts[k + 1] - 1 if k + 1 < len(starts) else last_body
        pid = f"rc{a.edition}-{k + 1:03d}"
        out_pdf = os.path.join(pdf_dir, pid + ".pdf")
        dst = pdfium.PdfDocument.new()
        dst.import_pages(src, list(range(s, e + 1)))
        dst.save(out_pdf)
        dst.close()
        p = info[s]
        title = p["title"] if a.keep_caps else title_case(p["title"])
        first = p["first"]
        last = first + (e - s) if first else None
        fm = [
            "---",
            f"paper_id: {pid}",
            f"edition: {a.edition}",
            f"title: {yq(title)}",
            "authors: [" + ", ".join(yq(x) for x in p["authors"]) + "]",
            "track:            # IT | NC | DCN  (editors fill in)",
            f"pages: [{first}, {last}]",
            "keywords: [" + ", ".join(yq(x) for x in p["keywords"]) + "]",
            f"pdf: /assets/pdf/{a.edition}/{pid}.pdf",
            f"pdf_kb: {round(os.path.getsize(out_pdf) / 1024)}",
            f"apa_authors: {yq(apa_authors(p['authors']))}",
            f"apa_title: {yq(apa_title(title))}",
            "doi:              # optional, added if the volume is deposited for DOIs",
            f"permalink: /{a.edition}/papers/{pid}/",
            "---",
            p["abstract"],
        ]
        with open(os.path.join(doc_dir, pid + ".md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(fm) + "\n")
    print(f"{len(starts)} papers from {n} PDF pages -> {pdf_dir} and {doc_dir}")


if __name__ == "__main__":
    sys.exit(main())
