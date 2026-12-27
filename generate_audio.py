# -*- coding: utf-8 -*-
"""
Generates Odia teacher narration clips using Meta MMS VITS (facebook/mms-tts-ory)
plus silky 24 kHz procedural SFX (intro chord, whoosh, 3-2-1 ticks, reveal chime).
All MMS 16 kHz speech is cleanly polyphase-upsampled to 24 kHz to blend smoothly with SFX.
"""
import json, os, re, sys, time
import numpy as np
import soundfile as sf
import torch
from scipy.signal import resample_poly
from transformers import VitsModel, AutoTokenizer

BASE_DIR = "/home/antigravity/rlj_video"
sys.path.insert(0, BASE_DIR)
from mcqs_data import MCQS, INTRO_TTS, OUTRO_TTS, build_question_phrases, build_answer_phrases, clean_for_mms

SR = 24000
MMS_SR = 16000
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)


def normalize_audio(wav: np.ndarray, target_rms: float = 0.14, peak_limit: float = 0.92) -> np.ndarray:
    wav = np.asarray(wav, dtype=np.float32)
    rms = np.sqrt(np.mean(wav ** 2)) + 1e-8
    wav = wav * (target_rms / rms)
    peak = np.max(np.abs(wav))
    return wav * (peak_limit / peak) if peak > peak_limit else wav


def fade_edges(wav: np.ndarray, ms: float = 15.0) -> np.ndarray:
    n = int(SR * ms / 1000.0)
    if len(wav) > 2 * n:
        wav[:n] *= np.linspace(0, 1, n, dtype=np.float32)
        wav[-n:] *= np.linspace(1, 0, n, dtype=np.float32)
    return wav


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


def main():
    t0 = time.time()
    torch.set_num_threads(4)
    print("Loading Meta MMS VITS (facebook/mms-tts-ory)...", flush=True)
    tok = AutoTokenizer.from_pretrained("facebook/mms-tts-ory")
    model = VitsModel.from_pretrained("facebook/mms-tts-ory")
    model.eval()
    # Slightly calmer teacher cadence (default speaking_rate is 1.0)
    model.config.speaking_rate = 0.94
    allowed = set(tok.get_vocab().keys())

    def sanitize_phrase(text: str) -> str:
        t = clean_for_mms(text)
        t = t.replace(",", " ").replace("?", " ").replace("!", " ").replace(".", " ").replace(":", " ").replace(";", " ")
        t = "".join(ch if ch in allowed else " " for ch in t)
        return re.sub(r"\s+", " ", t).strip()

    def synth_phrase(text: str) -> np.ndarray:
        p = sanitize_phrase(text)
        if not p:
            return np.zeros(int(SR * 0.1), dtype=np.float32)
        inp = tok(p, return_tensors="pt")
        with torch.no_grad():
            wav_16k = model(**inp).waveform[0].cpu().numpy().astype(np.float32)
        # Upsample 16k -> 24k cleanly (factor 3/2)
        wav_24k = resample_poly(wav_16k, 3, 2).astype(np.float32)
        # Trim very quiet head/tail silence conservatively
        thr = 0.012 * (np.max(np.abs(wav_24k)) + 1e-8)
        nz = np.where(np.abs(wav_24k) > thr)[0]
        if len(nz) > 0:
            s = max(0, int(nz[0]) - int(SR * 0.03))
            e = min(len(wav_24k), int(nz[-1]) + int(SR * 0.05))
            wav_24k = wav_24k[s:e]
        return fade_edges(wav_24k, 12.0)

    def synth_phrases(key: str, phrases: list[str], gap_s: float = 0.24) -> float:
        out = os.path.join(AUDIO_DIR, f"{key}.wav")
        if os.path.exists(out) and os.path.getsize(out) > 1000:
            d, sr = sf.read(out)
            durations[key] = round(len(d) / float(sr), 4)
            return durations[key]
        pieces = []
        gap = np.zeros(int(SR * gap_s), dtype=np.float32)
        for i, ph in enumerate(phrases):
            # Support optional comma pause inside short option prompt "କ, ଉପେନ୍ଦ୍ର ଭଞ୍ଜ"
            sub = [x.strip() for x in ph.split(",") if x.strip()]
            for j, sp in enumerate(sub):
                pieces.append(synth_phrase(sp))
                if j < len(sub) - 1:
                    pieces.append(np.zeros(int(SR * 0.14), dtype=np.float32))
            if i < len(phrases) - 1:
                pieces.append(gap)
        wav = normalize_audio(np.concatenate(pieces))
        sf.write(out, wav, SR)
        durations[key] = round(len(wav) / float(SR), 4)
        return durations[key]

    for name, arr in [
        ("sfx_tick_3.wav", make_tick(620.0)), ("sfx_tick_2.wav", make_tick(690.0)),
        ("sfx_tick_1.wav", make_tick(780.0)), ("sfx_reveal.wav", make_reveal_chime()),
        ("sfx_intro.wav", make_intro_chime()), ("sfx_next.wav", make_question_whoosh()),
    ]:
        sf.write(os.path.join(AUDIO_DIR, name), arr, SR)

    durations = {}
    intro_parts = [p.strip() for p in re.split(r"[।?!]+", INTRO_TTS) if p.strip()]
    print(f"[INTRO] {synth_phrases('intro', intro_parts, 0.30):.2f}s", flush=True)

    for q in MCQS:
        qid = q["id"]
        dq = synth_phrases(f"q{qid:02d}", build_question_phrases(q), 0.22)
        da = synth_phrases(f"a{qid:02d}", build_answer_phrases(q), 0.30)
        if qid % 5 == 0 or qid == 1 or qid == len(MCQS):
            print(f"[Q{qid:02d}/{len(MCQS)}] q={dq:.2f}s a={da:.2f}s (elapsed {time.time()-t0:.1f}s)", flush=True)

    outro_parts = [p.strip() for p in re.split(r"[।?!]+", OUTRO_TTS) if p.strip()]
    print(f"[OUTRO] {synth_phrases('outro', outro_parts, 0.30):.2f}s", flush=True)

    json.dump(durations, open(os.path.join(AUDIO_DIR, "durations.json"), "w"), indent=2)
    print(f"DONE! Total speech={sum(durations.values())/60:.2f} min in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
