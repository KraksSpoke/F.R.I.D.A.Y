import json
import os
import queue
import struct
import threading
import urllib.request

import winsound

from . import config


def fish_wav(text):
    """WAV bytes from Fish Audio, or None when no FISH_API_KEY is set."""
    key = os.environ.get("FISH_API_KEY")
    if not key:
        return None
    req = urllib.request.Request(
        "https://api.fish.audio/v1/tts",
        json.dumps({"text": text, "reference_id": config.FISH_VOICE_ID, "format": "wav"}).encode(),
        {"Authorization": f"Bearer {key}", "model": config.FISH_MODEL, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return fix_wav(r.read())


def fix_wav(data):
    """Fish streams WAV with 0xFFFFFFFF sizes in the header, which crashes winsound; write the real ones."""
    if data[:4] != b"RIFF" or data[36:40] != b"data":
        raise ValueError("uventet lydformat fra Fish Audio")
    return data[:4] + struct.pack("<I", len(data) - 8) + data[8:40] + struct.pack("<I", len(data) - 44) + data[44:]


def play_wav(data):
    winsound.PlaySound(data, winsound.SND_MEMORY)


_sapi = None


def sapi_say(text):
    """Offline fallback: the Windows voice (English only unless a Danish voice is installed)."""
    global _sapi
    if _sapi is None:
        import pyttsx3

        _sapi = pyttsx3.init()
    _sapi.say(text)
    _sapi.runAndWait()


class Speaker:
    """Speaks sentences in order. Synthesises the next one while the current one plays."""

    def __init__(self, synth=fish_wav, play=play_wav, fallback=sapi_say):
        self._synth, self._play, self._fallback = synth, play, fallback
        self._text, self._audio = queue.Queue(), queue.Queue()
        self._warned = False
        self._threads = [
            threading.Thread(target=self._synth_loop, daemon=True),
            threading.Thread(target=self._play_loop, daemon=True),
        ]
        for t in self._threads:
            t.start()

    def say(self, text):
        self._text.put(text)

    def wait(self):
        self._text.join()
        self._audio.join()

    def close(self):
        """Stop the worker threads; exiting with them mid-call crashed Python on Windows."""
        self._text.put(None)
        for t in self._threads:
            t.join()

    def _warn(self, e):
        if not self._warned:  # one note, not one per sentence
            self._warned = True
            print(f"[tale] Fish Audio fejlede ({e}); bruger Windows-stemmen")

    def _synth_loop(self):
        while True:
            text = self._text.get()
            if text is None:
                self._audio.put(None)
                return
            try:
                wav = self._synth(text)
            except Exception as e:
                self._warn(e)
                wav = None
            self._audio.put((text, wav))
            self._text.task_done()

    def _play_loop(self):
        while True:
            item = self._audio.get()
            if item is None:
                return
            text, wav = item
            try:
                self._play(wav) if wav else self._fallback(text)
            except Exception as e:
                print(f"[tale] kunne ikke afspille: {e}")
            self._audio.task_done()
