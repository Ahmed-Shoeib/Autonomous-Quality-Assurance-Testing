# Phase E resource estimate

> The 450-slot estimates below describe the earlier campaign. Recalculate from the [approved schedules](../chatprompt/evaluation-scope-decision.md) and a measured pilot before reserving final provider time.

These are planning estimates from saved development attempts. No final slots were launched. Runtime figures assume serial execution so paired trials can share a deployment safely.

## Measured inputs

| Local cohort | Trials | Fixed mean | Random mean | Live mean | Live model tokens per trial |
| --- | ---: | ---: | ---: | ---: | ---: |
| First pilot | 12 | 5.57 s | 7.54 s | 11.43 s | 3,039 |
| Corrected pilot | 12 | 6.90 s | 3.88 s | 10.36 s | 2,672 |
| Readiness pilot | 12 | 4.23 s | 14.06 s | 4.91 s | 1,708 |

Each pilot has four trials per mode. Use the attempt manifest's `elapsed_seconds` and the report's `budgets_used.model_tokens`. Exclude only absent fields from runtime averages and disclose omissions. The figures here use all completed manifests in the three named pilot folders. They exclude fixture provisioning and private checks.

| Live dashboard attempt | First-to-last tool event | Model tokens recorded | Provider events |
| --- | ---: | ---: | --- |
| Studio first | 4.70 s | 6,798 | One HTTP 400 |
| Booking first | 71.81 s | 7,829 | Two HTTP 400 and nine HTTP 429 |
| Studio rerun | 4.25 s | 6,725 | No logged HTTP 400 or 429 |
| Booking rerun | 42.96 s | 6,433 | One HTTP 400 and six HTTP 429 |

Dashboard figures use the earliest and latest timestamps in `tool_events.jsonl` and omit setup, initial model latency, finalization and private reset time. Keep both first attempts in the evidence. Fixed and random pilot reports recorded zero model tokens.

## Extrapolation for the 450 slots

| Planning assumption | Runner time | Model tokens across 150 live slots |
| --- | ---: | ---: |
| Readiness-pilot means for all three arms | About 58 min | About 256,000 |
| Readiness fixed/random means and 45 s per live slot | About 2 h 38 min | About 987,000 at the two successful dashboard runs' mean of 6,579 |
| Readiness fixed/random means and 90 s per live slot | About 4 h 31 min | About 1.17 million at the largest observed dashboard count of 7,829 |

Multiply the sum of the three per-trial durations by 150. For reset and inspection time, add 450 times the measured deployed reset duration. Ten seconds per reset adds 75 minutes; 30 seconds adds 225 minutes. These are examples until the deployment owner times the resets. Manual pauses, external quota windows, the separate 27 task runs and the additional single-operator arm are outside the table. Before scheduling those cohorts, use their recorded per-arm durations or measure a new declared development rehearsal. The generic pilot is too small and different to forecast their workload precisely.

The configured ceilings were 600 seconds, 60 actions and 60,000 model tokens per trial, with Groq `qwen/qwen3.8-27b`, reasoning effort `none`, at most three retries, a 60-second retry wait cap and zero SDK retries. Applying 600 seconds to all 450 slots gives 75 serial runner hours before resets. The nominal model budget across 150 live slots is 9 million tokens. These are sizing ceilings for the configuration, not billing estimates.

Keep per-trial action and token counts, input/output usage when supplied by the model trace, retries, HTTP 400/429 events and blocked attempts. The report token counter can use an estimate when provider usage is missing, and failed provider requests may have no usage payload. Use provider metering and the approved rate revision to quote monetary cost. Before freezing, record whether the quota window and time available support the complete unchanged experiment.
