# -*- coding: utf-8 -*-
"""Assembles the final 1920x1080 Full HD H.264/AAC MP4 video for ରାଘବଙ୍କ ଲଙ୍କା ଯାତ୍ରାନୁକୂଳ."""
import json, os, subprocess, sys, time
import numpy as np
import soundfile as sf

BASE_DIR = "/home/antigravity/rlj_video"
sys.path.insert(0, BASE_DIR)
from mcqs_data import MCQS

AUDIO_DIR = os.path.join(BASE_DIR, "audio")
SLIDES_DIR = os.path.join(BASE_DIR, "slides")
OUT_MASTER_WAV = os.path.join(BASE_DIR, "master_audio.wav")
CONCAT_TXT = os.path.join(BASE_DIR, "slides_concat.txt")
OUT_MP4 = os.path.join(BASE_DIR, "raghavanka_lanka_jatranukula_59_mcq_1080p.mp4")
SR = 24000

def load_wav(name):
    data, sr = sf.read(os.path.join(AUDIO_DIR, name), dtype="float32")
    return data.mean(axis=1) if data.ndim > 1 else data

def silence(sec):
    return np.zeros(int(round(sec * SR)), dtype=np.float32)

def main():
    t0 = time.time()
    sfx_i, sfx_n = load_wav("sfx_intro.wav"), load_wav("sfx_next.wav")
    sfx_t = [(3, load_wav("sfx_tick_3.wav")), (2, load_wav("sfx_tick_2.wav")), (1, load_wav("sfx_tick_1.wav"))]
    sfx_r = load_wav("sfx_reveal.wav")
    chunks, tl = [], []
    def push(fn, arr):
        chunks.append(np.clip(arr, -0.98, 0.98).astype(np.float32))
        tl.append((fn, len(arr) / float(SR)))

    intro = np.concatenate([silence(0.9), load_wav("intro.wav"), silence(0.8)])
    e = min(len(intro), len(sfx_i)); intro[:e] += sfx_i[:e] * 0.75; push("intro.png", intro)

    for q in MCQS:
        qid = q["id"]
        ask = np.concatenate([silence(0.35), load_wav(f"q{qid:02d}.wav"), silence(0.45)])
        e = min(len(ask), len(sfx_n)); ask[:e] += sfx_n[:e] * 0.85; push(f"q{qid:02d}_ask.png", ask)
        for sn, sx in sfx_t:
            bt = silence(1.0); e = min(len(bt), len(sx)); bt[:e] += sx[:e] * 0.85; push(f"q{qid:02d}_t{sn}.png", bt)
        ans = np.concatenate([silence(0.32), load_wav(f"a{qid:02d}.wav"), silence(0.90)])
        e = min(len(ans), len(sfx_r)); ans[:e] += sfx_r[:e] * 0.75; push(f"q{qid:02d}_ans.png", ans)

    ov = load_wav("outro.wav"); outro = np.concatenate([silence(0.5), ov, silence(2.2)])
    cs = int(round((0.5 + len(ov)/float(SR) + 0.05)*SR)); ce = min(len(outro), cs + len(sfx_i))
    outro[cs:ce] += sfx_i[:ce-cs] * 0.75; push("outro.png", outro)

    master = np.concatenate(chunks)
    sf.write(OUT_MASTER_WAV, master, SR, subtype="PCM_16")
    print(f"Master audio: {len(master)/float(SR):.2f}s ({len(master)/float(SR)/60:.2f} min)", flush=True)

    with open(CONCAT_TXT, "w", encoding="utf-8") as f:
        for fn, dur in tl:
            f.write(f"file '{os.path.join(SLIDES_DIR, fn)}'\nduration {dur:.6f}\n")
        f.write(f"file '{os.path.join(SLIDES_DIR, tl[-1][0])}'\n")

    cur, rows = 0.0, []
    for fn, dur in tl:
        rows.append({"slide": fn, "start": round(cur, 3), "duration": round(dur, 3)}); cur += dur
    json.dump(rows, open(os.path.join(BASE_DIR, "timeline.json"), "w"), indent=2)

    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", CONCAT_TXT, "-i", OUT_MASTER_WAV,
           "-map", "0:v:0", "-map", "1:a:0", "-vf", "fps=25,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "24",
           "-g", "50", "-keyint_min", "25", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
           "-movflags", "+faststart", "-shortest", OUT_MP4]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if proc.returncode != 0:
        print(proc.stdout[-2500:], flush=True); raise RuntimeError("FFmpeg failed")
    print(f"DONE! Video: {OUT_MP4} ({os.path.getsize(OUT_MP4)/(1024*1024):.2f} MB) in {time.time()-t0:.1f}s", flush=True)

if __name__ == "__main__":
    main()
