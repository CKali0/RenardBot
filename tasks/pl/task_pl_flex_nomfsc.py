import os, pathlib
os.chdir(pathlib.Path(__file__).resolve().parents[2])  # --- run from the project root (user-config.py, data/, state/) ---
import pywikibot as pwb
import wikitextparser as parser
import re
import pykakasi as kks
import unicodedata


pwb._config.put_throttle = 0
site = pwb.Site()
filename = "data/pl/plflex_noun_f_sc_data.txt"


def load_conjugations(filename):
    conjugations = {}
    with open(filename, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):  # allow comments / blank lines
                continue
            suffix, defs = line.split("|", 1)
            suffix = suffix.strip()
            # preserve the double apostrophes exactly as in the file
            definitions = [d.strip() for d in defs.split(",")]
            conjugations[suffix] = definitions
    return conjugations

def makepage(ns, flex, definitions):
    defns = ns + "ść"
    lines = [
        "== {{langue|pl}} ==",
        "=== {{S|nom|pl|flexion}} ===",
        f"{{{{pl-décl-nom-f-ść|{ns}}}}}",
        f"'''{flex}''' {{{{pron||pl}}}} {{{{f}}}}"
    ]
    for definition in definitions:
        lines.append("# " + definition + " [[" + defns + "]].")
        lines.append("#* {{exemple|lang=pl}}")
    return lines

def log_processed(infinitive, filename="state/logs/processed_pages.txt"):
    with open(filename, "a", encoding="utf-8") as f:
        f.write(infinitive + "\n")

def increment_counter(filename="state/counters/plflexcounter.txt"):
    # Try to read the current count, if the file exists
    try:
        with open(filename, "r", encoding="utf-8") as f:
            count = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        count = 0

    # Increment
    count += 1

    # Save back
    with open(filename, "w", encoding="utf-8") as f:
        f.write(str(count))

    return count

template = pwb.Page(site, 'Modèle:pl-décl-nom-f-ść')
for page in template.embeddedin():
    if "sing=" in page.text:
        continue
    if "{{S|nom|pl|flexion}}" not in page.text and "{{S|nom commun|pl|flexion}}" not in page.text:
        for line in page.text.splitlines():
            if line.startswith("{{pl-décl-nom-f-ść"):
                radical = re.search(r'\|(.*?)\}\}', line).group(1)
                declensions = load_conjugations(filename)
                for(suffix, definitions) in declensions.items():
                    suffixed_page = pwb.Page(site, radical + suffix)
                    if not suffixed_page.exists():
                        definitions = declensions[suffix]
                        lines = makepage(radical, suffixed_page.title(), definitions)
                        suffixed_page.text = "\n".join(lines)
                        suffixed_page.save("Création d'une flexion en polonais")
                        # print(suffixed_page.title())
                        # print(suffixed_page.text)
                        new_total = increment_counter()
print(new_total)
