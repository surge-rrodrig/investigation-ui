"""Export the app, the pipeline, the Suspicious Workers Investigation app and the Wording component from Hex and unpack them for reading.

Usage: python3 projects/sync.py

Writes, for each project (app, pipeline, suspicious, wording, settings):
  projects/<name>.yaml          the draft, as `hex project export` gives it
  projects/<name>/NNN_<label>.<ext>   one file per cell, in notebook order
                                (.py code, .sql SQL, .md markdown, .yaml other)
  projects/<name>/INDEX.md      cell order, type, output name, app tab
and prints whether the draft differs from the published version.

The copies are for reading. Edits go through Hex (export, edit, import).
Files a previous sync wrote and this one does not are removed (tracked in
<name>/.manifest); nothing else in the folders is touched.
"""
import os
import re
import subprocess
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
HEX = os.path.expanduser("~/.local/bin/hex")
PROJECTS = {
    "app": "01a22ca3-68f5-73c8-a5c1-cc21c2d787a0",
    "pipeline": "01a233cd-4b50-709a-9960-ab00a4bec040",
    "suspicious": "01a2602e-745d-716e-826f-455d365939f1",
    "wording": "01a26576-6b39-7129-8f0f-33f286b28bb8",   # the component "Worker Investigation: Wording", imported by both apps
    "settings": "01a274bd-3a4f-774d-b561-2093863dbe48",  # the component "Worker Investigation: Settings" (draft; nothing imports it yet)
}
EXT = {"CODE": "py", "SQL": "sql", "MARKDOWN": "md"}
COMMENT = {"py": "#", "sql": "--"}


def export(project_id, version, out):
    env = dict(os.environ)
    with open(os.path.expanduser("~/.hex-token")) as f:
        env["HEX_CLI_LOGIN_TOKEN"] = f.read().strip()
    subprocess.run([HEX, "project", "export", project_id, "--hex-version", version,
                    "-o", out, "-q"], check=True, env=env)


def strip_version_id(text):
    return re.sub(r"^\s*sourceVersionId:.*$", "", text, count=1, flags=re.M)


def slug(label, n):
    s = re.sub(r"[^A-Za-z0-9]+", "_", label or "").strip("_").lower()
    return f"{n:03d}_{s[:60] or 'unlabeled'}"


def cell_tabs(doc):
    tabs = {}
    for tab in (doc.get("appLayout") or {}).get("tabs") or []:
        for row in tab.get("rows") or []:
            for col in row.get("columns") or []:
                for el in col.get("elements") or []:
                    if el.get("cellId"):
                        tabs.setdefault(el["cellId"], []).append(tab["name"])
    return tabs


def unpack(name, doc):
    folder = os.path.join(HERE, name)
    os.makedirs(folder, exist_ok=True)
    manifest = os.path.join(folder, ".manifest")
    old = set(open(manifest).read().split()) if os.path.exists(manifest) else set()
    tabs = cell_tabs(doc)
    written, index = [], [f"# {doc['meta']['title']}: cells in notebook order", "",
                          "| # | Type | Label | Output | App tab | File |", "|---|---|---|---|---|---|"]
    for n, cell in enumerate(doc["cells"], 1):
        ctype, cfg = cell["cellType"], cell.get("config") or {}
        label = cell.get("cellLabel") or ""
        ext = EXT.get(ctype, "yaml")
        fname = f"{slug(label, n)}.{ext}"
        out = cfg.get("resultVariableName") or cfg.get("name") or ""
        head = [f"Cell {n}: {label}", f"type {ctype}, cellId {cell['cellId']}"]
        if out:
            head.append(f"output {out}")
        if tabs.get(cell["cellId"]):
            head.append("app tab: " + ", ".join(sorted(set(tabs[cell["cellId"]]))))
        if ext in COMMENT:
            body = "\n".join(f"{COMMENT[ext]} {h}" for h in head) + "\n\n" + (cfg.get("source") or "")
        elif ext == "md":
            body = "<!-- " + " | ".join(head) + " -->\n\n" + (cfg.get("source") or "")
        else:
            body = "\n".join(f"# {h}" for h in head) + "\n" + yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True)
        with open(os.path.join(folder, fname), "w") as f:
            f.write(body if body.endswith("\n") else body + "\n")
        written.append(fname)
        tab = ", ".join(sorted(set(tabs.get(cell["cellId"], []))))
        index.append(f"| {n} | {ctype} | {label.replace('|', '/')} | {out} | {tab} | [{fname}]({fname}) |")
    with open(os.path.join(folder, "INDEX.md"), "w") as f:
        f.write("\n".join(index) + "\n")
    for stale in sorted(old - set(written)):
        path = os.path.join(folder, stale)
        if os.path.isfile(path):
            os.remove(path)
    with open(manifest, "w") as f:
        f.write("\n".join(written) + "\n")
    return len(written), len(old - set(written))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        for name, pid in PROJECTS.items():
            draft, pub = os.path.join(tmp, "draft.yaml"), os.path.join(tmp, "pub.yaml")
            export(pid, "draft", draft)
            try:
                export(pid, "latest", pub)
                p_text = open(pub).read()
            except subprocess.CalledProcessError:
                p_text = None      # never published
            d_text = open(draft).read()
            with open(os.path.join(HERE, f"{name}.yaml"), "w") as f:
                f.write(d_text)
            n, gone = unpack(name, yaml.safe_load(d_text))
            state = ("HAS NEVER BEEN PUBLISHED" if p_text is None else "matches the published version"
                     if strip_version_id(d_text) == strip_version_id(p_text) else "HAS UNPUBLISHED CHANGES")
            print(f"{name}: {n} cells, {gone} stale files removed; draft {state}")


if __name__ == "__main__":
    sys.exit(main())
