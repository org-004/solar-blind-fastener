"""Structured meshes for CalculiX decks: mapped quad blocks (CAX4/CAX8) and swept hexes (C3D20).

gmsh has no aarch64 wheel and the shapes here are simple, so blocks are mapped by hand: each block
maps a unit square (s, t) to the plane; nodes shared by blocks are merged by coordinate.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

Map2 = Callable[[float, float], tuple[float, float]]


def graded(n: int, ratio: float = 1.0) -> list[float]:
    """n+1 parameters on [0, 1]; the last element is `ratio` times the first (geometric)."""
    if n < 1:
        raise ValueError("n must be >= 1")
    if abs(ratio - 1.0) < 1e-12:
        return [i / n for i in range(n + 1)]
    q = ratio ** (1.0 / (n - 1)) if n > 1 else 1.0
    sizes = [q**i for i in range(n)]
    total = sum(sizes)
    out = [0.0]
    for s in sizes:
        out.append(out[-1] + s / total)
    out[-1] = 1.0
    return out


@dataclass
class Mesh2:
    """A 2D mesh in (r, z): nodes merged by coordinate, quads of order 1 (CAX4) or 2 (CAX8)."""

    order: int = 1
    nodes: list[tuple[float, float]] = field(default_factory=list)
    elems: list[tuple[int, ...]] = field(default_factory=list)
    elsets: dict[str, list[int]] = field(default_factory=dict)
    _ids: dict[tuple[int, int], int] = field(default_factory=dict)

    def node(self, x: float, y: float) -> int:
        key = (round(x * 1e7), round(y * 1e7))
        nid = self._ids.get(key)
        if nid is None:
            self.nodes.append((x, y))
            nid = len(self.nodes)
            self._ids[key] = nid
        return nid

    def block(self, f: Map2, s: Sequence[float], t: Sequence[float], elset: str) -> list[list[int]]:
        """Meshes f over the parameter grid s x t; returns element ids as grid[i][j] (s index i)."""
        grid: list[list[int]] = []
        es = self.elsets.setdefault(elset, [])
        for i in range(len(s) - 1):
            col: list[int] = []
            for j in range(len(t) - 1):
                s0, s1, t0, t1 = s[i], s[i + 1], t[j], t[j + 1]
                sm, tm = (s0 + s1) / 2, (t0 + t1) / 2
                pc = [(s0, t0), (s1, t0), (s1, t1), (s0, t1)]
                pm = [(sm, t0), (s1, tm), (sm, t1), (s0, tm)]
                xy = [f(a, b) for a, b in pc]
                area = sum(
                    xy[k][0] * xy[(k + 1) % 4][1] - xy[(k + 1) % 4][0] * xy[k][1] for k in range(4)
                )
                if area < 0:  # keep every quad counterclockwise
                    pc = [pc[0], pc[3], pc[2], pc[1]]
                    pm = [pm[3], pm[2], pm[1], pm[0]]
                c = [self.node(*f(a, b)) for a, b in pc]
                if self.order == 2:
                    c += [self.node(*f(a, b)) for a, b in pm]
                self.elems.append(tuple(c))
                eid = len(self.elems)
                es.append(eid)
                col.append(eid)
            grid.append(col)
        return grid

    def nodes_where(self, pred: Callable[[float, float], bool]) -> list[int]:
        return [i + 1 for i, (x, y) in enumerate(self.nodes) if pred(x, y)]

    def faces_where(
        self, elset: str, pred: Callable[[float, float], bool]
    ) -> list[tuple[int, int]]:
        """(element, face) pairs of `elset` whose corner nodes all satisfy pred."""
        out = []
        for e in self.elsets[elset]:
            c = self.elems[e - 1][:4]
            for k in range(4):
                a, b = self.nodes[c[k] - 1], self.nodes[c[(k + 1) % 4] - 1]
                if pred(*a) and pred(*b):
                    out.append((e, k + 1))
        return out

    def deck(self, etype: str) -> str:
        """*NODE, *ELEMENT and *ELSET cards."""
        out = ["*NODE"]
        out += [f"{i + 1},{x:.9g},{y:.9g}" for i, (x, y) in enumerate(self.nodes)]
        out.append(f"*ELEMENT,TYPE={etype},ELSET=EALL")
        out += [f"{i + 1}," + ",".join(map(str, e)) for i, e in enumerate(self.elems)]
        for name, ids in self.elsets.items():
            out.append(f"*ELSET,ELSET={name}")
            out += id_lines(ids)
        return "\n".join(out) + "\n"


ZMap = Callable[[float, float, float], float]

# Corner nodes of each C3D20 face (CalculiX numbering S1..S6).
_HEX_FACES = ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


@dataclass
class Mesh3:
    """C3D20 hexes swept from a quad8 plan in (x, y) along z; nodes merged by coordinate."""

    nodes: list[tuple[float, float, float]] = field(default_factory=list)
    elems: list[tuple[int, ...]] = field(default_factory=list)
    elsets: dict[str, list[int]] = field(default_factory=dict)
    _ids: dict[tuple[int, int, int], int] = field(default_factory=dict)

    def node(self, x: float, y: float, z: float) -> int:
        key = (round(x * 1e7), round(y * 1e7), round(z * 1e7))
        nid = self._ids.get(key)
        if nid is None:
            self.nodes.append((x, y, z))
            nid = len(self.nodes)
            self._ids[key] = nid
        return nid

    def sweep(
        self, plan: Mesh2, elems: Sequence[int], z: ZMap, w: Sequence[float], elset: str
    ) -> None:
        """Sweeps plan elements through the levels w (0..1); z(x, y, w) gives the height."""
        if plan.order != 2:
            raise ValueError("sweep takes a quad8 plan")
        es = self.elsets.setdefault(elset, [])
        for e in elems:
            q = [plan.nodes[n - 1] for n in plan.elems[e - 1]]
            for k in range(len(w) - 1):
                w0, w1, wm = w[k], w[k + 1], (w[k] + w[k + 1]) / 2

                def at(p: tuple[float, float], ww: float) -> int:
                    return self.node(p[0], p[1], z(p[0], p[1], ww))

                ids = [at(p, w0) for p in q[:4]] + [at(p, w1) for p in q[:4]]
                ids += [at(p, w0) for p in q[4:]] + [at(p, w1) for p in q[4:]]
                ids += [at(p, wm) for p in q[:4]]
                self.elems.append(tuple(ids))
                es.append(len(self.elems))

    def nodes_where(self, pred: Callable[[float, float, float], bool]) -> list[int]:
        return [i + 1 for i, (x, y, z) in enumerate(self.nodes) if pred(x, y, z)]

    def faces_where(
        self, elset: str, pred: Callable[[float, float, float], bool]
    ) -> list[tuple[int, int]]:
        """(element, face) pairs of `elset` whose corner nodes all satisfy pred."""
        out = []
        for e in self.elsets[elset]:
            c = self.elems[e - 1]
            for k, face in enumerate(_HEX_FACES):
                if all(pred(*self.nodes[c[i] - 1]) for i in face):
                    out.append((e, k + 1))
        return out

    def deck(self, etype: str) -> str:
        out = ["*NODE"]
        out += [f"{i + 1},{x:.9g},{y:.9g},{z:.9g}" for i, (x, y, z) in enumerate(self.nodes)]
        out.append(f"*ELEMENT,TYPE={etype},ELSET=EALL")
        for i, e in enumerate(self.elems):
            out.append(f"{i + 1}," + ",".join(map(str, e[:15])) + ",")
            out.append(",".join(map(str, e[15:])))
        for name, ids in self.elsets.items():
            out.append(f"*ELSET,ELSET={name}")
            out += id_lines(ids)
        return "\n".join(out) + "\n"


def id_lines(ids: Sequence[int], per: int = 16) -> list[str]:
    """Ids as comma lines of at most `per` (CalculiX reads up to 16 a line)."""
    return [",".join(map(str, ids[i : i + per])) for i in range(0, len(ids), per)]


def nset(name: str, ids: Sequence[int]) -> str:
    if not ids:
        raise ValueError(f"node set {name} is empty")
    return "\n".join([f"*NSET,NSET={name}", *id_lines(ids)]) + "\n"


def surface(name: str, faces: Sequence[tuple[int, int]]) -> str:
    """Element-face surface: (element id, face number)."""
    if not faces:
        raise ValueError(f"surface {name} is empty")
    return (
        "\n".join([f"*SURFACE,NAME={name},TYPE=ELEMENT", *(f"{e},S{f}" for e, f in faces)]) + "\n"
    )
