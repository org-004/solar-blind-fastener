"""How much of placing a module is aligning its holes, and what a self-locating joint saves.

Run: python3 -I research/placement/placement.py
Prints, low / central / high (the low-cost case in every column), the split of a crew's and of
a robot's module-placing time into carry / lift, set down, align holes, insert and fasten; the
USD/W of aligning today for a crew, a vision robot and a robot without vision; and the saving
if the joint captures 5 mm (vision robot) or 15-20 mm (crew, robot without vision). Wages and
module watts are 698's (research/installation), robot cost an hour and crew beside a robot are
705's (research/robotics). A module whose set-down error lies inside the capture on both axes
needs no aligning; one outside it is aligned as today. Error per axis is taken as normal with
704's p99 (research/locating).
"""

import csv
import importlib.util
import math
import os
import sys
from types import ModuleType

CASES = ("low", "central", "high")
CAPTURES: tuple[tuple[str, str, float], ...] = (
    ("vision robot", "vision", 5.0),
    ("crew", "crew", 5.0),
)
CAPTURES += tuple(
    (who, key, c)
    for c in (15.0, 20.0)
    for who, key in (("crew", "crew"), ("robot w/o vision", "blind"))
)
HERE = os.path.dirname(os.path.abspath(__file__))
Z99 = 2.5758


def _load_module(name: str, path: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


VALUE = _load_module("value", os.path.join(HERE, "..", "robotics", "value.py"))
BASE = VALUE.BASE


def load(path: str) -> dict[str, dict[str, float]]:
    with open(path, newline="") as f:
        return {r["term"]: {c: float(r[c]) for c in CASES} for r in csv.DictReader(f)}


def inside(capture_mm: float, p99_mm: float) -> float:
    """Share of set-downs within +-capture on one axis, normal error with the given p99."""
    return math.erf(capture_mm / (p99_mm / Z99) / math.sqrt(2))


class Model:
    def __init__(self, d: dict[str, dict[str, float]]) -> None:
        self.d = d
        self.rob = VALUE.model()

    def v(self, term: str, case: str) -> float:
        return self.d[term][case]

    def watts(self, case: str) -> float:
        return float(self.rob.watts(case))

    def wage(self, case: str) -> float:
        return float(self.rob.wage(case))

    def cell_usd_h(self, case: str) -> float:
        """A robot with the people beside it (705): what one second of its cycle costs x 3600."""
        r = self.rob
        people = r.v("people_ops", case) + r.v("people_fast", case)
        return float(r.robot_usd_h(case) + people * self.wage(case))

    def crew_steps(self, case: str) -> dict[str, float]:
        """Person-seconds a module by step; insert and fasten are 698's lockbolt figures."""
        n = self.v("crew_n", case)
        crew = self.rob.crew
        nf = BASE.val(crew, "lockbolt", "n", case)
        insert = nf * sum(BASE.val(crew, "lockbolt", t, case) for t in ("handle_s", "two_side_s"))
        fasten = float(BASE.fastening(crew, "lockbolt", case)[1]) - insert
        return {
            "carry / lift": n * self.v("crew_carry_s", case),
            "set down": n * self.v("crew_set_s", case),
            "align holes": n * self.v("crew_align_s", case),
            "insert fasteners": insert,
            "fasten": fasten,
        }

    def robot_steps(self, case: str, vision: bool) -> dict[str, float]:
        """Robot-cycle seconds a module by step (people insert and fasten off the robot's path)."""
        align = self.v("robot_align_vision_s" if vision else "robot_align_blind_s", case)
        return {
            "carry / lift": self.v("robot_carry_s", case),
            "set down": self.v("robot_set_s", case),
            "align holes": align,
        }

    def align_usd_w(self, key: str, case: str) -> float:
        if key == "crew":
            s = self.crew_steps(case)["align holes"]
            return s / 3600 * self.wage(case) / self.watts(case)
        s = self.robot_steps(case, key == "vision")["align holes"]
        return s / 3600 * self.cell_usd_h(case) / self.watts(case)

    def captured(self, key: str, capture_mm: float) -> float:
        lat, along = self.v(f"p99_lat_{key}", "central"), self.v(f"p99_along_{key}", "central")
        return inside(capture_mm, lat) * inside(capture_mm, along)

    def saving(self, key: str, capture_mm: float, case: str) -> float:
        return self.captured(key, capture_mm) * self.align_usd_w(key, case)

    def gap_usd_w(self, case: str) -> float:
        """Whole crew labour between a bolted joint and TwistClamp: a ceiling on aligning."""
        s = self.v("gap_slow_person_s", case) - self.v("gap_fast_person_s", case)
        return s / 3600 * self.wage(case) / self.watts(case)

    def fastening_crew_time_usd_w(self, case: str) -> float:
        s = float(BASE.fastening(self.rob.crew, "lockbolt", case)[1])
        return s / 3600 * self.wage(case) / self.watts(case)

    def robot_set_saving(self, case: str) -> float:
        """705: robot alone with a second fastening arm at T = 5 s, against people fastening."""
        r = self.rob
        return float(r.robot_with_people(case)[0] - r.robot_alone(case, 5.0, True)[0])

    def crew_even_s(self, case: str) -> float:
        """Crew aligning person-s whose cost equals 698's crew fastening time."""
        return self.fastening_crew_time_usd_w(case) * self.watts(case) * 3600 / self.wage(case)

    def blind_even_s(self, case: str) -> float:
        """Aligning s on a robot without vision whose cost equals 705's central saving."""
        return self.robot_set_saving("central") * self.watts(case) * 3600 / self.cell_usd_h(case)


def model() -> Model:
    return Model(load(os.path.join(HERE, "data.csv")))


def _row(label: str, vals: list[float], fmt: str = ">10.5f") -> str:
    return f"{label:<52}" + "".join(f"{v:{fmt}}" for v in vals)


def report(m: Model) -> str:
    head = f"{'case':<52}" + "".join(f"{c:>10}" for c in CASES)
    lines = ["Crew placing a module, person-s by step (2 people; insert + fasten 698)", head]
    crew = [m.crew_steps(c) for c in CASES]
    for step in crew[0]:
        lines.append(_row(f"  {step}", [s[step] for s in crew], ">10.1f"))
    lines.append(_row("  total", [sum(s.values()) for s in crew], ">10.1f"))
    lines.append(
        _row(
            "  align share of the steps",
            [s["align holes"] / sum(s.values()) for s in crew],
            ">10.3f",
        )
    )
    for vision, name in ((True, "vision robot"), (False, "robot without vision")):
        lines += ["", f"{name.capitalize()} placing a module, s of its cycle by step", head]
        rs = [m.robot_steps(c, vision) for c in CASES]
        for step in rs[0]:
            lines.append(_row(f"  {step}", [s[step] for s in rs], ">10.1f"))
        cyc = [m.rob.base_cycle_s(c) for c in CASES]
        lines.append(
            _row(
                "  align share of the cycle (705)",
                [s["align holes"] / t for s, t in zip(rs, cyc, strict=True)],
                ">10.3f",
            )
        )
    lines += ["", "Aligning today, USD/W", head]
    for key, name in (
        ("crew", "crew"),
        ("vision", "vision robot"),
        ("blind", "robot without vision"),
    ):
        lines.append(_row(f"  {name}", [m.align_usd_w(key, c) for c in CASES]))
    lines += ["", "Saving if the joint captures the set-down error, USD/W", head]
    for who, key, cap in CAPTURES:
        share = m.captured(key, cap)
        label = f"  {who}, capture {cap:g} mm ({100 * share:.1f} % captured)"
        lines.append(_row(label, [m.saving(key, cap, c) for c in CASES]))
    lines += ["", "Beside the fastening step, USD/W", head]
    lines.append(
        _row("  698 lockbolt fastening, parts + crew time", [m.rob.fastening_698(c) for c in CASES])
    )
    lines.append(
        _row(
            "  698 lockbolt fastening, crew time only",
            [m.fastening_crew_time_usd_w(c) for c in CASES],
        )
    )
    lines.append(
        _row(
            "  705 robot-set fastener, (b) - (c2) at T = 5 s",
            [m.robot_set_saving(c) for c in CASES],
        )
    )
    lines.append(
        _row("  ceiling: bolted crew - TwistClamp crew labour", [m.gap_usd_w(c) for c in CASES])
    )
    lines += ["", "Aligning time at which self-location would match the fastening lever", head]
    lines.append(
        _row(
            "  crew, person-s to equal 698 crew fastening time",
            [m.crew_even_s(c) for c in CASES],
            ">10.1f",
        )
    )
    lines.append(
        _row(
            "  robot w/o vision, s to equal 705 central (T 5 s)",
            [m.blind_even_s(c) for c in CASES],
            ">10.1f",
        )
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    sys.stdout.write(report(model()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
