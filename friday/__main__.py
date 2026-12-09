import os
import sys

import anthropic

from .agent import Agent


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY mangler. Saet den som miljoevariabel og genstart terminalen.")
    agent = Agent()
    print("F.R.I.D.A.Y klar. Skriv 'exit' for at afslutte.")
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
            print(agent.ask(text))
        except anthropic.APIError as e:
            print(f"[fejl] {e}")


main()
