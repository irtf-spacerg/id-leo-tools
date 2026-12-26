#!/usr/bin/env python3
"""Validate data/tools/*.yaml and build the static site into public/.

Usage:
    python scripts/build_site.py            # validate + build public/
    python scripts/build_site.py --check    # validate only (CI on merge requests)
    python scripts/build_site.py --artifact FILE  # also emit a body-only preview page
    python scripts/build_site.py --write-guidance  # copy data/guidance.yaml into the docs
"""
import argparse
import csv
import datetime
import json
import re
import shutil
import sys
import textwrap
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT / "data" / "tools"
TEMPLATE = ROOT / "site" / "template.html"
STATIC = ROOT / "site" / "static"
PUBLIC = ROOT / "public"
GUIDANCE = ROOT / "data" / "guidance.yaml"
ENTRY_TEMPLATE = ROOT / "data" / "TEMPLATE.yaml"
DATA_README = ROOT / "data" / "README.md"

CLASSES = {
    "Simulator", "Emulator", "Testbed", "In-orbit platform", "Dataset",
    "Measurement resource", "Implementation", "Library", "Design tool", "Visualizer",
    "Research platform",
    "Meta-resource", "Commercial / service", "Unresolved", "Other",
}
# Earlier class names. Submissions that use them validate, with a warning, and
# are published under the new name.
RENAMED_CLASSES = {"Dataset / data": "Dataset", "Measurement": "Measurement resource"}
DOMAINS = {
    "LEO", "Deep space / DTN", "IoT", "NTN-5G", "GEO / DVB", "Optical",
    "Orbital compute", "Ground segment", "Orbits / astro", "Security",
    "Transport", "Other",
}
REAL_STACK = {"yes", "no", "partial", "na"}
SOURCES = {"dagstuhl", "sweep", "community"}
REQUIRED = ["name", "class", "subtype", "domains", "url"]
# Fields dropped from the schema. Submissions written against the old template
# still validate, with a warning, but the values are not published.
RETIRED = {
    "maintenance": "last_activity and activity_detail",
    "maintenance_detail": "last_activity and activity_detail",
    "dynamics": "technical_description",
    "layers": "technical_description",
}

# yaml key -> key expected by the site's JavaScript
JS_KEYS = {
    "name": "name", "class": "cls", "class_detail": "clsRaw", "subtype": "sub",
    "domains": "dom", "domain_detail": "domRaw",
    "technical_description": "tech", "real_stack": "real", "real_stack_detail": "realRaw",
    "scale": "scale", "inputs": "inp", "outputs": "out", "language": "lang",
    "license": "lic", "activity_detail": "actRaw",
    "last_activity": "last", "url": "url", "publication": "pub",
    "contact": "contact", "notes": "notes", "source": "src",
    "added": "added", "verified": "verified",
}
CSV_COLUMNS = [k for k in JS_KEYS if k != "domains"]


def _json_for_script(obj):
    """Serialise for embedding inside an inline <script> element.

    Escaping only "</" is not enough. An unbalanced "<!--" followed anywhere
    later by "<script" drives the HTML tokeniser into script-data-double-escaped
    state, in which the closing </script> no longer terminates the element and
    the rest of the document is swallowed into the script; the page then renders
    with no data and no console error. Escaping <, > and & removes every way out
    of the script context, and the two Unicode line terminators are escaped for
    parsers older than ES2019. All four are legal inside a JSON string.
    """
    out = json.dumps(obj, ensure_ascii=False)
    for ch, esc in (("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026"),
                    ("\u2028", "\\u2028"), ("\u2029", "\\u2029")):
        out = out.replace(ch, esc)
    return out


def _csv_safe(v):
    """Neutralise spreadsheet formula injection on export."""
    if v is None:
        return ""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return v
    s = str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s


def load_tools():
    errors, tools = [], []
    files = sorted(TOOLS_DIR.glob("*.yaml"))
    if not files:
        errors.append(f"no YAML files found in {TOOLS_DIR}")
    names = {}
    for f in files:
        try:
            rec = yaml.safe_load(f.read_text())
        except yaml.YAMLError as e:
            errors.append(f"{f.name}: YAML parse error: {e}")
            continue
        if not isinstance(rec, dict):
            errors.append(f"{f.name}: expected a mapping")
            continue
        for k in REQUIRED:
            if not rec.get(k):
                errors.append(f"{f.name}: missing required field '{k}'")
        if rec.get("class") in RENAMED_CLASSES:
            new = RENAMED_CLASSES[rec["class"]]
            print(f"warning: {f.name}: class '{rec['class']}' is now '{new}'", file=sys.stderr)
            rec["class"] = new
        if rec.get("class") and rec["class"] not in CLASSES:
            errors.append(f"{f.name}: unknown class '{rec['class']}'")
        # The url is rendered as a live href, so the scheme is not cosmetic:
        # 'javascript:' here becomes a clickable script on the published page.
        url = str(rec.get("url") or "")
        if url and not url.lower().startswith(("http://", "https://")):
            errors.append(f"{f.name}: url must be absolute http(s), got '{url}'")
        doms = rec.get("domains") or []
        if not isinstance(doms, list):
            errors.append(f"{f.name}: 'domains' must be a list")
        else:
            for d in doms:
                if d not in DOMAINS:
                    errors.append(f"{f.name}: unknown domain '{d}'")
        for field, allowed in [("real_stack", REAL_STACK), ("source", SOURCES)]:
            v = rec.get(field)
            if v is not None and str(v) not in allowed:
                errors.append(f"{f.name}: '{field}' must be one of {sorted(allowed)}, got '{v}'")
        n = rec.get("name")
        if n in names:
            errors.append(f"{f.name}: duplicate tool name '{n}' (also in {names[n]})")
        names[n] = f.name
        for k in sorted(set(RETIRED) & set(rec)):
            print(f"warning: {f.name}: ignoring the retired field '{k}'; "
                  f"use {RETIRED[k]}", file=sys.stderr)
        unknown = set(rec) - set(JS_KEYS) - set(RETIRED)
        if unknown:
            errors.append(f"{f.name}: unknown fields {sorted(unknown)}")
        tools.append(rec)
    return tools, errors


def load_guidance():
    """Read data/guidance.yaml and check that it covers every class once."""
    g = yaml.safe_load(GUIDANCE.read_text())
    for k, v in g.items():
        if isinstance(v, str):
            continue
        listed = [c for group in v["by_class"] for c in group["classes"]]
        if sorted(listed) != sorted(CLASSES):
            raise SystemExit(f"data/guidance.yaml: {k}: every class must be listed exactly "
                             f"once; check {sorted(set(listed) ^ CLASSES) or 'the repeated classes'}")
    return g


def guidance_docs(g):
    """Return {path: text} for the files that repeat the guidance."""
    samples = {"technical_description": "What the resource does and how it works",
               "scale": "Largest scale demonstrated",
               "inputs": "Data or configuration taken",
               "outputs": "Data or results produced"}
    fields = {k: (g[k], []) if isinstance(g[k], str) else
              (g[k]["general"], [(", ".join(x["classes"]), x["text"]) for x in g[k]["by_class"]])
              for k in samples}

    def comment(text, indent=""):
        return textwrap.wrap(text, 78, initial_indent="# " + indent,
                             subsequent_indent="#   " + indent,
                             break_long_words=False, break_on_hyphens=False)

    lines, md = [], []
    for k, (general, groups) in fields.items():
        lines += comment(general)
        md.append(f"- `{k}`: {general}")
        for classes, text in groups:
            lines += comment(f"- {classes}: {text}")
            md.append(f"  - {classes}: {text}")
        lines.append(f"{k}: {samples[k]}")

    md = [w for line in md for w in textwrap.wrap(
        line, 78, subsequent_indent=" " * (len(line) - len(line.lstrip()) + 2),
        break_long_words=False, break_on_hyphens=False)]

    out = {}
    for path, start, end, body in (
            (ENTRY_TEMPLATE, "# --- from guidance.yaml ---", "# --- end of guidance.yaml ---", lines),
            (DATA_README, "<!-- from guidance.yaml -->", "<!-- end of guidance.yaml -->", md)):
        text = path.read_text()
        pattern = re.compile(re.escape(start) + r"\n.*?" + re.escape(end), re.S)
        if len(pattern.findall(text)) != 1:
            raise SystemExit(f"{path.name}: the guidance markers were not found")
        out[path] = pattern.sub(lambda m: "\n".join([start, *body, end]), text)
    return out


def to_js(rec):
    out = {}
    for yk, jk in JS_KEYS.items():
        v = rec.get(yk)
        if v is None:
            continue
        out[jk] = v if yk == "domains" else str(v)
    out.setdefault("clsRaw", out.get("cls", ""))
    out.setdefault("domRaw", "; ".join(out.get("dom", [])))
    out.setdefault("real", "na")
    out.setdefault("last", "")
    out.setdefault("src", "community")
    for k in ("contact", "pub", "notes", "sub", "lang", "lic"):
        out.setdefault(k, "")
    return out


def fill_placeholders(text, cfg, n_tools):
    return (text
            .replace("__MAINTAINER_EMAIL__", cfg["maintainer_email"])
            .replace("__REPO_URL__", cfg["repo_url"])
            .replace("__BUILD_DATE__", datetime.date.today().isoformat()))


def head_html(cfg, n_tools):
    title = cfg["site_title"]
    desc = cfg.get("description", "").replace("{n}", str(n_tools))
    pages = cfg.get("pages_url", "").rstrip("/") + "/"
    og_img = pages + "static/og.png"
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{pages}">
<link rel="icon" type="image/png" href="static/favicon.png">
<link rel="apple-touch-icon" href="static/favicon.png">
<meta name="theme-color" content="#F6F7F9" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0F131B" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{title}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{pages}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{og_img}">
"""


def build(tools, cfg, guidance, artifact_out=None):
    rows = [to_js(r) for r in sorted(tools, key=lambda r: r["name"].lower())]
    data_js = _json_for_script(rows)
    body = fill_placeholders(TEMPLATE.read_text(), cfg, len(rows))
    PLACEHOLDER = "const DATA = /*__DATA__*/[];"
    # Assert on the substitution: without this a renamed placeholder publishes
    # a page with an empty dataset and no error anywhere.
    if PLACEHOLDER not in body:
        raise SystemExit("site/template.html: the data placeholder line was not "
                         f"found; it must match exactly {PLACEHOLDER!r}")
    body = body.replace(PLACEHOLDER, f"const DATA = {data_js};")
    PLACEHOLDER = "const GUIDANCE = /*__GUIDANCE__*/{};"
    if PLACEHOLDER not in body:
        raise SystemExit("site/template.html: the guidance placeholder line was not "
                         f"found; it must match exactly {PLACEHOLDER!r}")
    body = body.replace(PLACEHOLDER, f"const GUIDANCE = {_json_for_script(guidance)};")

    PUBLIC.mkdir(exist_ok=True)
    (PUBLIC / "data").mkdir(exist_ok=True)
    if STATIC.is_dir():
        shutil.copytree(STATIC, PUBLIC / "static", dirs_exist_ok=True)
    page = ("<!doctype html>\n<html lang=\"en\">\n<head>\n"
            + head_html(cfg, len(rows))
            + "</head>\n<body>\n" + body + "\n</body>\n</html>\n")
    (PUBLIC / "index.html").write_text(page)

    (PUBLIC / "data" / "tools.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=1))
    with (PUBLIC / "data" / "tools.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(CSV_COLUMNS + ["domains"])
        for r in sorted(tools, key=lambda r: r["name"].lower()):
            w.writerow([_csv_safe(r.get(c, "")) for c in CSV_COLUMNS] +
                       [_csv_safe("; ".join(r.get("domains") or []))])

    if artifact_out:
        Path(artifact_out).write_text(
            f"<title>{cfg['site_title']}</title>\n" + body)
    print(f"built public/ with {len(rows)} tools")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="validate only")
    ap.add_argument("--artifact", help="also write a body-only preview page to this path")
    ap.add_argument("--write-guidance", action="store_true",
                    help="update TEMPLATE.yaml and README.md from data/guidance.yaml")
    args = ap.parse_args()

    guidance = load_guidance()
    docs = guidance_docs(guidance)
    if args.write_guidance:
        for path, text in docs.items():
            path.write_text(text)
        print("guidance written to " + ", ".join(p.name for p in docs))
        return

    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    tools, errors = load_tools()
    errors += [f"{p.name}: differs from data/guidance.yaml; run "
               "python scripts/build_site.py --write-guidance"
               for p, text in docs.items() if p.read_text() != text]
    if errors:
        print(f"{len(errors)} validation error(s):", file=sys.stderr)
        for e in errors:
            print("  -", e, file=sys.stderr)
        sys.exit(1)
    print(f"{len(tools)} tool records validated")
    if not args.check:
        build(tools, cfg, guidance, artifact_out=args.artifact)


if __name__ == "__main__":
    main()
