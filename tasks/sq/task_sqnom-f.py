import os, pathlib
os.chdir(pathlib.Path(__file__).resolve().parents[2])  # --- run from the project root (user-config.py, data/, state/) ---
import pywikibot as pwb
import wikitextparser as parser
import re
from pywikibot import pagegenerators as pg
import unicodedata

pwb._config.put_throttle = 0
site = pwb.Site()
filename = "data/sq/sqnomflex_data_f.txt"
pattern = r'^\{\{sq-nom-f\|[A-Za-z]+\}\}$'

template = pwb.Page(site, 'Modèle:sq-conj-oj')
#ref_gen = pg.ReferringPageGenerator(template, onlyTemplateInclusion=True)

# Optional: Wrap the generator to pre-load page content, which is useful if you plan to analyze the text.
# This makes subsequent operations faster.
# gen = pg.PreloadingGenerator(ref_gen)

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

def makepage(ns, root, flex, definitions):
    lines = [
        "== {{langue|sq}} ==",
        "=== {{S|nom|sq|flexion}} ===",
        f"'''{flex}''' {{{{pron||sq}}}}"
    ]
    for definition in definitions:
        lines.append("# " + definition + " {{lien|" + ns + "|sq}}.")
        lines.append("#* {{exemple|lang=sq}}")

    return lines

def log_processed(infinitive, filename="state/logs/sq_processed_pages.txt"):
    with open(filename, "a", encoding="utf-8") as f:
        f.write(infinitive + "\n")

def increment_counter(filename="state/counters/sqnomflexcounter.txt"):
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

page = pwb.Page(site, "pranverë")
ns = page.title()
for line in page.text.splitlines():
    if re.match(pattern, line):
        template = parser.Template(line)
        root = template.get_arg("1").value
        declensions = load_conjugations(filename)
        for(suffix, definitions) in declensions.items():
            suffixed_page = pwb.Page(site, root + suffix)
            if not suffixed_page.exists():
                definitions = declensions[suffix]
                lines = makepage(ns, root, suffixed_page.title(), definitions)
                suffixed_page.text = "\n".join(lines)
                suffixed_page.save("Création d'une flexion en albanais")
                new_total = increment_counter()
print(new_total)
