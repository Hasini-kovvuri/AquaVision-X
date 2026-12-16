# Future Research Directions

**Last updated:** 2026-12-16 · **Version:** 0.1 (Cycle 1) · **Change summary:** Initialised with author-stated directions from the supplied papers.

| Direction | Source | Tag | In AquaVision-X scope? |
|---|---|---|---|
| Model compression / lightweight design of adaptive refinement and alignment | [tian2026feapn](literature_review.md#tian2026feapn) §5 p.20–21 | `[STATED]` | Yes, as motivation ([GAP-001](research_gap_analysis.md#gap-001)) |
| Frequency-adaptive mechanisms for other underwater tasks | same, p.21 | `[STATED]` | No |
| Multi-object tracking, sonar fusion, sea trials, cross-domain adaptation | [li2026yolocab](literature_review.md#li2026yolocab) conclusion (HTML) | `[STATED]` | **No.** PROJECT_DIRECTION §2 scope; cross-domain excluded by [DEC-001](../tracking/decisions.md#dec-001) |
| Standardised benchmarking, embedded profiling, physics-aware augmentation, multi-modal training | [tiwari2026review](literature_review.md#tiwari2026review) §12 p.56 | `[STATED]` | Partly: standardised reporting yes; embedded/AUV hardware no ([DEC-002](../tracking/decisions.md#dec-002)) |
| Degradation-conditioned kernel selection (alternative LACFM) | [architecture_comparison.md §1](architecture_comparison.md#lacfm) | `[INFERRED-OPPORTUNITY]` | Candidate, needs a Cycle 2 search |
| Spatially adaptive FullPAD gate (alternative LBAM) | [architecture_comparison.md §2](architecture_comparison.md#lbam) | `[INFERRED-OPPORTUNITY]` | Candidate for the V2 Stage 1 |
| Constrained high-pass boundary prior (alternative BPA) | [architecture_comparison.md §3](architecture_comparison.md#bpa) | `[INFERRED-OPPORTUNITY]` | Candidate for the V3 Stage 1 |

## Links
- **Depends on:** [literature_review.md](literature_review.md), [architecture_comparison.md](architecture_comparison.md)
- **Used by:** future Stage 1 cycles (V2–V4)
