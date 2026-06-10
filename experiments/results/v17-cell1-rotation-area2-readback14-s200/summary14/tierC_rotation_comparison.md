# Tier-C Readback Comparison (Paper-14*)

Root: `outputs/v17-cell1-rotation-area2-readback14-s200`

| condition | envelope_clean | attribution | decision_B | FRG_ratio_B | LCE_C_auc | DeltaRLI_auc | mode_rb | forcing_like_rb | rot_cfl_status_rb |
|---|---|---|---|---:|---:|---:|---|---|---|
| baseline-off | true | beta_only_attributable | Pass | 0.8676268460738132 | null | null | off |  |  |
| gaussian-weak-half | true | beta_only_attributable | Fail | 0.5943775457904309 | null | null | warmup_vortex |  |  |
| gaussian-weak-full | false | non_attributable_rotation_envelope | Fail | 0.49279021043359084 | null | null | warmup_vortex |  |  |
| gaussian-strong-half | true | beta_only_attributable | Fail | 0.4899776361987416 | null | null | warmup_vortex |  |  |
| gaussian-strong-full | false | non_attributable_rotation_envelope | Fail | 0.4382260155874473 | null | null | warmup_vortex |  |  |
| ring-weak-half | true | beta_only_attributable | Fail | 0.3692161536137368 | null | null | warmup_vortex |  |  |
| ring-weak-full | true | beta_only_attributable | Fail | 0.5180597238181467 | null | null | warmup_vortex |  |  |
| ring-strong-half | true | beta_only_attributable | Fail | 0.6211031973985902 | null | null | warmup_vortex |  |  |
| ring-strong-full | true | beta_only_attributable | Fail | 0.18526465724669922 | null | null | warmup_vortex |  |  |
