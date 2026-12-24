"""The ship game's client data for a CoA client: Patch-<32 Z>SeamlessShips.MPQ, made from the module's own SQL.

Esteria put these rows into its Retail registry (tools/stage_ships.py). Here the module's world SQL is replayed for
its *_dbc tables (the rows the server will hold) and those rows are added to the copies the client reads today.
The Retail hull art needs no files: CoA64 fetches retail\\<fdid>.m2 from the CDN. Run with the game closed.

  python afk_ships.py plan    <client Data> <AzerothCore data/sql/base/db_world>
  python afk_ships.py install <client Data> <AzerothCore data/sql/base/db_world>
"""

from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import afk_sea  # noqa: E402

SQL = HERE.parent / "data" / "sql" / "db-world"
ARCHIVE = "Patch-" + "Z" * 32 + "SeamlessShips.MPQ"
# table -> client DBC; map rows come with the sea patch
TABLES = {"spell_dbc": "Spell", "spellvisual_dbc": "SpellVisual", "vehicle_dbc": "Vehicle",
          "vehicleseat_dbc": "VehicleSeat", "creaturemodeldata_dbc": "CreatureModelData",
          "creaturedisplayinfo_dbc": "CreatureDisplayInfo", "achievement_dbc": "Achievement",
          "achievement_category_dbc": "Achievement_Category", "chartitles_dbc": "CharTitles",
          "mapdifficulty_dbc": "MapDifficulty"}
# Item.dbc rows (ID, Class, SubClass, SoundOverride, Material, Display, InventoryType, Sheath) for the module's items
ITEMS = {961051: [961051, 7, 11, 0xFFFFFFFF, 2, 21102, 0, 0],      # Salvaged Timber
         961052: [961052, 15, 0, 0xFFFFFFFF, 1, 32278, 0, 0],      # Pirate Doubloon
         961053: [961053, 15, 0, 0xFFFFFFFF, 1, 6418, 0, 0]}       # Ship Hearth
WHISTLE, WHISTLE_FROM = 961050, 31350


def schema(base: Path, table: str) -> list[tuple[str, str]]:
    text = (base / f"{table}.sql").read_text(encoding="utf-8", errors="replace")
    body = text[text.index(f"CREATE TABLE `{table}`"):]
    cols = []
    for m in re.finditer(r"^\s*`(\w+)`\s+(\w+)", body, re.M):
        kind = m.group(2).lower()
        cols.append((m.group(1), "s" if "char" in kind or "text" in kind else "f" if kind in ("float", "double") else "i"))
    return cols


def tokens(s: str):
    """SQL value tokens: quoted strings (with escapes), numbers, words, punctuation."""
    i, n = 0, len(s)
    while i < n:
        ch = s[i]
        if ch.isspace():
            i += 1
        elif ch == "'":
            out, i = [], i + 1
            while i < n:
                if s[i] == "\\":
                    out.append({"n": "\n", "t": "\t", "0": "\0"}.get(s[i + 1], s[i + 1]))
                    i += 2
                elif s[i] == "'" and i + 1 < n and s[i + 1] == "'":
                    out.append("'")
                    i += 2
                elif s[i] == "'":
                    i += 1
                    break
                else:
                    out.append(s[i])
                    i += 1
            yield ("str", "".join(out))
        elif ch == "`":
            j = s.index("`", i + 1)
            yield ("name", s[i + 1:j])
            i = j + 1
        elif ch.isdigit() or (ch in "-+." and i + 1 < n and (s[i + 1].isdigit() or s[i + 1] == ".")):
            m = re.match(r"[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?", s[i:])
            yield ("num", m.group(0))
            i += len(m.group(0))
        elif ch.isalpha() or ch == "_":
            m = re.match(r"\w+", s[i:])
            yield ("word", m.group(0))
            i += len(m.group(0))
        else:
            yield ("p", ch)
            i += 1


def statements(text: str):
    """Split on ; outside quotes."""
    out, quote, start, i = [], False, 0, 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and quote:
            i += 2
            continue
        if ch == "'":
            quote = not quote
        elif ch == ";" and not quote:
            out.append(text[start:i])
            start = i + 1
        i += 1
    return out


def value(tok):
    kind, v = tok
    if kind == "str":
        return v
    if kind == "num":
        return float(v) if any(c in v for c in ".eE") else int(v)
    if kind == "word" and v.upper() == "NULL":
        return 0
    raise ValueError(tok)


def ids_of(where: list) -> set[int] | None:
    """WHERE `ID` = n | `ID` IN (...) | `ID` BETWEEN a AND b."""
    t = [x for x in where if x != ("p", ",")]
    if len(t) >= 3 and t[0][1] in ("ID", "Id"):
        if t[1] == ("p", "="):
            return {int(t[2][1])}
        if t[1][1].upper() == "IN":
            return {int(x[1]) for x in t[2:] if x[0] == "num"}
        if t[1][1].upper() == "BETWEEN":
            return set(range(int(t[2][1]), int(t[4][1]) + 1))
    return None


def replay(base: Path) -> dict[str, dict[int, dict]]:
    """The module's *_dbc rows after every file, in the server's apply order (file name)."""
    tables: dict[str, dict[int, dict]] = {t: {} for t in TABLES}
    for f in sorted(SQL.glob("*.sql")):
        text = re.sub(r"(?m)^\s*--.*$", "", f.read_text(encoding="utf-8"))  # comments may hold an apostrophe
        for st in statements(text):
            st = st.strip()
            m = re.match(r"(DELETE FROM|INSERT INTO|REPLACE INTO|UPDATE)\s+`(\w+)`", st, re.I)
            if not m or m.group(2) not in tables:
                continue
            rows = tables[m.group(2)]
            toks = list(tokens(st[m.end():]))
            verb = m.group(1).upper()
            if verb == "DELETE FROM":
                ids = ids_of(toks[1:])
                if ids is None:
                    raise SystemExit(f"{f.name}: cannot read {st[:120]}")
                for i in ids:
                    rows.pop(i, None)
            elif verb in ("INSERT INTO", "REPLACE INTO"):
                close = toks.index(("p", ")"))
                cols = [t[1] for t in toks[1:close] if t[0] == "name"]
                rest = toks[close + 1:]
                if not rest or rest[0][1].upper() != "VALUES":
                    raise SystemExit(f"{f.name}: INSERT ... SELECT on {m.group(2)} not supported")
                cur, depth = [], 0
                for t in rest[1:]:
                    if t == ("p", "("):
                        depth += 1
                        if depth == 1:
                            cur = []
                            continue
                    if t == ("p", ")"):
                        depth -= 1
                        if depth == 0:
                            vals = [value(x) for x in cur if x != ("p", ",")]
                            row = dict(zip(cols, vals))
                            rows[int(row["ID"])] = row
                            continue
                    if depth >= 1:
                        cur.append(t)
            else:  # UPDATE `t` SET a = v [| n], b = REPLACE(`b`, 'x', 'y') WHERE ...
                w = next(i for i, t in enumerate(toks) if t[0] == "word" and t[1].upper() == "WHERE")
                ids = ids_of(toks[w + 1:])
                body = toks[1:w]
                parts, cur, depth = [], [], 0
                for t in body:
                    if t == ("p", "("):
                        depth += 1
                    elif t == ("p", ")"):
                        depth -= 1
                    if t == ("p", ",") and depth == 0:
                        parts.append(cur)
                        cur = []
                    else:
                        cur.append(t)
                parts.append(cur)
                for p in parts:
                    col = p[0][1]
                    expr = p[2:]
                    for rid in ids or ():
                        row = rows.get(rid)
                        if row is None:
                            continue
                        if expr[0] == ("word", "REPLACE"):
                            a, b = [x[1] for x in expr if x[0] == "str"]
                            row[col] = str(row.get(col, "")).replace(a, b)
                        elif len(expr) == 3 and expr[1] == ("p", "|"):
                            row[col] = int(row.get(col, 0)) | int(expr[2][1])
                        else:
                            row[col] = value(expr[0])
    return tables


def to_dbc_row(db: afk_sea.Dbc, cols: list[tuple[str, str]], row: dict) -> list[int]:
    out = []
    for name, kind in cols:
        v = row.get(name, 0)
        if kind == "s":
            out.append(db.add_str(str(v)) if v else 0)
        elif kind == "f":
            out.append(afk_sea.f2u(float(v)))
        else:
            out.append(int(v) & 0xFFFFFFFF)
    if len(out) != db.fields:
        raise SystemExit(f"column count {len(out)} != DBC fields {db.fields}")
    return out


def main() -> None:
    if len(sys.argv) != 4 or sys.argv[1] not in ("plan", "install"):
        raise SystemExit(__doc__)
    data, base = Path(sys.argv[2]), Path(sys.argv[3])
    rows = replay(base)
    afk_sea.OURS = ARCHIVE.lower()  # read everything below our own archive, the sea patches included
    cf = afk_sea.ClientFiles(data)
    files = {}
    for table, dbc_name in TABLES.items():
        if not rows[table]:
            continue
        name = f"DBFilesClient\\{dbc_name}.dbc"
        raw = cf.read(name)
        if raw is None:
            raise SystemExit(f"client {dbc_name}.dbc not found")
        db = afk_sea.Dbc(raw)
        cols = schema(base, table)
        ours = {rid: to_dbc_row(db, cols, r) for rid, r in rows[table].items()}
        db.rows = [r for r in db.rows if r[0] not in ours] + list(ours.values())
        files[name] = db.to_bytes()
        print(f"{dbc_name}.dbc from {cf.provider(name)}: {len(ours)} rows of ours")
    items = afk_sea.Dbc(cf.read("DBFilesClient\\Item.dbc"))
    whistle = items.get(WHISTLE_FROM)
    ours = dict(ITEMS)
    if whistle:
        ours[WHISTLE] = [WHISTLE] + list(whistle[1:])
    items.rows = [r for r in items.rows if r[0] not in ours] + list(ours.values())
    files["DBFilesClient\\Item.dbc"] = items.to_bytes()
    print(f"Item.dbc from {cf.provider('DBFilesClient/Item.dbc')}: items {sorted(ours)}")
    if sys.argv[1] == "install":
        afk_sea.storm().create(data / ARCHIVE, files)
        print(f"wrote {ARCHIVE} ({sum(len(v) for v in files.values()) / 1e6:.0f} MB before compression)")


if __name__ == "__main__":
    main()
