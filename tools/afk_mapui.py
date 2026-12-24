"""Seamless Sea world map and minimap for an AFK Realm / CoA client: Zach's make_sea_map_ui.py on afk_sea's archive
reader. On the open sea the world map then shows where you are (the nearest continent's map, or the Azeroth view
between them) and the minimap shows the water and nearby coasts. Run with the game closed.

  python afk_mapui.py plan    <client Data>
  python afk_mapui.py install <client Data>
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import afk_sea  # noqa: E402


class Files(afk_sea.ClientFiles):
    # make_sea_map_ui builds the reader, trims its archive list, then opens it.
    def __init__(self, data: Path, _here=None):
        self._data = data
        super().__init__(data)
        # afk_sea skips our own patches; the sea maps' WDTs and manifests live in them (the map UI patch stays out)
        ours = sorted((p for p in data.glob("*") if p.is_file() and p.name.lower().startswith(afk_sea.OURS)
                       and p.suffix.lower() == ".mpq" and "mapui" not in p.name.lower()),
                      key=lambda p: p.name.lower(), reverse=True)
        self.archives = ours + self.archives
        self.handles = [(p, afk_sea.storm().open_ro(p)) for p in ours] + self.handles

    def open(self):
        keep = {p.name.lower() for p in self.archives}
        self.handles = [(p, h) for p, h in self.handles if p.name.lower() in keep]


def main() -> None:
    if len(sys.argv) < 3:
        print(__doc__)
        return
    data = Path(sys.argv[2])
    afk_sea.load_tools(data)
    lib = sys.modules["lib"]
    lib.ClientFiles = Files
    lib.storm = afk_sea.storm
    lib.open_ro = lambda p: afk_sea.storm().open_ro(p)
    st = afk_sea.storm()
    if not hasattr(st, "create_archive"):
        st.create_archive = lambda path, files, compress=True: st.create(path, files)
    import make_sea_map_ui as ui
    ui.CLIENT_DATA = data
    ui.PATCH = data / ("Patch-" + "Z" * 31 + "SeamlessMapUI.MPQ")
    area = Files(data).read("DBFilesClient\\AreaTable.dbc")
    tmp = Path(tempfile.gettempdir()) / "afk_areatable.dbc"
    tmp.write_bytes(area)
    ui.AREA_TABLE = tmp
    sys.argv = [sys.argv[0], sys.argv[1]]
    ui.main()


if __name__ == "__main__":
    main()
