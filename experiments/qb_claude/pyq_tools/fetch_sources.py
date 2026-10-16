"""Download official past papers and keys into a work folder.

    python fetch_sources.py jee-advanced <work> [--from 2007 --to 2026]
    python fetch_sources.py jee-main <work>

JEE Advanced: jeeadv.ac.in/archive.html lists past_qps/<year>_<paper>[_English].pdf; the current year's papers,
keys and solutions are linked from the home page (documents/p<n>_english.pdf, p<n>_provisional_keys.pdf).
JEE Main: jeemain.nta.nic.in has a "Question Papers" menu (shift-wise PDFs) and "Final Answer Keys" notices.
Writes <work>/pdf/*.pdf and <work>/sources.json (file -> URL), so every question can cite its source.
"""
import json, os, re, sys, urllib.request

UA = {"User-Agent": "Mozilla/5.0"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()


def save(work, name, url, sources):
    path = os.path.join(work, "pdf", name)
    if not os.path.exists(path):
        data = get(url)
        if not data.startswith(b"%PDF"):
            print("not a PDF, skipped:", url); return
        open(path, "wb").write(data)
    sources[name] = url
    print(name)


def jee_advanced(work, y0, y1, sources):
    base = "https://jeeadv.ac.in/"
    arch = get(base + "archive.html").decode("utf-8", "ignore")
    for href in sorted(set(re.findall(r'href="(past_qps/(\d{4})_([12])(?:_English)?\.pdf)"', arch))):
        path, year, paper = href
        if y0 <= int(year) <= y1:
            save(work, f"ja_{year}_{paper}.pdf", base + path, sources)
    home = get(base).decode("utf-8", "ignore")
    year = max(int(y) for y in re.findall(r"20\d\d", re.sub(r"<[^>]+>", " ", home)[:5000]) or [0])
    for p in (1, 2):
        if f"documents/p{p}_english.pdf" in home and y0 <= year <= y1:
            save(work, f"ja_{year}_{p}.pdf", base + f"documents/p{p}_english.pdf", sources)
            if f"documents/p{p}_provisional_keys.pdf" in home:
                save(work, f"ja_{year}_{p}_keys.pdf", base + f"documents/p{p}_provisional_keys.pdf", sources)


def jee_main(work, sources):
    home = get("https://jeemain.nta.nic.in/").decode("utf-8", "ignore")
    links = re.findall(r'<a[^>]+href="([^"]+\.pdf)"[^>]*>\s*([^<]{3,160})</a>', home)
    for url, label in links:
        label = re.sub(r"\s+", " ", label.replace("&#8211;", "-")).strip()
        m = re.match(r"B ?Tech (\d+)\w* (\w+) (\d{4}) Shift (\d)", label)
        if m:
            day, mon, year, shift = m.groups()
            save(work, f"jm_{year}_{mon[:3].lower()}{int(day):02d}_s{shift}.pdf", url, sources)
        elif re.search(r"(?i)final answer key", label) and re.search(r"B\.?E|B\.? ?Tech|Paper-?I\b", label):
            yr = re.search(r"20\d\d", label)
            ses = re.search(r"Session[- ]?(I{1,2}|\d)", label)
            save(work, f"jm_{yr.group() if yr else 'x'}_key_{(ses.group(1) if ses else 'x').lower()}.pdf", url, sources)


def main():
    exam, work = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(work, "pdf"), exist_ok=True)
    spath = os.path.join(work, "sources.json")
    sources = json.load(open(spath)) if os.path.exists(spath) else {}
    if exam == "jee-advanced":
        a = sys.argv
        y0 = int(a[a.index("--from") + 1]) if "--from" in a else 2007
        y1 = int(a[a.index("--to") + 1]) if "--to" in a else 2100
        jee_advanced(work, y0, y1, sources)
    elif exam == "jee-main":
        jee_main(work, sources)
    else:
        sys.exit("exam must be jee-advanced or jee-main")
    json.dump(sources, open(spath, "w"), indent=1)


if __name__ == "__main__":
    main()
