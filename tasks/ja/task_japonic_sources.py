import os, pathlib
os.chdir(pathlib.Path(__file__).resolve().parents[2])  # --- run from the project root (user-config.py, data/, state/) ---
import pywikibot as pwb

pwb._config.put_throttle = 0
site = pwb.Site()

allpages = pwb.Category(site, title="Catégorie:yaeyama")

for page in allpages.articles(recurse=True):
    in_rys = False
    fullnewpage = ""
    alert = False
    if page.title() != "あー" and page.title() != "粟":
        print("CURRENTLY PROCESSING : " + page.title())
        for line in page.text.splitlines():
            if line.startswith("== "):
                if "{{langue|" in line:
                    if "langue|rys" in line:
                        in_rys = True
                    else:
                        in_rys = False
            if in_rys:
                if "* {{R:CelikAso 2023}}" == line:
                    line = "* {{R:CelikAsoNakazawa 2022}}"

            fullnewpage = fullnewpage + line + "\n"

        page.text = fullnewpage
        page.save("Remplacement de la source sur demande de Richaringan")