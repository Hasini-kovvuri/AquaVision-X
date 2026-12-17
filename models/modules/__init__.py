"""AquaVision-X modules (REC-003, REC-004). Status: written, not executed (RISK-006)."""

from models.modules.dc_edge_prior import DC_EdgePrior
from models.modules.degradation import DegradationEmbedding, DegradationEstimator, ImageTap
from models.modules.lacfm_dc import LACFM_DC

AVX_MODULE_TYPES = (ImageTap, DegradationEstimator, LACFM_DC, DC_EdgePrior)
AVX_GATED_MODULE_TYPES = (LACFM_DC, DC_EdgePrior)  # modules with a learnable residual scalar `lam`

__all__ = [
    "ImageTap",
    "DegradationEstimator",
    "DegradationEmbedding",
    "LACFM_DC",
    "DC_EdgePrior",
    "AVX_MODULE_TYPES",
    "AVX_GATED_MODULE_TYPES",
]
