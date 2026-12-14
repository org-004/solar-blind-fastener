"""Flow curves for the decks: Voce hardening fitted to yield, tensile strength and uniform strain.

sigma(ep) = s0 + q (1 - exp(-b ep)); q and b are set so that necking (Considere: d sigma / d eps =
sigma) falls at the true uniform strain eu with the engineering strength rm there.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Metal:
    name: str
    e: float  # Young's modulus [MPa]
    nu: float
    rp: float  # 0.2 % proof stress [MPa]
    rm: float  # tensile strength [MPa]
    eu: float  # true uniform strain at necking [-]
    source: str

    def voce(self) -> tuple[float, float, float]:
        """(s0, q, b) of the Voce curve."""
        s = self.rm * math.exp(self.eu)  # true stress at necking
        k = (s - self.rp) / (self.eu * s)  # (e^x - 1) / x = k with x = b eu
        if k <= 1.0:
            raise ValueError(f"{self.name}: rm/rp/eu admit no Voce fit")
        lo, hi = 1e-9, 50.0
        for _ in range(200):
            mid = (lo + hi) / 2
            if math.expm1(mid) / mid < k:
                lo = mid
            else:
                hi = mid
        b = lo / self.eu
        q = s * math.exp(lo) / b
        return self.rp, q, b

    def stress(self, ep: float) -> float:
        s0, q, b = self.voce()
        return s0 + q * (1 - math.exp(-b * ep))

    def card(self) -> str:
        """*MATERIAL cards: elastic and an isotropic plastic table to 200 % plastic strain."""
        pts = [0.0, 0.002, 0.005, 0.01, 0.02, 0.04, 0.06, 0.08, 0.1, 0.15, 0.2, 0.3, 0.5, 1.0, 2.0]
        rows = "\n".join(f"{self.stress(ep):.6g},{ep:.6g}" for ep in pts)
        return f"*MATERIAL,NAME={self.name}\n*ELASTIC\n{self.e},{self.nu}\n*PLASTIC\n{rows}\n"


# Frame alloys. EN 755-2 minima for extruded profiles (wall <= 3 mm); uniform strain is ours.
AL6063_T6 = Metal("AL6063T6", 69_500, 0.33, 170, 215, 0.06, "EN 755-2 min (T6, t<=10); eu ours")
AL6063_T6_TYP = Metal("AL6063T6TYP", 69_500, 0.33, 214, 241, 0.08, "ASM typical; eu ours")
AL6063_T5 = Metal("AL6063T5", 69_500, 0.33, 130, 175, 0.06, "EN 755-2 min (T5, t<=3); eu ours")
AL6005_T6 = Metal("AL6005T6", 69_500, 0.33, 225, 270, 0.06, "EN 755-2 min (T6 open, t<=5); eu ours")
# The ETA-13/0255 test sheets are classed by strength only (Rm >= 165 / >= 215 MPa): the proof
# stress and uniform strain are ours (an H-temper sheet at the class minimum).
ETA_SHEET_A = Metal(
    "ETASHEETA", 70_000, 0.33, 130, 165, 0.05, "ETA-13/0255 class A Rm>=165; rp, eu ours"
)
# A folded leg of a stock rivet sleeve (run 721): low-carbon cold-heading steel as formed; ours
# (no maker publishes a sleeve's flow curve).
SLEEVE_STEEL = Metal("SLEEVESTEEL", 200_000, 0.30, 350, 450, 0.10, "low-carbon sleeve; ours")
SLEEVE_HARD = Metal("SLEEVEHARD", 200_000, 0.30, 700, 850, 0.06, "bound, twice SLEEVE_STEEL; ours")
# The bulb: 400-series stainless, kept elastic (its forming is not modelled).
STEEL = Metal("STEEL", 200_000, 0.30, 1e9, 2e9, 0.1, "elastic, generic stainless")
