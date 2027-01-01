#!/usr/bin/env python3
"""Apply the read-only slug-audit fixes to a cedwyn-forensic checkout.

Fixes:
1. ICO assessment slug ico -> information-commissioners-office (apex /forensic/ico/ is shadowed).
2. Webapp slot aligned to the current site registry: 38 of 71 (was 39 of 59).
3. Mirror: fa.js base-aware for /forensic/ and /cedwyn-forensic/; relative CHANGELOG links.
4. Metadata: VERSION 1.6.0, data.json / section.json / catalogue-records.json / slice / central.
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "repo").resolve()
OLD_SLUG = "ico"
NEW_SLUG = "information-commissioners-office"
NEW_VERSION = "1.6.0"
TODAY = "2027-01-01"
NEW_SLOT, NEW_OF = 38, 71


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


def write(p, text):
    (ROOT / p).write_text(text, encoding="utf-8")


# 1. ICO slug: move page and journal directories.
if (ROOT / OLD_SLUG).is_dir():
    if (ROOT / NEW_SLUG).exists():
        raise SystemExit(f"{NEW_SLUG} already exists")
    shutil.move(str(ROOT / OLD_SLUG), str(ROOT / NEW_SLUG))
if (ROOT / "journal" / OLD_SLUG).is_dir():
    shutil.move(str(ROOT / "journal" / OLD_SLUG), str(ROOT / "journal" / NEW_SLUG))

# 2/3. HTML edits.
for path in sorted(ROOT.glob("**/*.html")):
    rel = path.relative_to(ROOT).as_posix()
    if rel.startswith(".github/"):
        continue
    t = path.read_text(encoding="utf-8")
    orig = t
    # Slot alignment (webapp 38 of 71).
    t = t.replace("39 of 59", f"{NEW_SLOT} of {NEW_OF}")
    t = t.replace('data-parcel-slot="39" data-parcel-of="59"',
                  f'data-parcel-slot="{NEW_SLOT}" data-parcel-of="{NEW_OF}"')
    # Cache-bust the changed fa.js.
    t = re.sub(r"fa\.js\?v=[0-9.]+", f"fa.js?v={NEW_VERSION}", t)
    # Relative Changelog links (index at root, pages one level down).
    if rel == "index.html":
        t = t.replace('href="/forensic/CHANGELOG.md"', 'href="CHANGELOG.md"')
        t = t.replace("Forensic Assessments v1.5.0 · webapp 38 of 71",
                      f"Forensic Assessments v{NEW_VERSION} · webapp {NEW_SLOT} of {NEW_OF}")
        t = t.replace('<a class="t" href="ico/">', f'<a class="t" href="{NEW_SLUG}/">')
    else:
        t = t.replace('href="/forensic/CHANGELOG.md"', 'href="../CHANGELOG.md"')
    # Journal index and the moved ICO journal.
    if rel == "journal/index.html":
        t = t.replace('<a href="ico/">', f'<a href="{NEW_SLUG}/">')
    if rel == f"journal/{NEW_SLUG}/index.html":
        t = t.replace('id="j-ico"', f'id="j-{NEW_SLUG}"')
        t = t.replace('href="/forensic/ico/"', f'href="/forensic/{NEW_SLUG}/"')
    if t != orig:
        path.write_text(t, encoding="utf-8")

write("fa.css", read("fa.css").replace("Cedwyn webapp 39 of 59", f"Cedwyn webapp {NEW_SLOT} of {NEW_OF}", 1))

# 3. fa.js: base-aware for apex /forensic/ and mirror /cedwyn-forensic/.
fa = read("fa.js")
old_header = "/* Forensic Assessments v1.4.1 — directory controls, activity journal and catalogue identity. */"
new_header = "/* Forensic Assessments v1.6.0 — directory controls, activity journal and catalogue identity. */"
assert old_header in fa, "fa.js header not found"
fa = fa.replace(old_header, new_header)

old_journal = (
    "/* Forensic Assessments v1.2.0 - activity journal: each institution page shows its journal section from /forensic/journal/. - Sion's Tab agent */\n"
    "(function(){\"use strict\";\n"
    "  var m=location.pathname.match(/^\\/forensic\\/([a-z0-9-]+)\\/?$/),main=document.querySelector(\"main.faw\");if(!main)return;\n"
    "  if(!m){if(/^\\/forensic\\/?$/.test(location.pathname)&&!document.getElementById(\"fj-link\")){var p=document.createElement(\"p\");p.id=\"fj-link\";p.className=\"fa-reading\";p.innerHTML='<a href=\"/forensic/journal/\">Activity journal</a>: dated entries with links to the corresponding emails and saved page copies.';var h=main.querySelector(\"h1\");if(h&&h.parentNode)h.parentNode.insertBefore(p,h.nextSibling);else main.insertBefore(p,main.firstChild);}return;}\n"
    "  var slug=m[1];if(slug===\"journal\")return;\n"
    "  var box=document.createElement(\"section\");box.id=\"journal\";box.innerHTML='<h2>Activity journal</h2><p class=\"fa-kicker\"><a href=\"/forensic/journal/'+slug+'/\">Open the full journal for this institution</a></p>';\n"
    "  var since=document.getElementById(\"since\"),tgt=since?(since.closest&&since.closest(\".cwl-s\"))||since:null;box.className=\"fj-box\";if(tgt&&tgt.parentNode)tgt.parentNode.insertBefore(box,tgt);else main.appendChild(box);\n"
    "  if(!window.fetch||!window.DOMParser)return;\n"
    "  fetch(\"/forensic/journal/\"+slug+\"/\",{credentials:\"same-origin\"}).then(function(r){return r.ok?r.text():\"\";}).then(function(t){"
)
new_journal = (
    "/* Forensic Assessments v1.6.0 - activity journal: each institution page shows its journal section from <base>/journal/ on both /forensic/ and /cedwyn-forensic/. */\n"
    "(function(){\"use strict\";\n"
    "  var m=location.pathname.match(/^\\/(forensic|cedwyn-forensic)\\/([a-z0-9-]+)\\/?$/),base=m?\"/\"+m[1]+\"/\":null,main=document.querySelector(\"main.faw\");if(!main)return;\n"
    "  if(!m){var site=location.pathname.match(/^\\/(forensic|cedwyn-forensic)\\/?$/);if(site&&!document.getElementById(\"fj-link\")){var sbase=\"/\"+site[1]+\"/\";var p=document.createElement(\"p\");p.id=\"fj-link\";p.className=\"fa-reading\";p.innerHTML='<a href=\"'+sbase+'journal/\">Activity journal</a>: dated entries with links to the corresponding emails and saved page copies.';var h=main.querySelector(\"h1\");if(h&&h.parentNode)h.parentNode.insertBefore(p,h.nextSibling);else main.insertBefore(p,main.firstChild);}return;}\n"
    "  var slug=m[2];if(slug===\"journal\")return;\n"
    "  var box=document.createElement(\"section\");box.id=\"journal\";box.innerHTML='<h2>Activity journal</h2><p class=\"fa-kicker\"><a href=\"'+base+'journal/'+slug+'/\">Open the full journal for this institution</a></p>';\n"
    "  var since=document.getElementById(\"since\"),tgt=since?(since.closest&&since.closest(\".cwl-s\"))||since:null;box.className=\"fj-box\";if(tgt&&tgt.parentNode)tgt.parentNode.insertBefore(box,tgt);else main.appendChild(box);\n"
    "  if(!window.fetch||!window.DOMParser)return;\n"
    "  fetch(base+\"journal/\"+slug+\"/\",{credentials:\"same-origin\"}).then(function(r){return r.ok?r.text():\"\";}).then(function(t){"
)
assert old_journal in fa, "journal block not found"
fa = fa.replace(old_journal, new_journal)

old_cat_start = (
    "/* Forensic Assessments v1.4.0 — publish the permanent catalogue identity and SemVer on each assessed institution page. */\n"
    "(function () {\n"
    "  \"use strict\";\n"
    "  var match = location.pathname.match(/^\\/forensic\\/([a-z0-9-]+)\\/?$/);\n"
    "  if (!match || match[1] === \"journal\") return;\n"
    "  var main = document.querySelector(\"main.faw\");\n"
    "  var kicker = main && main.querySelector(\".fa-kicker\");\n"
    "  if (!kicker || document.getElementById(\"fa-catalogue-ref\")) return;\n"
    "  fetch(\"/forensic/data.json\", { credentials: \"same-origin\", cache: \"no-cache\" })\n"
    "    .then(function (response) { if (!response.ok) throw new Error(\"Directory unavailable\"); return response.json(); })\n"
    "    .then(function (directory) {\n"
    "      var record = (directory.institutions || []).filter(function (item) {\n"
    "        return item.slug === match[1] && item.kind === \"assessed\";\n"
    "      })[0];\n"
)
new_cat_start = (
    "/* Forensic Assessments v1.6.0 — publish the permanent catalogue identity and SemVer on each assessed institution page, on both /forensic/ and /cedwyn-forensic/. */\n"
    "(function () {\n"
    "  \"use strict\";\n"
    "  var match = location.pathname.match(/^\\/(forensic|cedwyn-forensic)\\/([a-z0-9-]+)\\/?$/);\n"
    "  if (!match || match[2] === \"journal\") return;\n"
    "  var base = \"/\" + match[1] + \"/\";\n"
    "  var main = document.querySelector(\"main.faw\");\n"
    "  var kicker = main && main.querySelector(\".fa-kicker\");\n"
    "  if (!kicker || document.getElementById(\"fa-catalogue-ref\")) return;\n"
    "  fetch(base + \"data.json\", { credentials: \"same-origin\", cache: \"no-cache\" })\n"
    "    .then(function (response) { if (!response.ok) throw new Error(\"Directory unavailable\"); return response.json(); })\n"
    "    .then(function (directory) {\n"
    "      var record = (directory.institutions || []).filter(function (item) {\n"
    "        return item.slug === match[2] && item.kind === \"assessed\";\n"
    "      })[0];\n"
)
assert old_cat_start in fa, "catalogue block start not found"
fa = fa.replace(old_cat_start, new_cat_start)
old_link = '      link.href = "/catalogue/?id=" + encodeURIComponent(record.catalogue_id);'
new_link = '      link.href = record.catalogue_url || ("https://bucklerfamily.estate/catalogue/?id=" + encodeURIComponent(record.catalogue_id));'
assert old_link in fa, "catalogue link not found"
fa = fa.replace(old_link, new_link)
write("fa.js", fa)

# 4. Metadata.
data = json.loads(read("data.json"))
data["version"] = NEW_VERSION
data["updated"] = TODAY
data["slot"] = NEW_SLOT
data["of"] = NEW_OF
ico_found = False
for item in data["institutions"]:
    if item.get("slug") == OLD_SLUG:
        item["slug"] = NEW_SLUG
        ico_found = True
assert ico_found, "ICO institution not found in data.json"
write("data.json", json.dumps(data, ensure_ascii=False, indent=2) + "\n")

section = json.loads(read("section.json"))
section["slot"] = NEW_SLOT
section["of"] = NEW_OF
section["version"] = NEW_VERSION
write("section.json", json.dumps(section, ensure_ascii=False, indent=1) + "\n")

register = json.loads(read("data/catalogue-records.json"))
register["updated"] = TODAY
rec_found = False
for rec in register["records"]:
    if rec.get("id") == "FA-0012" or rec.get("slug") == OLD_SLUG:
        rec["slug"] = NEW_SLUG
        rec["page"] = f"/forensic/{NEW_SLUG}/"
        rec["source_path"] = f"{NEW_SLUG}/index.html"
        rec["public_url"] = f"https://bucklerfamily.estate/forensic/{NEW_SLUG}/"
        d = rec.get("data", {})
        d["institution_slug"] = NEW_SLUG
        d["source_path"] = f"{NEW_SLUG}/index.html"
        d["public_url"] = f"https://bucklerfamily.estate/forensic/{NEW_SLUG}/"
        rec_found = True
assert rec_found, "FA-0012 record not found"
write("data/catalogue-records.json", json.dumps(register, ensure_ascii=False, indent=2) + "\n")

central = json.loads(read("data/central.json"))
institutions = central.get("institutions", {})
if OLD_SLUG in institutions:
    central["institutions"] = {
        (NEW_SLUG if k == OLD_SLUG else k): v for k, v in institutions.items()
    }
    write("data/central.json", json.dumps(central, ensure_ascii=False, indent=1) + "\n")

write("VERSION", NEW_VERSION + "\n")

sitemap = read("sitemap.xml")
sitemap = sitemap.replace(f"https://bucklerfamily.estate/forensic/{OLD_SLUG}/",
                          f"https://bucklerfamily.estate/forensic/{NEW_SLUG}/")
sitemap = sitemap.replace("<lastmod>2026-12-27</lastmod>", f"<lastmod>{TODAY}</lastmod>")
write("sitemap.xml", sitemap)

changelog = read("CHANGELOG.md")
changelog = changelog.replace("# Changelog — Forensic Assessments (webapp 39 of 59)",
                              f"# Changelog — Forensic Assessments (webapp {NEW_SLOT} of {NEW_OF})", 1)
entry = f"""## [{NEW_VERSION}] - {TODAY}
### Fixed
- **ICO page reachable on apex.** The assessment slug changes from `ico` to `information-commissioners-office` because the apex router sends `/forensic/ico/` (301) to the separate `/ico/` ICO complaints webapp. The FA-0012 catalogue ID, content and page version are unchanged; the journal page moves with it.
- **Mirror works.** `fa.js` now detects both `/forensic/` and `/cedwyn-forensic/` bases, fetches `data.json` and journal pages relative to that base, and builds journal links on the same base. The catalogue link uses the absolute catalogue URL recorded in `data.json`, so it reaches the catalogue from the mirror too.
- **Changelog link on both hosts.** Page links are now relative (`../CHANGELOG.md`, index `CHANGELOG.md`) instead of `/forensic/CHANGELOG.md`, which 404s on the github.io mirror.
- **Webapp slot aligned to the live registry.** Current slot is **{NEW_SLOT} of {NEW_OF}** (previously static 39 of 59): the site registry now lists Forensic Assessments at {NEW_SLOT} of {NEW_OF}, between That Old Chestnut (37) and Mr Wolf (39). The parcel-link widget (`data-parcel-slot`) and page/index footers now carry the same value.
### Changed
- `data.json`: `version` {NEW_VERSION}, `updated` {TODAY}, `slot` {NEW_SLOT}, `of` {NEW_OF}. `section.json`: `version` {NEW_VERSION}, `slot` {NEW_SLOT}, `of` {NEW_OF}. `data/catalogue-records.json` updated for the FA-0012 route; `data/slice.json` rebuilt; `data/central.json` key follows the slug.
- `fa.js` and its script query string bumped to {NEW_VERSION} so browsers fetch the fixed file.
### Preserved
- Every assessment's text, findings, page versions and FA-0001–FA-0064 identifiers are unchanged. Indicator labels remain our reading, not findings.
- Historical changelog entries are left as written.

"""
marker = "## [1.5.0] - 2026-12-27"
assert marker in changelog, "1.5.0 changelog marker not found"
changelog = changelog.replace(marker, entry + marker, 1)
write("CHANGELOG.md", changelog)

app_readme = read("APP-README.md")
app_readme = app_readme.replace("# Forensic Assessments — webapp 39 of 59",
                                f"# Forensic Assessments — webapp {NEW_SLOT} of {NEW_OF}")
app_readme = app_readme.replace("(slot 39 of 59)", f"(slot {NEW_SLOT} of {NEW_OF})")
app_readme = app_readme.replace(
    "- The webapp remains **39 of 59**, between That Old Chestnut (38) and Mr Wolf (40).",
    f"- The webapp remains **{NEW_SLOT} of {NEW_OF}**, between That Old Chestnut (37) and Mr Wolf (39).")
app_readme = re.sub(
    r"Version: 1\.5\.0 \(27 December 2026\)\..*$",
    (f"Version: {NEW_VERSION} (1 January 2027). Current webapp slot aligned to the live registry "
     f"({NEW_SLOT} of {NEW_OF}). The ICO assessment is served at `/forensic/{NEW_SLUG}/` because "
     "`/forensic/ico/` is redirected by the apex router to the separate `/ico/` complaints webapp; "
     "FA-0012 is unchanged. `fa.js` and Changelog links now work on the github.io mirror too. "
     "Directory data remains through 16 December 2026. See FLYWHEEL.md. See `CHANGELOG.md`."),
    app_readme, flags=re.S)
if not app_readme.endswith("\n"):
    app_readme += "\n"
write("APP-README.md", app_readme)

# Rebuild the federated slice from the edited data.
subprocess.run([sys.executable, str(ROOT / "tools" / "build_slice.py")], check=True, cwd=str(ROOT))

print("applied fixes to", ROOT, "version", NEW_VERSION, "slot", NEW_SLOT, "of", NEW_OF)
