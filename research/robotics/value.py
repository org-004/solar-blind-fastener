"""What a fastener a robot can set alone is worth per installed watt, from data.csv.

Run: python3 -I research/robotics/value.py
Prints, in USD/W with low, central and high cases, the cost of module installation
(a) by a crew (research/installation, task 698), (b) by a robot with people fastening
behind it, as deployed today, and (c) by a robot alone that sets n fasteners a module at
T seconds each plus a move; then the saving (b) - (c) beside 698's fastening baseline.
Part cost is left out of (a), (b) and (c): it is the same joint in (a) and (b), and the
fastener's own part saving is 698's figure. "low" is the low-cost case in every column.
"""

import csv
import importlib.util
import os
import sys
from types import ModuleType

CASES = ("low", "central", "high")
T_S = (2.0, 5.0, 10.0)
HERE = os.path.dirname(os.path.abspath(__file__))
INSTALL = os.path.join(HERE, "..", "installation")

Data = dict[str, dict[str, float]]


def _baseline() -> ModuleType:
    spec = importlib.util.spec_from_file_location("baseline", os.path.join(INSTALL, "baseline.py"))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


BASE = _baseline()


def load(path: str) -> Data:
    with open(path, newline="") as f:
        return {r["term"]: {c: float(r[c]) for c in CASES} for r in csv.DictReader(f)}


class Model:
    """The robot inputs (data.csv) with 698's crew inputs (installation/data.csv)."""

    def __init__(self, robot: Data, crew: dict[tuple[str, str], dict[str, float]]) -> None:
        self.r = robot
        self.crew = crew

    def v(self, term: str, case: str) -> float:
        return self.r[term][case]

    def watts(self, case: str) -> float:
        return float(BASE.val(self.crew, "all", "module_w", case))

    def wage(self, case: str) -> float:
        """Loaded crew rate, USD/h (698)."""
        return float(BASE.rate(self.crew, case))

    def robot_usd_h(self, case: str) -> float:
        return self.v("robot_usd_h", case)

    def crew_usd_w(self, case: str) -> float:
        """(a) whole-module installation by a crew, labour only (698's context line)."""
        s = BASE.val(self.crew, "context", "module_install_s", case)
        return float(s) / 3600 * self.wage(case) / self.watts(case)

    def base_cycle_s(self, case: str) -> float:
        return 3600 / self.v("rate_mod_h", case)

    def robot_with_people(self, case: str) -> tuple[float, float]:
        """(b): (USD/W, share of the cost that is the people fastening)."""
        hours = self.base_cycle_s(case) / 3600
        fast = self.v("people_fast", case) * self.wage(case) * hours
        rest = (self.v("people_ops", case) * self.wage(case) + self.robot_usd_h(case)) * hours
        return (fast + rest) / self.watts(case), fast / (fast + rest)

    def fasten_s(self, case: str, t: float) -> float:
        return self.v("n_fast", case) * (t + self.v("move_s", case))

    def robot_alone(self, case: str, t: float, second_arm: bool = False) -> tuple[float, float]:
        """(c): (USD/W, share of the cycle spent fastening). One tool on the robot's path,
        or a second arm (Maximo's layout) that fastens while the first fetches the next module."""
        base, fasten = self.base_cycle_s(case), self.fasten_s(case, t)
        robot_h = self.robot_usd_h(case)
        if second_arm:
            cycle = max(base, fasten)
            robot_h *= 1 + self.v("arm2_frac", case)
        else:
            cycle = base + fasten
        usd = (self.v("people_ops", case) * self.wage(case) + robot_h) * cycle / 3600
        return usd / self.watts(case), fasten / cycle

    def break_even_t(self, case: str) -> float:
        """T (s a fastener, one tool) at which (c) costs the same as (b)."""
        saved = self.v("people_fast", case) * self.wage(case) * self.base_cycle_s(case)
        per_s = self.v("people_ops", case) * self.wage(case) + self.robot_usd_h(case)
        return saved / per_s / self.v("n_fast", case) - self.v("move_s", case)

    def hidden_t(self, case: str) -> float:
        """Longest T (s a fastener) a second arm can take without lengthening the cycle."""
        return self.base_cycle_s(case) / self.v("n_fast", case) - self.v("move_s", case)

    def implied_robot_usd_h(self, case: str) -> float:
        """Robot cost an hour that would make a vendor's claimed saving true against its own
        manual benchmark (a check on robot_capex, not an input)."""
        manual = self.v("manual_person_s", case) / 3600 * self.wage(case)
        target = (1 - self.v("claim_saving", case)) * manual
        people = (self.v("people_ops", case) + self.v("people_fast", case)) * self.wage(case)
        return target * self.v("rate_mod_h", case) - people

    def fastening_698(self, case: str) -> float:
        return float(BASE.fastening(self.crew, "lockbolt", case)[2])


def model() -> Model:
    crew = BASE.load(os.path.join(INSTALL, "data.csv"))
    return Model(load(os.path.join(HERE, "data.csv")), crew)


def _row(label: str, vals: list[float], fmt: str = ">10.5f") -> str:
    return f"{label:<58}" + "".join(f"{v:{fmt}}" for v in vals)


def report(m: Model) -> str:
    lines = ["Module installation cost, USD/W, labour + robot (parts excluded)"]
    lines.append(f"{'case':<58}" + "".join(f"{c:>10}" for c in CASES))
    lines.append(_row("(a) crew, whole module (698)", [m.crew_usd_w(c) for c in CASES]))
    b = [m.robot_with_people(c) for c in CASES]
    lines.append(_row("(b) robot places, people fasten (today)", [x[0] for x in b]))
    for t in T_S:
        c_ = [m.robot_alone(c, t)[0] for c in CASES]
        lines.append(_row(f"(c) robot alone, one tool, T = {t:g} s", c_))
    for t in T_S:
        c_ = [m.robot_alone(c, t, second_arm=True)[0] for c in CASES]
        lines.append(_row(f"(c2) robot alone, second fastening arm, T = {t:g} s", c_))
    lines += ["", "Saving (b) - (c), USD/W, beside 698's crew fastening baseline"]
    for t in T_S:
        lines.append(
            _row(
                f"(b) - (c), one tool, T = {t:g} s",
                [m.robot_with_people(c)[0] - m.robot_alone(c, t)[0] for c in CASES],
            )
        )
    for t in T_S:
        lines.append(
            _row(
                f"(b) - (c2), second arm, T = {t:g} s",
                [m.robot_with_people(c)[0] - m.robot_alone(c, t, True)[0] for c in CASES],
            )
        )
    lines.append(
        _row("698 lockbolt fastening by crew, parts + time", [m.fastening_698(c) for c in CASES])
    )
    lines += ["", "Fastening's share and the target"]
    lines.append(
        _row("share of (b)'s cost that is people fastening", [b_[1] for b_ in b], ">10.3f")
    )
    for t in T_S:
        lines.append(
            _row(
                f"share of (c)'s cycle spent fastening, T = {t:g} s",
                [m.robot_alone(c, t)[1] for c in CASES],
                ">10.3f",
            )
        )
    lines.append(_row("robot cycle (b), s a module", [m.base_cycle_s(c) for c in CASES], ">10.1f"))
    lines.append(
        _row("break-even T, one tool, s a fastener", [m.break_even_t(c) for c in CASES], ">10.2f")
    )
    lines.append(
        _row(
            "longest T hidden by a second arm, s a fastener",
            [m.hidden_t(c) for c in CASES],
            ">10.2f",
        )
    )
    lines.append(_row("robot cost, USD/h (input)", [m.robot_usd_h(c) for c in CASES], ">10.1f"))
    lines.append(
        _row(
            "robot cost implied by vendor saving claims, USD/h",
            [m.implied_robot_usd_h(c) for c in CASES],
            ">10.1f",
        )
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    sys.stdout.write(report(model()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
