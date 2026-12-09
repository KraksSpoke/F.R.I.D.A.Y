import sys

from . import config
from .agent import Agent
from .backends import BackendError, make_backend
from .tts import Speaker


def main():
    try:
        backend = make_backend()
    except Exception as e:  # e.g. Anthropic client raises when the key is missing
        sys.exit(f"Kunne ikke starte ({config.BACKEND}): {e}")
    if hasattr(backend, "warm_up"):
        try:
            backend.warm_up()
        except BackendError as e:
            print(f"[fejl] {e}")
    agent = Agent(backend)
    speaker = Speaker() if config.TTS_ENABLED else None
    print(f"F.R.I.D.A.Y klar ({config.BACKEND}). Skriv 'exit' for at afslutte.")
    while True:
        try:
            text = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() in ("exit", "quit"):
            break
        if not text:
            continue
        try:
            for sentence in agent.ask_stream(text):
                print(sentence, flush=True)
                if speaker:
                    speaker.say(sentence)
        except BackendError as e:
            print(f"[fejl] {e}")
        if speaker:
            speaker.wait()
    if speaker:
        speaker.close()


main()
