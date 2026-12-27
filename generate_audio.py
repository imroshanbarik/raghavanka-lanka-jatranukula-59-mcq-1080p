# -*- coding: utf-8 -*-
"""
Regenerates ALL 120 Odia male teacher narration clips for ରାଘବଙ୍କ ଲଙ୍କା ଯାତ୍ରାନୁକୂଳ
using the preferred previous engine: sulabhkatiyar/indic-tiny-tts-odia (ONNX, 24 kHz)
plus silky procedural SFX (intro chord, whoosh, 3-2-1 ticks, reveal chime).
"""
import json, os, sys, time
import numpy as np
import soundfile as sf

MODEL_DIR = "/home/antigravity/.cache/huggingface/hub/models--sulabhkatiyar--indic-tiny-tts-odia/snapshots/e1791a9da17c5f9c53128823b1b3d2b4046525bf"
BASE_DIR = "/home/antigravity/rlj_video"
sys.path.insert(0, MODEL_DIR)
sys.path.insert(0, BASE_DIR)

from indic_tiny_tts import TinyTTSOnnx
from mcqs_data import MCQS, INTRO_TTS, OUTRO_TTS

SR = 24000
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)


def normalize_audio(wav, target_rms=0.14, peak_limit=0.92):
    wav = np.asarray(wav, dtype=np.float32)
    wav = wav * (target_rms / (np.sqrt(np.mean(wav ** 2)) + 1e-8))
    peak = np.max(np.abs(wav))
    return wav * (peak_limit / peak) if peak > peak_limit else wav


def make_tick(freq=660.0, dur=0.14):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.exp(-t * 32.0) * (1 - np.exp(-t * 400.0))
    return (0.30 * (np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * 2 * freq * t)) * env).astype(np.float32)


def make_reveal_chime():
    t = np.linspace(0, 0.85, int(SR * 0.85), endpoint=False)
    sig = np.zeros_like(t)
    for freq, start, amp in [(523.25, 0.00, 0.16), (659.25, 0.09, 0.16), (783.99, 0.18, 0.20)]:
        m = t >= start; dt = t[m] - start
        sig[m] += amp * (np.sin(2*np.pi*freq*dt) + 0.2*np.sin(2*np.pi*2*freq*dt)) * np.exp(-dt*4.8) * (1 - np.exp(-dt*180.0))
    peak = np.max(np.abs(sig)) + 1e-8
    return (sig * (0.55 / peak) if peak > 0.55 else sig).astype(np.float32)


def make_intro_chime():
    t = np.linspace(0, 1.6, int(SR * 1.6), endpoint=False)
    sig = np.zeros_like(t)
    for freq, start, amp in [(261.63, 0.0, 0.13), (392.00, 0.10, 0.11), (523.25, 0.22, 0.12), (659.25, 0.36, 0.09)]:
        m = t >= start; dt = t[m] - start
        sig[m] += amp * (np.sin(2*np.pi*freq*dt) + 0.18*np.sin(2*np.pi*2*freq*dt)) * np.exp(-dt*2.2) * (1 - np.exp(-dt*45.0))
    return np.clip(sig, -0.6, 0.6).astype(np.float32)


def make_question_whoosh():
    t = np.linspace(0, 0.28, int(SR * 0.28), endpoint=False)
    return (0.12 * np.sin(2*np.pi*np.cumsum(420.0 + 180.0*(t/0.28))/SR) * (np.sin(np.pi*t/0.28)**1.5)).astype(np.float32)


def clean_text(text: str) -> str:
    t = text.replace("_______", "ଖାଲି ସ୍ଥାନ")
    t = t.replace("‘", "").replace("’", "").replace("“", "").replace("”", "")
    t = t.replace("—", ", ").replace("–", ", ").replace("/", " କିମ୍ବା ")
    t = t.replace("?", " ?").replace("  ", " ").strip()
    return t


def q_tts(q: dict) -> str:
    o = q["options"]
    return (
        f"ପ୍ରଶ୍ନ ନମ୍ବର {q['id']}। {clean_text(q['question'])} "
        f"ବିକଳ୍ପ ଗୁଡ଼ିକ ହେଲା: "
        f"କ, {clean_text(o['କ'])}। "
        f"ଖ, {clean_text(o['ଖ'])}। "
        f"ଗ, {clean_text(o['ଗ'])}। "
        f"ଘ, {clean_text(o['ଘ'])}।"
    )


def a_tts(q: dict) -> str:
    ak = q["answer"]
    return f"ସଠିକ୍ ଉତ୍ତର ହେଉଛି ବିକଳ୍ପ {ak}, {clean_text(q['options'][ak])}। {clean_text(q['explanation'])}"


def main():
    t0 = time.time()
    print("Loading TinyTTSOnnx (sulabhkatiyar/indic-tiny-tts-odia, male teacher voice)...", flush=True)
    tts = TinyTTSOnnx.from_pretrained(MODEL_DIR)

    for name, arr in [
        ("sfx_tick_3.wav", make_tick(620.0)), ("sfx_tick_2.wav", make_tick(690.0)),
        ("sfx_tick_1.wav", make_tick(780.0)), ("sfx_reveal.wav", make_reveal_chime()),
        ("sfx_intro.wav", make_intro_chime()), ("sfx_next.wav", make_question_whoosh()),
    ]:
        sf.write(os.path.join(AUDIO_DIR, name), arr, SR)

    durations = {}

    def synth(key, text, seed):
        out = os.path.join(AUDIO_DIR, f"{key}.wav")
        wav = normalize_audio(tts.synthesize(text, voice="male", speed=0.95, seed=seed))
        fade = int(SR * 0.015)
        if len(wav) > 2 * fade:
            wav[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
            wav[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
        sf.write(out, wav, SR)
        durations[key] = round(len(wav) / float(SR), 4)
        return durations[key]

    print(f"[INTRO] {synth('intro', INTRO_TTS, 42):.2f}s", flush=True)
    for q in MCQS:
        qid = q["id"]
        dq = synth(f"q{qid:02d}", q_tts(q), 42 + qid)
        da = synth(f"a{qid:02d}", a_tts(q), 142 + qid)
        if qid % 5 == 0 or qid == 1 or qid == len(MCQS):
            print(f"[Q{qid:02d}/{len(MCQS)}] q={dq:.2f}s a={da:.2f}s ({time.time()-t0:.1f}s)", flush=True)
    print(f"[OUTRO] {synth('outro', OUTRO_TTS, 242):.2f}s", flush=True)

    json.dump(durations, open(os.path.join(AUDIO_DIR, "durations.json"), "w"), indent=2)
    print(f"DONE! Total speech={sum(durations.values())/60:.2f} min in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
