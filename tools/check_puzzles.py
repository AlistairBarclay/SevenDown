#!/usr/bin/env python3
"""Checks every puzzle file the way the Seven Down app does, then builds the web folder.

Run by GitHub each time something changes in this repository:
    python3 tools/check_puzzles.py puzzles _site

If any file has a mistake, nothing is published and the site keeps its last good copy.
"""
import datetime
import json
import os
import re
import sys

problems = []
notes = []


def problem(name, text):
    problems.append((name, text))
    print(f"::error file=puzzles/{name}::{name}: {text}")


def check(name, path):
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})\.json", name)
    if not m:
        problem(name, "The file name must be the day it's for, like 2027-01-15.json.")
        return None
    day = m.group(1)
    try:
        datetime.date.fromisoformat(day)
    except ValueError:
        problem(name, f"{day} isn't a real date.")
        return None
    try:
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
    except Exception as e:
        problem(name, f"This isn't readable JSON ({e}). Save it again from the grid maker.")
        return None
    if not isinstance(data, dict):
        problem(name, "The file should start with { and end with }.")
        return None

    grid = data.get("grid")
    clues = data.get("clues")
    if not isinstance(grid, list) or not all(isinstance(r, str) for r in grid):
        problem(name, "The grid is missing.")
        return None
    if not isinstance(clues, list):
        problem(name, "The clues are missing.")
        return None

    rows = [r.strip().upper() for r in grid]
    n = len(rows)
    if not 3 <= n <= 21:
        problem(name, "The grid needs between 3 and 21 rows.")
        return None
    sol = []
    for r, row in enumerate(rows):
        if len(row) != n:
            problem(name, f"Row {r + 1} has {len(row)} squares, but the grid has {n} rows. It must be square.")
            return None
        for ch in row:
            if ch == "#":
                sol.append("")
            elif "A" <= ch <= "Z":
                sol.append(ch)
            else:
                problem(name, f'Row {r + 1} has "{ch}". Use letters A to Z, and # for black squares.')
                return None

    clue_map = {}
    for c in clues:
        if not isinstance(c, dict) or not isinstance(c.get("id"), str) or not isinstance(c.get("clue"), str):
            problem(name, "Each clue needs an id and a clue.")
            return None
        key = c["id"].strip().upper()
        if key in clue_map:
            problem(name, f"Clue {key} appears twice.")
            return None
        clue_map[key] = c

    def white(r, c):
        return 0 <= r < n and 0 <= c < n and sol[r * n + c] != ""

    entries = []
    number = 0
    for r in range(n):
        for c in range(n):
            if not white(r, c):
                continue
            a = not white(r, c - 1) and white(r, c + 1)
            d = not white(r - 1, c) and white(r + 1, c)
            if a or d:
                number += 1
            for starts, dr, dc, letter in ((a, 0, 1, "A"), (d, 1, 0, "D")):
                if not starts:
                    continue
                cells, y, x = [], r, c
                while white(y, x):
                    cells.append(y * n + x)
                    y += dr
                    x += dc
                entries.append((f"{number}{letter}", cells))

    used = set()
    for eid, cells in entries:
        ans = "".join(sol[i] for i in cells)
        cf = clue_map.get(eid)
        if cf is None:
            problem(name, f"There's no clue for {eid} ({ans}).")
            return None
        given = "".join(ch for ch in str(cf.get("answer") or "").upper() if ch.isalpha())
        if given and given != ans:
            problem(name, f"{eid} says its answer is {given}, but the grid spells {ans}.")
            return None
        if not cf["clue"].strip():
            problem(name, f"The clue for {eid} is empty.")
            return None
        used.add(eid)
    if not entries:
        problem(name, "The grid has no answers in it.")
        return None
    extra = sorted(k for k in clue_map if k not in used)
    if extra:
        problem(name, f"There's a clue for {extra[0]}, but the grid has no answer there.")
        return None
    covered = {i for _, cells in entries for i in cells}
    for i, ch in enumerate(sol):
        if ch and i not in covered:
            problem(name, f"The square at row {i // n + 1}, column {i % n + 1} isn't part of any answer.")
            return None

    if data.get("id") != day:
        notes.append(f"{name}: the id inside said {data.get('id')!r}; published with id {day}.")
        data["id"] = day
    if str(data.get("title") or "").strip().lower() in ("", "hint shop crossword"):
        data["title"] = "Seven Down"
    data.setdefault("format", 1)
    return day, data


def main():
    src, out = sys.argv[1], sys.argv[2]
    names = sorted(f for f in os.listdir(src) if not f.startswith("."))
    good = []
    for name in names:
        result = check(name, os.path.join(src, name))
        if result:
            good.append(result)

    for line in notes:
        print("Note: " + line)
    if problems:
        print(f"\n{len(problems)} file(s) need fixing, so nothing was published this time.")
        sys.exit(1)

    os.makedirs(os.path.join(out, "puzzles"), exist_ok=True)
    index = []
    for day, data in good:
        with open(os.path.join(out, "puzzles", day + ".json"), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        item = {"date": day, "title": data["title"]}
        for key in ("difficulty", "author"):
            if data.get(key):
                item[key] = data[key]
        index.append(item)
    with open(os.path.join(out, "index.json"), "w", encoding="utf-8") as f:
        json.dump({"format": 1, "puzzles": index}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write("<!doctype html><meta charset=utf-8><title>Seven Down puzzles</title>"
                f"<p>Seven Down puzzle files are live. {len(index)} puzzles, "
                f"{index[0]['date']} to {index[-1]['date']}.</p>\n" if index else
                "<!doctype html><meta charset=utf-8><title>Seven Down puzzles</title><p>No puzzles yet.</p>\n")
    print(f"All {len(good)} puzzles are fine and ready to publish.")


if __name__ == "__main__":
    main()
