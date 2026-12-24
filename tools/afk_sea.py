"""Seamless Sea for an AFK Realm / CoA install: Zach's make_ocean_maps.py and make_test_map.py without his Docker setup.

Reads the CoA client's own archives (in the client's patch order), writes the sea patches into its Data folder and
copies the server grids inside the server's data folder. Run with the game closed.

  python afk_sea.py plan    <client Data> <server data>
  python afk_sea.py install <client Data> <server data> [map ids]
  python afk_sea.py dbc     <client Data>                 # Map/Light/Vehicle client patch only

StormLib: StormLib.dll (Windows) or libstorm.so (Linux) next to this script, or STORMLIB=<path>.
"""

from __future__ import annotations

import ctypes as c
import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

# ------------------------------------------------------------------------------------------------ StormLib

class _Find(c.Structure):
    _fields_ = [("cFileName", c.c_char * 1024), ("szPlainName", c.c_char_p), ("dwHashIndex", c.c_uint32),
                ("dwBlockIndex", c.c_uint32), ("dwFileSize", c.c_uint32), ("dwFileFlags", c.c_uint32),
                ("dwCompSize", c.c_uint32), ("dwFileTimeLo", c.c_uint32), ("dwFileTimeHi", c.c_uint32),
                ("lcLocale", c.c_uint32)]


class Storm:
    def __init__(self):
        name = os.environ.get("STORMLIB") or str(HERE / ("StormLib.dll" if os.name == "nt" else "libstorm.so"))
        d = self.dll = c.CDLL(name)
        H = c.c_void_p
        d.SFileOpenArchive.argtypes = [c.c_char_p, c.c_uint32, c.c_uint32, c.POINTER(H)]
        d.SFileCreateArchive.argtypes = [c.c_char_p, c.c_uint32, c.c_uint32, c.POINTER(H)]
        d.SFileCloseArchive.argtypes = [H]
        d.SFileHasFile.argtypes = [H, c.c_char_p]
        d.SFileOpenFileEx.argtypes = [H, c.c_char_p, c.c_uint32, c.POINTER(H)]
        d.SFileGetFileSize.argtypes = [H, c.POINTER(c.c_uint32)]
        d.SFileGetFileSize.restype = c.c_uint32
        d.SFileReadFile.argtypes = [H, c.c_void_p, c.c_uint32, c.POINTER(c.c_uint32), c.c_void_p]
        d.SFileCloseFile.argtypes = [H]
        d.SFileCreateFile.argtypes = [H, c.c_char_p, c.c_uint64, c.c_uint32, c.c_uint32, c.c_uint32, c.POINTER(H)]
        d.SFileWriteFile.argtypes = [H, c.c_void_p, c.c_uint32, c.c_uint32]
        d.SFileFinishFile.argtypes = [H]
        for f in ("SFileOpenArchive", "SFileCreateArchive", "SFileCloseArchive", "SFileHasFile", "SFileOpenFileEx",
                  "SFileReadFile", "SFileCloseFile", "SFileCreateFile", "SFileWriteFile", "SFileFinishFile"):
            getattr(d, f).restype = c.c_bool

    @staticmethod
    def path(p: Path) -> bytes:
        return str(p).encode("mbcs" if os.name == "nt" else "utf-8")

    def open_ro(self, p: Path):
        h = c.c_void_p()
        if not self.dll.SFileOpenArchive(self.path(p), 0, 0x100 | 0x10000 | 0x20000, c.byref(h)):  # read-only, no listfile/attributes
            raise OSError(f"cannot open {p}")
        return h

    def read(self, h, name: str) -> bytes | None:
        key = name.replace("/", "\\").encode("latin-1")
        fh = c.c_void_p()
        if not self.dll.SFileOpenFileEx(h, key, 0, c.byref(fh)):
            return None
        try:
            size = self.dll.SFileGetFileSize(fh, None)
            buf = c.create_string_buffer(size)
            got = c.c_uint32()
            if not self.dll.SFileReadFile(fh, buf, size, c.byref(got), None) and got.value != size:
                return None
            return buf.raw[:got.value]
        finally:
            self.dll.SFileCloseFile(fh)

    def create(self, p: Path, files: dict[str, bytes]) -> None:
        """Built in the temp folder and copied over the old one: no delete needed in the client folder."""
        import tempfile
        tmp = Path(tempfile.gettempdir()) / (p.name + ".tmp")
        if tmp.exists():
            tmp.unlink()
        h = c.c_void_p()
        # MPQ v2 with listfile and attributes; room for every file plus the two
        count = 1 << max(4, (len(files) + 16).bit_length())
        if not self.dll.SFileCreateArchive(self.path(tmp), 0x01000000 | 0x00100000 | 0x00200000, count, c.byref(h)):
            raise OSError(f"cannot create {tmp}")
        try:
            for name, data in files.items():
                fh = c.c_void_p()
                key = name.replace("/", "\\").encode("latin-1")
                if not self.dll.SFileCreateFile(h, key, 0, len(data), 0, 0x200 | 0x80000000, c.byref(fh)):
                    raise OSError(f"cannot add {name}")
                ok = self.dll.SFileWriteFile(fh, data, len(data), 0x02) if data else True  # zlib
                if not self.dll.SFileFinishFile(fh) or not ok:
                    raise OSError(f"cannot write {name}")
        finally:
            self.dll.SFileCloseArchive(h)
        shutil.copyfile(tmp, p)
        tmp.unlink()


_storm: Storm | None = None


def storm() -> Storm:
    global _storm
    if _storm is None:
        _storm = Storm()
    return _storm


OURS = "patch-" + "z" * 31  # our patches; never read while rebuilding them


class ClientFiles:
    """The client's archives in its own order (PatchFiles.cpp): Data\\patch-*.MPQ and Data\\<loc>\\patch-<loc>-?.MPQ,
    highest path first, then patch.MPQ, then the base archives. The first archive holding a file wins."""

    def __init__(self, data: Path, locale: str = "enUS"):
        def mpqs(folder: Path, pred):
            return [p for p in folder.glob("*") if p.is_file() and p.suffix.lower() == ".mpq" and pred(p.name.lower())]
        loc = data / locale
        first = mpqs(data, lambda n: n.startswith("patch-") and not n.startswith(OURS))
        first += mpqs(loc, lambda n: n.startswith(f"patch-{locale.lower()}-") and len(n) == len(f"patch-{locale}-x.mpq"))
        first.sort(key=lambda p: ("Data\\" + str(p.relative_to(data)).replace("/", "\\")).lower(), reverse=True)
        rest = [data / "patch.MPQ", loc / f"patch-{locale}.MPQ"]
        rest += [loc / f"{n}-{locale}.MPQ" for n in ("lichking-locale", "expansion-locale", "locale")]
        rest += [data / f"{n}.MPQ" for n in ("lichking", "expansion", "common-2", "common")]
        self.archives = first + [p for p in rest if p.exists()]
        self.handles = []
        for p in self.archives:
            try:
                self.handles.append((p, storm().open_ro(p)))
            except OSError:
                print(f"  (skipped unreadable {p.name})")

    def read(self, name: str) -> bytes | None:
        for _p, h in self.handles:
            data = storm().read(h, name)
            if data is not None:
                return data
        return None

    def provider(self, name: str) -> str | None:
        for p, h in self.handles:
            if storm().dll.SFileHasFile(h, name.replace("/", "\\").encode("latin-1")):
                return p.name
        return None


# --------------------------------------------------------------------------------------------------- DBC

class Dbc:
    def __init__(self, data: bytes):
        magic, self.count, self.fields, self.rsize, ssize = struct.unpack_from("<4s4I", data)
        if magic != b"WDBC" or self.rsize != self.fields * 4:
            raise ValueError("unsupported WDBC layout")
        self.rows = [list(struct.unpack_from(f"<{self.fields}I", data, 20 + i * self.rsize)) for i in range(self.count)]
        self.pool = bytearray(data[20 + self.count * self.rsize:])

    def get(self, rid: int):
        return next((r for r in self.rows if r[0] == rid), None)

    def add_str(self, value: str) -> int:
        if not value:
            return 0
        off = len(self.pool)
        self.pool += value.encode("utf-8") + b"\0"
        return off

    def text(self, off: int) -> str:
        if not off:
            return ""
        end = self.pool.find(b"\0", off)
        return self.pool[off:end].decode("utf-8", "replace")

    def to_bytes(self) -> bytes:
        body = b"".join(struct.pack(f"<{self.fields}I", *(v & 0xFFFFFFFF for v in r)) for r in self.rows)
        return struct.pack("<4s4I", b"WDBC", len(self.rows), self.fields, self.rsize, len(self.pool)) + body + bytes(self.pool)


def f2u(x: float) -> int:
    return struct.unpack("<I", struct.pack("<f", x))[0]


def set_loc(db: Dbc, row: list[int], start: int, text: str, flags: int) -> None:
    for i in range(16):
        row[start + i] = 0
    row[start] = db.add_str(text)
    row[start + 16] = flags


def u2f(x: int) -> float:
    return struct.unpack("<f", struct.pack("<I", x & 0xFFFFFFFF))[0]


# ------------------------------------------------------------------------------------ Zach's tools, re-hosted

def load_tools(client_data: Path):
    """make_test_map / make_ocean_maps with this file standing in for their lib and Docker."""
    import types
    lib = types.ModuleType("lib")
    lib.Dbc, lib.set_loc, lib.f2u, lib.u2f, lib.ClientFiles = Dbc, set_loc, f2u, u2f, ClientFiles
    sys.modules["lib"] = lib
    import make_test_map as base
    base.CLIENT_DATA = client_data
    base.PATCH = client_data / ("Patch-" + "Z" * 31 + "SeamlessOcean.MPQ")
    import make_ocean_maps as mom
    mom.spawn_tiles = lambda _map_id: set()  # no world DB here; open-sea tiles with spawns are rare
    for sea in mom.SEAS:   # Esteria's 22,52 is no tile of CoA's Eastern Kingdoms; 25,48 is open sea in both
        sea.template = TEMPLATE
    return base, mom


TEMPLATE = (25, 48)
GRIDS = HERE.parent / "data" / "sea_grids.txt"
MAPS_SQL = HERE.parent / "data" / "sql" / "db-world" / "seamless_ocean_maps.sql"


def dbc_patch(base, cf: ClientFiles, write: bool) -> None:
    """Map rows of the seas, their lights and the ship vehicles: make_test_map.main without the server side."""
    client = Dbc(cf.read("DBFilesClient\\Map.dbc"))
    rows = base.sea_rows(client)
    client.rows.extend(rows)
    veh, seat = Dbc(cf.read("DBFilesClient\\Vehicle.dbc")), Dbc(cf.read("DBFilesClient\\VehicleSeat.dbc"))
    light = Dbc(cf.read("DBFilesClient\\Light.dbc"))
    light.rows.extend(base.light_rows(light))
    params, ints, floats = (Dbc(cf.read(f"DBFilesClient\\{n}.dbc")) for n in ("LightParams", "LightIntBand", "LightFloatBand"))
    skies = base.open_sea_skies(light, params, ints, floats)
    vrows, srows = base.hull_rows(veh, seat)
    veh.rows.extend(vrows)
    seat.rows.extend(srows)
    print(f"Map.dbc from {cf.provider('DBFilesClient/Map.dbc')}: sea rows {[r[0] for r in rows]}; "
          f"{len(skies)} skies without skybox; hulls {[r[0] for r in vrows]}")
    if not write:
        return
    storm().create(base.PATCH, {"DBFilesClient\\Map.dbc": client.to_bytes(), "DBFilesClient\\Vehicle.dbc": veh.to_bytes(),
                                "DBFilesClient\\VehicleSeat.dbc": seat.to_bytes(), "DBFilesClient\\Light.dbc": light.to_bytes(),
                                "DBFilesClient\\LightParams.dbc": params.to_bytes(),
                                "DBFilesClient\\LightIntBand.dbc": ints.to_bytes(),
                                "DBFilesClient\\LightFloatBand.dbc": floats.to_bytes()})
    MAPS_SQL.write_text("-- Seamless Sea maps (tools/afk_sea.py, from the CoA client's Map.dbc).\n"
                        + "".join(base.insert_sql("map_dbc", base.columns(), client, r) for r in rows),
                        encoding="utf-8", newline="\n")
    print(f"wrote {base.PATCH.name} and {MAPS_SQL.name}")


def main() -> None:
    if len(sys.argv) < 3:
        print(__doc__)
        return
    action, client_data = sys.argv[1], Path(sys.argv[2])
    only = {int(a) for a in sys.argv[3:]}
    base, mom = load_tools(client_data)
    cf = ClientFiles(client_data)
    print("archives, first wins:", ", ".join(p.name for p, _h in cf.handles[:6]), "...")
    dbc_patch(base, cf, action in ("install", "dbc"))
    if action == "dbc":
        return
    plans, parents, grids = {}, {}, []
    for sea in mom.SEAS:
        classify = mom.tile_classifier(sea, cf)
        tiles = set()
        if sea.parent_id is not None:
            tiles = mom.parent_tiles(cf.read(sea.folder(sea.parent_dir) + ".wdt"))
            parents[sea.parent_id] = tiles - mom.near_broken(tiles, classify) - mom.REMOVED.get(sea.parent_id, set())
        build = action == "install" and (not only or sea.map_id in only)
        if build:
            files, plan, _parent = mom.build(sea, cf, classify)
        else:
            plan = mom.plan_tiles(sea, tiles, classify)
        plans[sea.map_id] = plan
        tx, ty = sea.template
        for (x, y), kind in sorted(plan.items()):
            src = (sea.parent_id, x, y) if kind in ("sea", "coast") else (sea.template_map, tx, ty)
            grids.append(f"{sea.map_id} {x} {y} {src[0]} {src[1]} {src[2]}")
        copies = sum(1 for k in plan.values() if k in ("sea", "coast"))
        print(f"map {sea.map_id} {sea.directory}: {len(plan)} tiles, {copies} from the continent")
        if build:
            storm().create(sea.patch, files)
            print(f"  wrote {sea.patch.name} ({sum(len(v) for v in files.values()) / 1e6:.0f} MB before compression)")
    if action == "install":
        GRIDS.write_text("# sea map, tile x, tile y, source map, source x, source y (tools/afk_sea.py)\n"
                         + "\n".join(grids) + "\n", encoding="ascii", newline="\n")
        print(f"wrote {GRIDS.name} ({len(grids)} grids)")
    mom.write_rules(plans, parents, action == "install")


if __name__ == "__main__":
    main()
