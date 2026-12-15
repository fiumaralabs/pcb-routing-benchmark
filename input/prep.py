#!/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
"""Strip the contest board and park its footprints in a largest-first grid."""

import math
from pathlib import Path
import re

import pcbnew


def board_sections(path):
    tokens = re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', path.read_text())
    sections = []
    depth = 0
    for index, token in enumerate(tokens):
        if token == "(":
            depth += 1
            if depth == 2:
                start = index
        elif token == ")":
            if depth == 2:
                sections.append(tokens[start:index + 1])
            depth -= 1
    assert depth == 0
    return sections


def connectivity(board):
    return sorted(
        (fp.GetReference(), pad.GetNumber(), pad.GetNetname())
        for fp in board.GetFootprints() for pad in fp.Pads()
    )


def main():
    path = Path(__file__).parent / "hardware/c1/c1.kicad_pcb"
    project = path.with_suffix(".kicad_pro")
    project_before = project.read_bytes()
    sections_before = board_sections(path)
    preserved = {"general", "layers", "setup", "net", "net_class", "netclass"}
    settings_before = [s for s in sections_before if s[1] in preserved]
    board = pcbnew.LoadBoard(str(path))
    connections_before = connectivity(board)
    nets_before = sorted(n.GetNetname() for n in board.GetNetsByNetcode().values())
    footprints = list(board.GetFootprints())
    assert len(footprints) == 78, len(footprints)
    removed = {}
    for name, items in (("tracks/vias/arcs", board.GetTracks()),
                        ("zones", board.Zones()), ("drawings", board.Drawings())):
        items = list(items)
        removed[name] = len(items)
        for item in items:
            board.Delete(item)

    for fp in footprints:
        if fp.IsFlipped():
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(0)

    def area(fp):
        box = fp.GetBoundingBox(False)
        return box.GetWidth() * box.GetHeight()

    footprints.sort(key=lambda fp: (-area(fp), fp.GetReference()))
    boxes = [fp.GetBoundingBox(True, False) for fp in footprints]
    pitch_x = max(box.GetWidth() for box in boxes) + pcbnew.FromMM(4)
    pitch_y = max(box.GetHeight() for box in boxes) + pcbnew.FromMM(4)
    columns = math.ceil(math.sqrt(len(footprints)))
    for index, (fp, box) in enumerate(zip(footprints, boxes)):
        x = pcbnew.FromMM(65) + index % columns * pitch_x
        y = pcbnew.FromMM(10) + index // columns * pitch_y
        fp.Move(pcbnew.VECTOR2I(x - box.GetLeft(), y - box.GetTop()))

    assert pcbnew.SaveBoard(str(path), board)
    result = pcbnew.LoadBoard(str(path))
    sections_after = board_sections(path)
    assert settings_before == [s for s in sections_after if s[1] in preserved]
    assert project.read_bytes() == project_before
    assert connectivity(result) == connections_before
    assert sorted(n.GetNetname() for n in result.GetNetsByNetcode().values()) == nets_before
    assert len(list(result.GetFootprints())) == 78
    assert not list(result.GetTracks()) and not list(result.Zones())
    assert not list(result.Drawings())
    assert not any(s[1] in {"segment", "via", "arc", "zone"} for s in sections_after)
    assert '(layer "Edge.Cuts")' not in path.read_text()
    for fp in result.GetFootprints():
        assert not fp.IsFlipped() and fp.GetOrientationDegrees() == 0
        assert fp.GetPosition().x >= pcbnew.FromMM(60)
        assert fp.GetBoundingBox(False).GetLeft() >= pcbnew.FromMM(60)
    print("Removed:", removed)
    print("Footprints: 78; named nets:", sum(bool(n) for n in nets_before))
    print("Verified settings, project/net classes, net names, and pad connectivity unchanged.")


if __name__ == "__main__":
    main()
