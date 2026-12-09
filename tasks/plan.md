# Plan: F.R.I.D.A.Y (slank version)

Stemmeassistent til Windows i Python. Princip: byg den mindste kæde, der virker, og lad hver fase give en brugbar Friday.

## Antagelser
- Windows 10, Python 3.11+, mikrofon og højttalere.
- Hjerne: Claude API med tool use. `ANTHROPIC_API_KEY` som miljøvariabel, aldrig i kode.
- Tale til tekst: `faster-whisper` lokalt (dansk og engelsk). Tekst til tale: `edge-tts` (god dansk stemme, kræver internet), Windows SAPI som offline-fallback.
- Aktivering: hotkey (push-to-talk) i V1. Wake word kun hvis hotkey ikke er nok.
- PC-handlinger er whitelist-baserede. Ingen shell-adgang.

## Kæde
```
hotkey → mic → STT → Claude (+tools) → TTS → højttaler
```
Én fil pr. led (`stt.py`, `tts.py`, `agent.py`, `tools.py`, `main.py`). Ingen interfaces, før der findes to backends.

## Faser
1. **Tekst-kerne** (T1–T2): chat med Claude i terminalen. *Checkpoint A.*
2. **Stemme** (T3–T4): Friday taler, og du taler med hotkey. *Checkpoint B: loop under 3 s fra slip af hotkey til første lyd.*
3. **Handlinger** (T5–T6): tool-loop med bekræftelse, derefter åbn apps/URL'er og find filer. *Checkpoint C: sikkerhedstjek af tools.*
4. **Valgfrit, kun hvis du savner det:** wake word, hukommelse, barge-in, autostart/tray, web-søgning.

## Risici
| Risiko | Afhjælpning |
|---|---|
| Høj latency | Stream svar fra Claude og tal sætning for sætning; `faster-whisper` small/int8 |
| Dansk STT/TTS-kvalitet | Test i T3/T4, skift model, hvis den er dårlig |
| Tools kan skade systemet | Whitelist, bekræftelse, kun læseadgang til filer, ingen shell |
| Tool-resultater indeholder instruktioner | Behandles som data; kun brugerens tale er instruktion |
