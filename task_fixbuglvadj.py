from operator import truediv

import pywikibot as pwb
import wikitextparser as parser

pwb._config.put_throttle = 0
site = pwb.Site()

pages = pwb.Category(site, title='Catégorie:Adjectifs en letton').articles()
treat = []

for page in pages:
    if not page.title().endswith("ais"):
        if page.title().endswith("s"):
            rad = page.title().rsplit("s", 1)[0]
            treat.append(pwb.Page(site, rad + "i"))
            treat.append(pwb.Page(site, rad + "a"))

for page in treat:
    aa = 0
    newlines = []
    for line in page.text.splitlines():
        if line.startswith("#  [["):
            if aa == 1:
                aa = 0
            aa = 1
            else:
                newlines.append(line)
    print(page.title())
    print(newlines)

    # page.text = "".join(newlines)
    # page.save("Fix d'une erreur de RenardBot")

