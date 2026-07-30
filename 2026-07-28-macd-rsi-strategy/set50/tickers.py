"""SET50 constituents as Yahoo Finance symbols.

This is a hand-maintained snapshot. Yahoo exposes no SET index membership endpoint, and the
Stock Exchange of Thailand reviews SET50 membership semi-annually, so the list below has to be
updated by hand when the index is rebalanced.

Two names were dropped after validating every symbol against Yahoo:

* ``INTUCH`` - delisted in 2025 (merged into GULF); Yahoo returns no price data at all.
* ``BANPU``  - Yahoo returns only 7 rows over a 5 year window, which is a gap on their side
  rather than something the loader can retry around.
"""

SET50_TICKERS = [
    "ADVANC.BK",
    "AOT.BK",
    "AWC.BK",
    "BBL.BK",
    "BCP.BK",
    "BDMS.BK",
    "BEM.BK",
    "BGRIM.BK",
    "BH.BK",
    "BJC.BK",
    "BTS.BK",
    "CBG.BK",
    "CENTEL.BK",
    "COM7.BK",
    "CPALL.BK",
    "CPF.BK",
    "CPN.BK",
    "CRC.BK",
    "DELTA.BK",
    "EA.BK",
    "EGCO.BK",
    "GLOBAL.BK",
    "GPSC.BK",
    "GULF.BK",
    "HMPRO.BK",
    "IVL.BK",
    "KBANK.BK",
    "KCE.BK",
    "KTB.BK",
    "KTC.BK",
    "LH.BK",
    "MINT.BK",
    "MTC.BK",
    "OR.BK",
    "OSP.BK",
    "PTT.BK",
    "PTTEP.BK",
    "PTTGC.BK",
    "RATCH.BK",
    "SAWAD.BK",
    "SCB.BK",
    "SCC.BK",
    "SCGP.BK",
    "TISCO.BK",
    "TLI.BK",
    "TOP.BK",
    "TRUE.BK",
    "TTB.BK",
    "TU.BK",
    "WHA.BK",
]
