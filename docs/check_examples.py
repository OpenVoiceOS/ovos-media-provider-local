#!/usr/bin/env python3
"""Compare the documentation with the source, without an import of the package."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []


def check(what, documented, source):
    print(f"compared {what}: {source}")
    if documented != source:
        errors.append(f"{what}: docs have {documented}, source has {source}")


def table_rows(text, header):
    lines = text.split(header, 1)[1].splitlines()[2:]
    rows = []
    for line in lines:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip("|").split("|")])
    return rows


readme = (ROOT / "README.md").read_text(encoding="utf-8")
library = (ROOT / "docs/library.md").read_text(encoding="utf-8")
search = (ROOT / "docs/search.md").read_text(encoding="utf-8")
provider = ast.parse((ROOT / "ovos_media_provider_local/__init__.py").read_text(encoding="utf-8"))
indexer = ast.parse((ROOT / "ovos_media_provider_local/indexer.py").read_text(encoding="utf-8"))
project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]

# config keys and defaults
defaults = {}
for node in ast.walk(provider):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        defaults[node.args[0].value] = node.args[1].value if len(node.args) > 1 else None
rows = {row[0].strip("`"): row[1] for row in table_rows(readme, "| Key | Default | Effect |")}
# `enabled` is read by the plugin loader of ovos-plugin-manager, not by this class
check("config keys", sorted(set(rows) - {"enabled"}), sorted(defaults))
for key, value in defaults.items():
    if value is not None:
        check(f"default of {key}", rows.get(key), f"`{value}`")

# the default directories
text = (ROOT / "ovos_media_provider_local/indexer.py").read_text(encoding="utf-8")
for variable, directory in re.findall(r'os\.environ\.get\("(XDG_\w+)"\) or os\.path\.expanduser\("([^"]+)"\)', text):
    check(f"default directory {variable}", f"`{variable}`, or `{directory}`" in readme, True)

# the JSON configuration example
entry_points = project["entry-points"]["opm.media.provider"]
for block in re.findall(r"```json\n(.*?)```", readme, re.S):
    providers = json.loads(block)["intents"]["ovos-ocp-pipeline-plugin"]["media_providers"]
    check("provider names in the JSON example", sorted(providers), sorted(entry_points))
    for config in providers.values():
        check("keys in the JSON example", sorted(set(config) - set(defaults)), [])
        for key, value in config.items():
            if defaults.get(key) is not None:
                check(f"JSON example value of {key}", value, defaults[key])

# install line
check("package name in the install line", f" {project['name']} " in readme, True)

# extensions and media types
sets = {node.targets[0].id: ast.literal_eval(node.value) for node in indexer.body
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Set)}
rows = {row[0]: row for row in table_rows(library, "| Type | Media type | Extensions |")}
for kind, name in (("audio", "AUDIO_EXTENSIONS"), ("video", "VIDEO_EXTENSIONS")):
    check(f"{kind} extensions", sorted(re.findall(r"`([^`]+)`", rows[kind][2])), sorted(sets[name]))

served = next(node for node in ast.walk(provider)
              if isinstance(node, ast.AnnAssign) and ast.unparse(node.target) == "SERVED_MEDIA")
check("served media types", sorted(row[1].strip("`") for row in rows.values()),
      sorted(element.attr for element in served.value.elts))
functions = {node.name: node for node in provider.body if isinstance(node, ast.FunctionDef)}
media_type = functions["_file_media_type"].body[-1].value
check("media type of the audio and video rows", [rows[kind][1].strip("`") for kind in ("audio", "video")],
      [media_type.body.attr, media_type.orelse.attr])

# score constants


def numbers(node):
    return [n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and type(n.value) is float]


weights = [n for n in numbers(functions["confidence"]) if n]
bonus = [n.right.value for n in ast.walk(functions["score_file"])
         if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add) and isinstance(n.right, ast.Constant)]
browse = [n.value.value for n in ast.walk(functions["score_file"])
          if isinstance(n, ast.Return) and isinstance(n.value, ast.Constant)]
rows = table_rows(search, "| Request | Score |")
check("artist weight", [float(v) for v in re.findall(r"times `([\d.]+)`", rows[0][1])], weights)
check("artist bonus", [float(re.search(r"`([\d.]+)` more", rows[1][1]).group(1))], bonus)
check("score without title and artist", [float(re.search(r"`([\d.]+)`", rows[2][1]).group(1))], browse)
limits = {n.func.id: [a.value for a in n.args if isinstance(a, ast.Constant)]
          for n in ast.walk(functions["score_file"])
          if isinstance(n, ast.Call) and ast.unparse(n.func) in ("min", "max")}
check("highest score with an artist match",
      [float(re.search(r"at most `([\d.]+)`", rows[1][1]).group(1))], limits["min"])
check("lowest score of an artist match without a title",
      [float(re.search(r"at least `([\d.]+)`", rows[1][1]).group(1))], limits["max"])
check("min_confidence that hides a request without title and artist",
      [float(re.search(r"`min_confidence`\s+is\s+above\s+`([\d.]+)`", search).group(1))], browse)

# the Python example and the signature
for block in re.findall(r"```python\n(.*?)```", search, re.S):
    tree = ast.parse(block)
    classes = {node.name for node in provider.body if isinstance(node, ast.ClassDef)}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "ovos_media_provider_local":
            check("imported names", sorted({a.name for a in node.names} - classes), [])
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "LocalMediaProvider":
            check("keys in the Python example",
                  sorted({k.value for k in node.args[0].keys} - set(defaults)), [])
method = next(node for node in ast.walk(provider)
              if isinstance(node, ast.FunctionDef) and node.name == "search")
signature = re.search(r"```text\n(search\(.*?)\) -> ", search, re.S).group(1)
documented = ast.parse(f"def {signature.replace('search(', 'search(self, ', 1)}): pass").body[0]
check("search() arguments",
      [a.arg for a in documented.args.args + documented.args.kwonlyargs],
      [a.arg for a in method.args.args + method.args.kwonlyargs])

for error in errors:
    print(f"FAIL {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
