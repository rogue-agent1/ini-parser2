#!/usr/bin/env python3
"""INI file parser, editor, and converter (no configparser)."""
import sys

def parse_ini(text):
    sections = {}; current = "__default__"
    sections[current] = {}
    for line in text.split("\n"):
        line = line.strip()
        if not line or line.startswith(";") or line.startswith("#"): continue
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1].strip(); sections.setdefault(current, {}); continue
        if "=" in line:
            k, v = line.split("=", 1)
            sections[current][k.strip()] = v.strip()
    if not sections["__default__"]: del sections["__default__"]
    return sections

def to_ini(sections):
    lines = []
    for sec, kvs in sections.items():
        if sec != "__default__": lines.append(f"[{sec}]")
        for k, v in kvs.items(): lines.append(f"{k} = {v}")
        lines.append("")
    return "\n".join(lines)

def to_json(sections):
    import json
    return json.dumps(sections, indent=2)

def to_env(sections):
    lines = []
    for sec, kvs in sections.items():
        prefix = f"{sec.upper()}_" if sec != "__default__" else ""
        for k, v in kvs.items():
            lines.append(f"{prefix}{k.upper()}={v}")
    return "\n".join(lines)

def main():
    import argparse
    p = argparse.ArgumentParser(description="INI parser and converter")
    p.add_argument("file"); p.add_argument("-f", "--format", choices=["ini","json","env"], default="ini")
    p.add_argument("-g", "--get", help="section.key to get"); p.add_argument("-s", "--set", help="section.key=value")
    args = p.parse_args()
    with open(args.file) as f: sections = parse_ini(f.read())
    if args.get:
        parts = args.get.split(".", 1)
        sec, key = (parts[0], parts[1]) if len(parts) == 2 else ("__default__", parts[0])
        print(sections.get(sec, {}).get(key, "")); return
    if args.set:
        path, val = args.set.split("=", 1)
        parts = path.split(".", 1)
        sec, key = (parts[0], parts[1]) if len(parts) == 2 else ("__default__", parts[0])
        sections.setdefault(sec, {})[key] = val
        with open(args.file, "w") as f: f.write(to_ini(sections)); return
    if args.format == "json": print(to_json(sections))
    elif args.format == "env": print(to_env(sections))
    else: print(to_ini(sections))

if __name__ == "__main__": main()
