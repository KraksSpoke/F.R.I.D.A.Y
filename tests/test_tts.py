import struct

import pytest

from friday.tts import Speaker, fix_wav


def test_fix_wav_writes_real_sizes():
    bad = b"RIFF" + b"\xff" * 4 + b"WAVEfmt " + b"\x00" * 20 + b"data" + b"\xff" * 4 + b"\x01\x02" * 10
    out = fix_wav(bad)
    assert struct.unpack("<I", out[4:8])[0] == len(out) - 8
    assert struct.unpack("<I", out[40:44])[0] == 20 and out[44:] == bad[44:]
    with pytest.raises(ValueError):
        fix_wav(b"not a wav" * 10)


def test_plays_in_order_and_falls_back_when_synth_fails():
    played = []

    def synth(t):
        if t == "to":
            raise RuntimeError("net down")
        return t.encode()

    s = Speaker(synth=synth, play=lambda b: played.append(b.decode()), fallback=lambda t: played.append("sapi:" + t))
    for t in ["et", "to", "tre"]:
        s.say(t)
    s.wait()
    assert played == ["et", "sapi:to", "tre"]


def test_no_key_uses_fallback():
    played = []
    s = Speaker(synth=lambda t: None, play=played.append, fallback=lambda t: played.append("sapi:" + t))
    s.say("hej")
    s.wait()
    s.close()
    assert played == ["sapi:hej"]
    assert not any(t.is_alive() for t in s._threads)
