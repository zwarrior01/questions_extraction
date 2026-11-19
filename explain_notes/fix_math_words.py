"""Mechanical fix: plain words inside LaTeX math run together as italic letters in MathJax.
Wraps word runs in \\text{...}, word subscripts in \\text{...}, '->' becomes \\rightarrow, restores a few lost backslashes.
Applies to every `math` field and every $...$ span in text fields of lessons/**/*.json.  Usage: python3 fix_math_words.py [--dry]"""
import glob, json, re, sys

LOST = re.compile(r"(?<![\\a-zA-Z])(propto|ldots|cdots|lambda|eta|pi|mathrm)(?![a-zA-Z])|(?<=[0-9])(propto|ldots|cdots|lambda|eta|pi|mathrm)(?![a-zA-Z])")
MANUAL = {"C=R/2\\ \\text{and heat is released": "C=R/2\\ \\text{and heat is released}",
          "1,mathrm J=1,mathrm{N,m}": "1\\,\\mathrm J=1\\,\\mathrm{N\\,m}"}
WORD_RUN = re.compile(r"(?<![\\a-zA-Z{0-9])([A-Za-z][A-Za-z\-']*(?:[ ,]+[A-Za-z][A-Za-z\-']*)*)")
SUB = re.compile(r"_\{((?:[A-Za-z]{2,}|[A-Za-z]+(?:\\ |,| )[A-Za-z, \\]+))\}")
PROTECT = re.compile(r"\\(?:text|mathrm|operatorname|mathbf|textbf|rm)\s*\{[^{}]*\}|\\rm\s*[A-Za-z\\ ]+|\\[A-Za-z]+")


def fix_math(m):
    m = MANUAL.get(unctrl(m), unctrl(m))
    m = re.sub(r"(?<=[A-Za-z0-9}]),d(?=[A-Za-z\\])", r"\\,d", m)
    m = LOST.sub(lambda g: "\\" + (g.group(1) or g.group(2)), m)
    m = m.replace("<->", "\\leftrightarrow ").replace("->", "\\rightarrow ")
    m = SUB.sub(lambda g: "_{\\text{" + g.group(1).replace("\\ ", " ") + "}}", m)
    # wrap plain word runs (3+ letters) that are not commands and not inside protected groups
    out, pos = [], 0
    for p in PROTECT.finditer(m):
        out.append(("free", m[pos:p.start()])); out.append(("keep", p.group(0))); pos = p.end()
    out.append(("free", m[pos:]))
    res = []
    for kind, s in out:
        if kind == "keep":
            res.append(s); continue
        res.append(WORD_RUN.sub(wrap, s))
    m = "".join(res)
    # keep spaces around wrapped words visible
    m = re.sub(r"([^\s\\]) \\text\{", r"\1\\ \\text{", m)
    m = re.sub(r"\\text\{([^{}]*)\} (\S)", r"\\text{\1}\\ \2", m)
    return m


def wrap(g):
    run = g.group(1)
    if not is_words(run):
        return run
    lead = re.match(r"([A-Za-z]) +(?=[A-Za-z]{2})", run)
    if lead:
        return lead.group(1) + "\\ \\text{" + run[lead.end():] + "}"
    return "\\text{" + run + "}"


def is_words(run):
    """a run is prose (not a product of variables) if it has 2+ words of 2+ letters, or one word of 4+ letters with a vowel"""
    ws = [w for w in re.split(r"[ ,]+", run) if w]
    if len([w for w in ws if len(w) >= 2]) >= 2 and any(len(w) >= 3 for w in ws):
        return True
    return any((len(w) >= 4 and re.search(r"[aeiouy]", w[1:].lower()) and w[1:].islower()) or (len(w) >= 3 and w.isalpha() and w.isupper())
               for w in ws)


def needs(m):
    s = PROTECT.sub(" ", m)
    return unctrl(m) != m or m in MANUAL or bool(re.search(r"[A-Za-z0-9}],d[A-Za-z\\]", m)) or any(is_words(r) for r in WORD_RUN.findall(s)) or bool(SUB.search(m)) or bool(LOST.search(m)) or "->" in m


CTRL = {"\n": "\\n", "\r": "\\r", "\t": "\\t", "\b": "\\b", "\f": "\\f"}


def unctrl(t):
    return re.sub(r"[\n\r\t\b\f](?=[a-zA-Z])", lambda g: CTRL[g.group(0)], t)


def fix_text(t):
    t = unctrl(t)
    return re.sub(r"\$([^$]+)\$", lambda g: "$" + (fix_math(g.group(1)) if needs(g.group(1)) else g.group(1)) + "$", t)


def walk(o, changes):
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k == "math":
                if isinstance(v, str) and needs(v):
                    nv = fix_math(v); changes.append((v, nv)); o[k] = nv
                elif isinstance(v, list):
                    for i, s in enumerate(v):
                        if isinstance(s, str) and needs(s):
                            nv = fix_math(s); changes.append((s, nv)); v[i] = nv
            elif k in ("expr", "template", "id", "type", "questions"):
                continue
            elif isinstance(v, str):
                nv = fix_text(v)
                if nv != v:
                    changes.append((v, nv)); o[k] = nv
            else:
                walk(v, changes)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, str):
                nv = fix_text(v)
                if nv != v:
                    changes.append((v, nv)); o[i] = nv
            else:
                walk(v, changes)


if __name__ == "__main__":
    dry = "--dry" in sys.argv; total = 0
    for f in sorted(glob.glob("explain_notes/lessons/*/*.json")):
        d = json.load(open(f)); ch = []
        walk(d, ch)
        if ch:
            total += len(ch)
            if dry:
                for a, b in ch[:3]:
                    print(f.split("lessons/")[1], "|", a[:90], "=>", b[:120])
            else:
                json.dump(d, open(f, "w"), ensure_ascii=False, indent=2); open(f, "a").write("\n")
    print("changed fields:", total)
