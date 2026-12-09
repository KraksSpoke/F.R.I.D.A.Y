# F.R.I.D.A.Y — opgaveliste (slank)

## Fase 1 — Tekst-kerne
- [ ] **T1 Agent i terminal** (M)
  - Accept: `python -m friday` læser tekst, sender til Claude med samtalehistorik, skriver svar. Kort system prompt: Friday, korte talevenlige svar, svar på brugerens sprog. Manglende nøgle og API-fejl giver tydelig besked.
  - Verify: ét assert-test med mocket klient + manuel samtale.
- [ ] **T2 Config** (S): model, sprog og tilladte mapper i én `config.py`; `.gitignore` med `.env`.

**Checkpoint A**

## Fase 2 — Stemme
- [ ] **T3 Tekst til tale** (S) — afh.: T1
  - Accept: svar læses højt, dansk og engelsk; kan afbrydes. Streamer sætning for sætning.
  - Verify: lyttetest.
- [ ] **T4 Push-to-talk** (M) — afh.: T3
  - Accept: hold hotkey, tal, slip, så transskription, svar og tale. Latency logges.
  - Verify: test med WAV-fixture + manuel test på dansk og engelsk.

**Checkpoint B**

## Fase 3 — Handlinger
- [ ] **T5 Tool-loop + bekræftelse** (M) — afh.: T1
  - Accept: tools med JSON-schema; agenten håndterer tool_use/tool_result; `confirm`-tools kræver mundtligt "ja".
  - Verify: test med fake tool; afvist bekræftelse udfører intet.
- [ ] **T6 Tre tools** (M) — afh.: T5
  - `open_app` (whitelist, kun https-URL'er), `find_files` (kun config-mapper, kun læsning, path-traversal blokeret), `system_info` (tid, lydstyrke).
  - Verify: tests for whitelist og `..`; manuel "åbn Notesblok og find min seneste PDF".

**Checkpoint C** — sikkerhedstjek.

## Senere, kun på ønske
Wake word · hukommelse · barge-in · web-søgning · autostart/tray
