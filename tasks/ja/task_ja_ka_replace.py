import os, pathlib
os.chdir(pathlib.Path(__file__).resolve().parents[2])  # --- run from the project root (user-config.py, data/, state/) ---
import pywikibot as pwb
import wikitextparser as parser

pwb._config.put_throttle = 0
site = pwb.Site()

source = pwb.Page(site, "Modèle:ja-ka")
new_total = 0

pages = source.embeddedin()

def increment_counter(filename="state/counters/jpkatranscounter.txt"):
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

for page in pages:
    totlines = ""
    skip_page = False
    for line in page.text.splitlines():
        if line.startswith("{{ja-ka"):
            template = parser.Template(line)
            if template.has_arg("1") and template.has_arg("2"):
                kana = template.get_arg("1").value
                totlines += "{{ja-trans|hira=" + kana + "}}" + "\n"
            else:
                with open("state/logs/jakahard.txt", "a", encoding="utf-8") as f:
                    print("A WEIRD ASS PAGE HAS BEEN FOUND")
                    f.write(page.title() + "\n")
                skip_page = True
                break
        else:
            totlines += line + "\n"

    if skip_page:
        continue

    fullnewpage = totlines.rstrip("\n")
    page.text = fullnewpage
    page.save("Remplacement d'un modèle déprécié (ja-ka -> ja-trans)")
    new_total = increment_counter()

print(new_total)