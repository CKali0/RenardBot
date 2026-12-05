import os, pathlib
os.chdir(pathlib.Path(__file__).resolve().parents[2])  # --- run from the project root (user-config.py, data/, state/) ---
import pywikibot as pwb

pwb._config.put_throttle = 0
site = pwb.Site()

allpages = pwb.Category(site, title="Catégorie:Formes de verbes en kotava")
for page in allpages.articles(recurse=True):
    print("CURRENTLY PROCESSING : " + page.title())
    in_avk = False
    new_line = ""
    fullnewpage = ""
    alert = False
    for line in page.text.splitlines():
        if line.startswith("== "):
            if "{{langue|" in line:
                if "langue|avk" in line:
                    #print("AVK SECTION DETECTED")
                    in_avk = True
                else:
                    #print(line)
                    #print("EXITED AVK SECTION")
                    in_avk = False
        if in_avk:
            if line.startswith("#") and not line.startswith("#*"):
                if "du verbe'' [[" in line:
                    new_line = line.replace("du verbe", "de")
                    #print("REPLACED LINE")
                    #print(line)
                    #print("WITH")
                    #print(new_line)
                    fullnewpage = fullnewpage + new_line + "\n"
                else:
                    with open("state/logs/output_error_avk.txt", "a") as f:
                        f.write(page.title() + "\n")
                        #print("!!!!! THIS PAGE SHOULDN'T BE PUBLISHED !!!!!!")
                        alert = True
                        break
            else:
                fullnewpage = fullnewpage + line + "\n"
                #print(line)
        else:
            fullnewpage = fullnewpage + line + "\n"
            #print(line)


    fullnewpage = fullnewpage.rstrip("\n")
    if not alert:
        #print("THIS PAGE WILL BE PUBLISHED")
        page.text = fullnewpage
        page.save("Formattage de la section en kotava (Remplacement : du verbe -> de)")





    #new_text = handle_page(page)
    #if new_text != "ERROR":
        #page.text = new_text
        #page.save("Réparation d'une erreur de RenardBot")
