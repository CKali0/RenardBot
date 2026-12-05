import os, pathlib
os.chdir(pathlib.Path(__file__).resolve().parents[2])  # --- run from the project root (user-config.py, data/, state/) ---
# new_lv_conj.py — Latvian verb conjugations, based on {{lv-conj}} / {{lv-conj-1|2|3}} / {{lv-conj-table}}
#
# Mirrors the logic and structure of new_lv_flex.py, but for verbs.

import pywikibot as pwb
import wikitextparser as parser
from collections import defaultdict

pwb._config.put_throttle = 0
site = pwb.Site()
testpage = pwb.Page(site, "Conjugaison:letton/gūt")

# ---------- Template arg helpers ----------

def get_pos(template, i, default=""):
    arg = template.get_arg(str(i))
    return arg.value.strip() if arg is not None else default

def get_named(template, name, default=""):
    arg = template.get_arg(name)
    return arg.value.strip() if arg is not None else default

def parse_lv_conj(line):
    t = parser.Template(line)
    args = {
        "1": get_pos(t, 1), "2": get_pos(t, 2), "3": get_pos(t, 3),
        "4": get_pos(t, 4), "5": get_pos(t, 5), "6": get_pos(t, 6),
        "7": get_pos(t, 7), "8": get_pos(t, 8),
        "pol": get_named(t, "pol"), "inf": get_named(t, "inf"),
        "refl": get_named(t, "refl"), "pass": get_named(t, "pass"),
        "prespart": get_named(t, "prespart"),
        "stem2": get_named(t, "stem2"),
        "zstd": get_named(t, "zstd"),
        "irr": get_named(t, "irr"), "irr1": get_named(t, "irr1"),
    }
    return args

# ---------- kc / sz / zstd computation (group 1 only, from arg 8's "type" code) ----------

KC_SWITCH = {
    "unc-k": "k", "diph-k": "k", "i/e/i-k": "k", "i/e/i-kl": "k", "a/o/a-k": "k",
    "len-pr-k": "k", "unc-g": "g", "diph-g": "g", "i/e/i-g": "g", "i/e/i-gl": "g",
    "a/o/a-g": "g", "st-g": "g", "st-k": "k",
}
ZSTD_SWITCH = {
    "s/t": "t", "s/t-l": "t", "s/t-d": "t", "a/o/a-s/t": "t", "š/t": "t",
    "ž/d": "d", "a/o/a-s/d": "d", "s/d": "d", "s/d-l": "d", "s/d-d": "d",
    "spal-s": "s", "spal-z": "z",
}

def compute_kc_sz_zstd(type8, zstd_named):
    kc = KC_SWITCH.get(type8, "")
    sz = "s" if type8 == "sst" else ""
    zstd = ZSTD_SWITCH.get(type8, zstd_named)
    return kc, sz, zstd

# ---------- Group 1 ----------

def slots_group1(a):
    L1, L2, L3 = a["1"], a["2"], a["4"]
    L4, L5, L6, L7 = a["5"], a["6"], a["7"], a["8"]
    POL, STEM2 = a["pol"], a["stem2"]
    REFL = a["refl"]
    KC, SZ, ZSTD = compute_kc_sz_zstd(a["8"], a["zstd"])
    only3rd = (L3 == "only-3rd")

    def r(*parts):
        return "".join(parts)

    slots = {}

    def add(n, main, alt=None):
        vals = [main]
        if alt:
            vals.append(alt)
        slots[n] = vals

    # Indicatif présent
    if not only3rd:
        add(1, r(POL, L2, "os" if REFL else "u"), r(POL, STEM2, "os" if REFL else "u") if STEM2 else None)
        add(2, r(POL, L3, ("ies" if REFL else "i") if L4 == "i" else ("ies" if REFL else "")))
        add(4, r(POL, L2, "am", "ies" if REFL else ""), r(POL, STEM2, "am", "ies" if REFL else "") if STEM2 else None)
        add(5, r(POL, L2, "at", "ies" if REFL else ""), r(POL, STEM2, "at", "ies" if REFL else "") if STEM2 else None)
    add(3, r(POL, L2, "as" if REFL else ""), r(POL, STEM2, "as" if REFL else "") if STEM2 else None)

    # Indicatif passé
    if not only3rd:
        add(6, r(POL, L5, "os" if REFL else "u"))
        add(7, r(POL, L5, "i", "es" if REFL else ""))
        add(9, r(POL, L5, "ām", "ies" if REFL else ""))
        add(10, r(POL, L5, "āt", "ies" if REFL else ""))
    add(8, r(POL, L5, "ās" if REFL else "a"))

    # Indicatif futur
    fut_stem = r(L1, KC, SZ, ZSTD, L6)
    if not only3rd:
        add(11, r(POL, fut_stem, "š", "os" if REFL else "u"))
        add(12, r(POL, fut_stem, "si", "es" if REFL else ""))
        add(14, r(POL, fut_stem, "sim", "ies" if REFL else ""))
        add(15, r(POL, fut_stem, "siet", "ies" if REFL else ""), r(POL, fut_stem, "sit", "ies" if REFL else ""))
        add(16, r(POL, L3, ("ies" if REFL else "i") if L4 == "i" else ("ies" if REFL else "")))
        add(17, r(POL, L3, "iet", "ies" if REFL else ""))
    add(13, r(POL, fut_stem, "s", "ies" if REFL else ""))

    # Médiatif / conditionnel
    add(18, r(POL, L2, "ot", "ies" if REFL else ""))
    add(19, r(POL, fut_stem, "šot", "ies" if REFL else ""))
    if REFL:
        add(20, r(POL, REFL, "os"))
    else:
        add(20, r(a["_base_inf"], "u"))

    # Débitif
    add(21, r("jā", L2, "as" if REFL else ""))
    add(22, r("jā", L2, "ot", "ies" if REFL else ""))

    # Participes / nom verbal
    if ZSTD == "z":
        base23 = r(L1, "z")
    elif ZSTD == "s":
        base23 = r(L1, "s")
    elif ZSTD == "d":
        base23 = r(L1, "d") if L7 == "ž/d" else L2
    elif ZSTD == "t":
        base23 = r(L1, "t") if L7 == "š/t" else L2
    else:
        base23 = L2
    add(23, r(POL, base23, "ošs"))

    zstd2 = {"z": "z", "s": "s", "t": "z", "d": "z"}.get(ZSTD, "")
    add(24, r(POL, L1, KC, SZ, zstd2, "dam", "ie" if REFL else "", "s"))
    add(25, r(POL, L2, "ot", "ies" if REFL else ""))
    add(26, r(POL, L2, "am", "ies" if REFL else ""))

    if KC == "":
        raw27 = r(L5, "i", "e" if REFL else "", "s")
    else:
        raw27 = r(L1, {"k": "c", "g": "dz"}.get(KC, ""), "i", "e" if REFL else "", "s")
    slots["27_raw"] = raw27

    if not (REFL or a["pass"] or a["prespart"]):
        add(28, r(POL, L2, "ams"))
    if not (REFL or a["pass"]):
        add(29, r(a["_base_inf"], "s"))
    add(30, r(POL, L1, KC, "šan", "ās" if REFL else "a"))

    return slots, only3rd

# ---------- Group 2 ----------

def slots_group2(a):
    L1, L2, L3 = a["1"], a["2"], a["4"]
    POL, REFL = a["pol"], a["refl"]
    only3rd = (L3 == "only-3rd")
    is3rd = (L3 == "3rd")

    def r(*parts):
        return "".join(parts)

    slots = {}

    def add(n, main, alt=None):
        vals = [main]
        if alt:
            vals.append(alt)
        slots[n] = vals

    e_stem = "" if L2 == "ē" else "a"
    ea_stem = "a" if L2 == "ē" else "ā"

    if not only3rd:
        add(1, r(POL, L1, L2, "j", "os" if REFL else "u"), r(POL, L1, "u") if is3rd else None)
        add(2, r(POL, L1, L2, "jies" if REFL else ""), r(POL, L1, "i") if is3rd else None)
        add(4, r(POL, L1, L2, "jam", "ies" if REFL else ""), r(POL, L1, ea_stem, "m") if is3rd else None)
        add(5, r(POL, L1, L2, "jat", "ies" if REFL else ""), r(POL, L1, ea_stem, "t") if is3rd else None)
        add(6, r(POL, L1, L2, "j", "os" if REFL else "u"))
        add(7, r(POL, L1, L2, "ji", "es" if REFL else ""))
        add(9, r(POL, L1, L2, "jām", "ies" if REFL else ""))
        add(10, r(POL, L1, L2, "jāt", "ies" if REFL else ""))
        add(11, r(POL, L1, L2, "š", "os" if REFL else "u"))
        add(12, r(POL, L1, L2, "si", "es" if REFL else ""))
        add(14, r(POL, L1, L2, "sim", "ies" if REFL else ""))
        add(15, r(POL, L1, L2, "siet", "ies" if REFL else ""), r(POL, L1, L2, "sit", "ies" if REFL else ""))
        add(16, r(POL, L1, L2, "jies" if REFL else ""), r(POL, L1, "i") if is3rd else None)
        add(17, r(POL, L1, L2, "jiet", "ies" if REFL else ""), r(POL, L1, "iet") if is3rd else None)

    add(3, r(POL, L1, L2, "jas" if REFL else ""), r(POL, L1, e_stem) if is3rd else None)
    add(8, r(POL, L1, L2, "j", "ās" if REFL else "a"))
    add(13, r(POL, L1, L2, "s", "ies" if REFL else ""))

    add(18, r(POL, L1, L2, "jot", "ies" if REFL else ""), r(POL, L1, "ot") if is3rd else None)
    add(19, r(POL, L1, L2, "šot", "ies" if REFL else ""))
    add(20, r(POL, L1, L2, "t", "os" if REFL else "u"))

    add(21, r("jā", L1, L2, "jas" if REFL else ""), r("jā", L1, e_stem) if is3rd else None)
    add(22, r("jā", L1, L2, "jot", "ies" if REFL else ""), r("jā", L1, "ot") if is3rd else None)

    add(23, r(POL, L1, L2, "jošs"), r(POL, L1, "ošs") if is3rd else None)
    add(24, r(POL, L1, L2, "dam", "ie" if REFL else "", "s"))
    add(25, r(POL, L1, L2, "jot", "ies" if REFL else ""), r(POL, L1, "ot") if is3rd else None)
    add(26, r(POL, L1, L2, "jam", "ies" if REFL else ""), r(POL, L1, ea_stem, "m") if is3rd else None)

    slots["27_raw"] = r(L1, L2, "ji", "e" if REFL else "", "s")

    if not (REFL or a["pass"] or a["prespart"]):
        add(28, r(POL, L1, L2, "jams"), r(POL, L1, ea_stem, "ms") if is3rd else None)
    if not (REFL or a["pass"]):
        add(29, r(POL, L1, L2, "ts"))
    add(30, r(POL, L1, L2, "šan", "ās" if REFL else "a"))

    return slots, only3rd

# ---------- Group 3 ----------

def slots_group3(a):
    L1, L2, L3, L4 = a["1"], a["2"], a["4"], a["5"]
    POL, REFL, IRR1 = a["pol"], a["refl"], a["irr1"]
    STEM1 = a["irr"] if a["irr"] else r_join(L1, L4)
    only3rd = (L3 == "only-3rd")
    L3eff = "" if only3rd else L3

    def r(*parts):
        return "".join(parts)

    slots = {}

    def add(n, main, alt=None):
        vals = [main]
        if alt:
            vals.append(alt)
        slots[n] = vals

    def stem1_vowel():
        if L2 == "ē":
            return "a"
        return "ā" if IRR1 == "" else "a"

    def stem1_3sg_suffix():
        if L2 == "ē":
            return "as" if REFL else ""
        return ("ās" if REFL else "a") if IRR1 == "" else ""

    if not only3rd:
        add(1, r(POL, STEM1, "os" if REFL else "u"))
        add(2, r(POL, L1, L4, "i", "es" if REFL else ""))
        add(4, r(POL, STEM1, stem1_vowel(), "m", "ies" if REFL else ""))
        add(5, r(POL, STEM1, stem1_vowel(), "t", "ies" if REFL else ""))
        add(6, r(POL, L1, L3eff, L2, "j", "os" if REFL else "u"))
        add(7, r(POL, L1, L3eff, L2, "ji", "es" if REFL else ""))
        add(9, r(POL, L1, L3eff, L2, "jām", "ies" if REFL else ""))
        add(10, r(POL, L1, L3eff, L2, "jāt", "ies" if REFL else ""))
        add(11, r(POL, L1, L3eff, L2, "š", "os" if REFL else "u"))
        add(12, r(POL, L1, L3eff, L2, "si", "es" if REFL else ""))
        add(14, r(POL, L1, L3eff, L2, "sim", "ies" if REFL else ""))
        add(15, r(POL, L1, L3eff, L2, "siet", "ies" if REFL else ""), r(POL, L1, L3eff, L2, "sit", "ies" if REFL else ""))
        add(16, r(POL, L1, L4, "i", "es" if REFL else ""))
        add(17, r(POL, L1, L4, "iet", "ies" if REFL else ""))

    add(3, r(POL, STEM1, stem1_3sg_suffix()))
    add(8, r(POL, L1, L3eff, L2, "j", "ās" if REFL else "a"))
    add(13, r(POL, L1, L3eff, L2, "s", "ies" if REFL else ""))

    add(18, r(POL, STEM1, "ot", "ies" if REFL else ""))
    add(19, r(POL, L1, L3eff, L2, "šot", "ies" if REFL else ""))
    add(20, r(POL, L1, L3eff, L2, "t", "os" if REFL else "u"))

    add(21, r("jā", STEM1, stem1_3sg_suffix()))
    add(22, r("jā", STEM1, "ot", "ies" if REFL else ""))

    base_l1l4 = r(L1, L4)
    if STEM1 == base_l1l4 or STEM1 == "tek":
        add(23, r(POL, STEM1, "ošs"))
    else:
        add(23, r(POL, STEM1, "ošs"), r(POL, L1, L4, "ošs"))

    add(24, r(POL, L1, L3eff, L2, "dam", "ie" if REFL else "", "s"))
    add(25, r(POL, STEM1, "ot", "ies" if REFL else ""))

    if STEM1 == "sēž":
        add(26, r(POL, STEM1, stem1_vowel(), "m", "ies" if REFL else ""), r(POL, "sēdam", "ie" if REFL else "", "s"))
    else:
        add(26, r(POL, STEM1, stem1_vowel(), "m", "ies" if REFL else ""))

    slots["27_raw"] = r(L1, L3eff, L2, "ji", "e" if REFL else "", "s")

    if STEM1 == "sēž":
        add(28, r(POL, STEM1, stem1_vowel(), "ms"), r(POL, "sēdams"))
    else:
        add(28, r(POL, STEM1, stem1_vowel(), "ms"))

    if not (REFL or a["pass"] or a["prespart"]):
        pass  # slot 28 handled above; group 3 has no separate "présent passif" suppression var used here beyond refl/pass/prespart — matches table's generic rule
    if not (REFL or a["pass"]):
        add(29, r(POL, L1, L3eff, L2, "ts"))
    add(30, r(POL, L1, L3eff, L2, "šan", "ās" if REFL else "a"))

    return slots, only3rd

def r_join(*parts):
    return "".join(parts)

# ---------- Definitions / roles ----------

PERSON_LABELS = {
    "1sg": "Première personne du singulier",
    "2sg": "Deuxième personne du singulier",
    "3sg": "Troisième personne du singulier",
    "1pl": "Première personne du pluriel",
    "2pl": "Deuxième personne du pluriel",
    "3pl": "Troisième personne du pluriel",
}
ALL6 = ["1sg", "2sg", "3sg", "1pl", "2pl", "3pl"]

# (slot, mood label with article, persons this slot covers for that mood)
ROLE_TABLE = [
    (1, "l’indicatif présent", ["1sg"]),
    (2, "l’indicatif présent", ["2sg"]),
    (3, "l’indicatif présent", ["3sg", "3pl"]),
    (4, "l’indicatif présent", ["1pl"]),
    (5, "l’indicatif présent", ["2pl"]),
    (6, "l’indicatif passé", ["1sg"]),
    (7, "l’indicatif passé", ["2sg"]),
    (8, "l’indicatif passé", ["3sg", "3pl"]),
    (9, "l’indicatif passé", ["1pl"]),
    (10, "l’indicatif passé", ["2pl"]),
    (11, "l’indicatif futur", ["1sg"]),
    (12, "l’indicatif futur", ["2sg"]),
    (13, "l’indicatif futur", ["3sg", "3pl"]),
    (14, "l’indicatif futur", ["1pl"]),
    (14, "l’impératif", ["1pl"]),
    (15, "l’indicatif futur", ["2pl"]),
    (16, "l’impératif", ["2sg"]),
    (17, "l’impératif", ["2pl"]),
    # Slots 18-22 are non-person-marked in the conjugation table and are
    # therefore handled below as non-personal definitions.
]

NON_PERSONAL = [
    # Non-person-marked moods / constructions
    (18, "médiatif présent", lambda a: True),
    (19, "médiatif futur", lambda a: True),
    (20, "conditionnel présent", lambda a: True),
    (21, "débitif", lambda a: True),
    (22, "subjonctif du débitif", lambda a: a["pol"] == ""),
    # (slot, label, condition_fn(a) -> bool "should generate")
    (23, "participe présent actif 1 (adjectival)", lambda a: not a["refl"]),
    (24, "participe présent actif 2 (adverbial)", lambda a: True),
    (25, "participe présent actif 3 (adverbial)", lambda a: True),
    (26, "participe présent actif 4 (objectival)", lambda a: True),
    (28, "participe présent passif", lambda a: not (a["refl"] or a["pass"] or a["prespart"])),
    (29, "participe passé passif", lambda a: not (a["refl"] or a["pass"])),
    (30, "nom verbal", lambda a: True),
]

def de_article(label):
    """'de' + label with French elision (de + le -> du, de + l' -> de l'...)."""
    if label.startswith("l’"):
        return "de " + label
    if label.startswith("le "):
        return "du " + label[3:]
    if label.startswith("la "):
        return "de la " + label[3:]
    return "de " + label

def build_definitions(slots, only3rd, a, base_inf):
    forms = defaultdict(list)

    for slot, mood_label, persons in ROLE_TABLE:
        if slot == 22 and a["pol"] != "":
            continue
        vals = slots.get(slot)
        if not vals:
            continue  # slot suppressed ("—") for this verb
        for person in persons:
            if only3rd and person not in ("3sg", "3pl") and mood_label in (
                "l’indicatif présent", "l’indicatif passé", "l’indicatif futur", "l’impératif"
            ):
                continue
            for word in vals:
                definition = f"''{PERSON_LABELS[person]} {de_article(mood_label)} de''"
                forms[word].append(definition)

    for slot, label, cond in NON_PERSONAL:
        if not cond(a):
            continue
        vals = slots.get(slot)
        if not vals:
            continue
        for word in vals:
            definition = f"''{label[0].upper() + label[1:]} de''"
            forms[word].append(definition)

    # Participe passé actif = pol + raw slot 27 (pol not baked into the raw slot)
    raw27 = slots.get("27_raw")
    if raw27:
        word27 = a["pol"] + raw27
        forms[word27].append("''Participe passé actif de''")

    # Infinitif négatif — only from a positive verb's page
    if a["pol"] == "":
        neg_inf = "ne" + base_inf
        forms[neg_inf].append("''Infinitif négatif de''")

    return forms

# ---------- Page plumbing ----------

def base_infinitive_from_title(title):
    # mirrors {{gsub|{{PAGENAME}}|letton/|}}
    return title.split("/")[-1]

def handle_page(page):
    lines = page.text.splitlines()
    if not lines or not lines[0].startswith("{{lv-conj"):
        print("Page invalide : le modèle lv-conj n’est pas sur la première ligne.")
        return

    a = parse_lv_conj(lines[0])
    group = a["3"]
    if group not in ("1", "2", "3"):
        print(f"Groupe invalide ou manquant : {group!r}")
        return

    base_inf = base_infinitive_from_title(page.title())
    a["_base_inf"] = base_inf

    if group == "1":
        slots, only3rd = slots_group1(a)
    elif group == "2":
        slots, only3rd = slots_group2(a)
    else:
        slots, only3rd = slots_group3(a)

    forms = build_definitions(slots, only3rd, a, base_inf)
    makepages(base_inf, forms)

def makepages(base_inf, forms):
    for form, definitions in forms.items():
        if not form:
            continue
        lines = [
            "== {{langue|lv}} ==",
            "=== {{S|verbe|lv|flexion}} ===",
            f"'''{form}''' {{{{pron||lv}}}}",
        ]
        for definition in definitions:
            lines.append(f"# {definition} {{{{lien|{base_inf}|lv}}}}.")
            lines.append("#* {{exemple|lang=lv}}")

        page = pwb.Page(site, form)
        if not page.exists():
            page.text = "\n".join(lines)
            #print(page.text)
            page.save("Création d’une forme de verbe en letton")

# entry
handle_page(testpage)
