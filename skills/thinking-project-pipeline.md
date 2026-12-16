---
name: thinking-project-pipeline
description: Pipeline for any deep-thinking project (trading systems, quant models, architecture, research): frame the math first, gather evidence, consult strongest available models (Google AI Studio Gemini highest thinking, etc.) as advisors not authorities, build in gated phases, validate out-of-sample, ship repo + report. Use whenever user asks for a complex plan/system/research build.
---

# Thinking Project Pipeline

## Principle
Models advise, evidence decides. A stronger model's plan is a hypothesis until measured. Never promise outcomes (profit, virality, accuracy) the evidence has not earned.

## Pipeline (gated — do not skip)
0. **Frame:** outcome, constraints, capital/time, what "done/proven" means numerically. State blockers/approvals FIRST.
1. **Math first:** formulas + scenario table before building (expectancy, Kelly, ruin, compounding, sample size). If math says infeasible, say so with numbers and the nearest feasible target.
2. **Evidence sweep:** local skills/repos/memory first (skill-first rule), then web research with sources, then real-world data (real trades, real users, real prices).
3. **Model council:** consult strongest free/available models (Google AI Studio: sign in with user's Google account, pick strongest model in picker, highest thinking level) with a precise prompt containing constraints + evidence. Record model name, thinking level, date, full output in repo `ai-studio/`. Cross-check its math independently — recompute every number.
4. **Design:** architecture, signal/rule definitions exact enough to code, risk engine before entries.
5. **Build smallest testable version.** Complete runnable files, no TODOs.
6. **Validate:** out-of-sample, costs included, baseline A/B, pre-registered gate (e.g. ≥200 trades, DSR≥0.65). Tuning to result = restart validation.
7. **Paper/micro live** only after gate; scale by measured edge (fraction-Kelly).
8. **Ship:** repo with README, plan, math, evidence, results (including failures), next gates. Report counts request-by-request.

## AI Studio protocol
- URL: https://aistudio.google.com/prompts/new_chat — use user's existing Google account, never create accounts or enter passwords in chat (secure login flow only).
- Verify actual model names in picker at runtime; never invent model names (e.g. if user names a model that is not listed, report what IS listed and use strongest).
- Set thinking/reasoning to highest available; screenshot/record settings.
- Prompt template: role + goal + constraints + evidence numbers + required output (formulas, table, sensitivity, honesty about feasibility).
- Save output verbatim with attribution; label model claims Hypothesis until recomputed.

## Anti-patterns
Guaranteed-profit framing, cherry-picked windows, survivorship-only samples, leverage to compensate for no edge, skipping gates because a model sounded confident.
