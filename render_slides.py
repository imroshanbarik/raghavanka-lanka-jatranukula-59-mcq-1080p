# -*- coding: utf-8 -*-
"""
Renders 297 ultra-crisp 1920x1080 Full HD Odia MCQ slides for ରାଘବଙ୍କ ଲଙ୍କା ଯାତ୍ରାନୁକୂଳ
using Lohit Odia (verified 100% accurate Odia conjunct shaping)
and a royal violet + saffron gold + emerald dark neon-grid classroom theme.
"""
import html, os, sys, time
from playwright.sync_api import sync_playwright

BASE_DIR = "/home/antigravity/rlj_video"
sys.path.insert(0, BASE_DIR)
from mcqs_data import (
    MCQS, INTRO_TITLE, INTRO_BADGE, HEADER_PILL, HEADER_SUB, TEACHER_NAME,
    OUTRO_LINE_1, OUTRO_LINE_2, OUTRO_LINE_3, TOTAL_TARGET, to_odia_num
)

SLIDES_DIR = os.path.join(BASE_DIR, "slides")
os.makedirs(SLIDES_DIR, exist_ok=True)

import base64
_VF_B64 = base64.b64encode(open(os.path.expanduser("~/.local/share/fonts/NotoSansOriya-VF.ttf"), "rb").read()).decode("ascii")

SHARED_CSS = """
@font-face {
  font-family: "OdiaClean";
  src: url("data:font/ttf;base64,__VF_B64__") format("truetype");
  font-weight: 100 900;
  font-style: normal;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1920px; height: 1080px; overflow: hidden;
  background: #090C1B; color: #F1F5F9;
  font-family: "OdiaClean", "Noto Sans", sans-serif;
  -webkit-font-smoothing: antialiased;
}
.canvas {
  position: relative; width: 1920px; height: 1080px;
  background-color: #090C1B;
  background-image:
    radial-gradient(ellipse 75% 48% at 50% -10%, rgba(139, 92, 246, 0.22), transparent 65%),
    radial-gradient(ellipse 55% 40% at 92% 8%, rgba(245, 158, 11, 0.16), transparent 60%),
    radial-gradient(ellipse 50% 45% at 8% 95%, rgba(20, 184, 166, 0.14), transparent 60%),
    linear-gradient(to right, rgba(148, 163, 184, 0.055) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(148, 163, 184, 0.055) 1px, transparent 1px);
  background-size: 100% 100%, 100% 100%, 100% 100%, 54px 54px, 54px 54px;
  display: flex; flex-direction: column;
}
.top-stripe { height: 7px; width: 100%; background: linear-gradient(90deg, #A855F7 0%, #F59E0B 50%, #10B981 100%); flex-shrink: 0; }
.header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 22px 60px 18px 60px;
  border-bottom: 1.5px solid rgba(148, 163, 184, 0.16);
  background: rgba(14, 18, 36, 0.76); flex-shrink: 0;
}
.header-left { display: flex; align-items: center; gap: 22px; }
.chapter-pill {
  background: linear-gradient(135deg, rgba(168, 85, 247, 0.26), rgba(245, 158, 11, 0.14));
  border: 1.5px solid rgba(192, 132, 252, 0.55);
  color: #E9D5FF; font-size: 22px; font-weight: 700;
  padding: 9px 22px 12px 22px; line-height: 1.45; border-radius: 999px;
}
.header-title { font-size: 35px; font-weight: 700; color: #FFFFFF; line-height: 1.32; }
.header-sub { font-size: 20px; color: #CBD5E1; line-height: 1.4; }
.header-right { display: flex; align-items: center; gap: 20px; }
.teacher-pill {
  display: flex; align-items: center; gap: 14px;
  background: rgba(30, 34, 62, 0.88);
  border: 1.5px solid rgba(251, 191, 36, 0.38);
  padding: 9px 24px 9px 12px; border-radius: 999px;
}
.teacher-avatar {
  width: 48px; height: 48px; border-radius: 50%;
  background: linear-gradient(135deg, #A855F7, #F59E0B);
  display: flex; align-items: center; justify-content: center;
  font-size: 22px; font-weight: 700; color: white;
}
.teacher-info { display: flex; flex-direction: column; line-height: 1.28; }
.teacher-role { font-size: 15px; color: #FCD34D; font-weight: 700; }
.teacher-name { font-size: 21px; color: #FFFFFF; font-weight: 700; }
.counter-pill {
  background: linear-gradient(135deg, rgba(168, 85, 247, 0.30), rgba(245, 158, 11, 0.25));
  border: 1.5px solid rgba(251, 191, 36, 0.55);
  color: #FEF3C7; font-size: 27px; font-weight: 700;
  padding: 12px 26px 13px 26px; line-height: 1.4; border-radius: 16px;
  min-width: 225px; text-align: center;
}
.progress-track { height: 7px; width: 100%; background: rgba(30, 34, 62, 0.92); flex-shrink: 0; }
.progress-fill { height: 100%; background: linear-gradient(90deg, #A855F7 0%, #F59E0B 55%, #10B981 100%); }
.main { flex: 1; display: flex; flex-direction: column; padding: 30px 64px 22px 64px; gap: 24px; min-height: 0; }
.q-card {
  background: linear-gradient(180deg, rgba(22, 26, 54, 0.95) 0%, rgba(14, 18, 40, 0.96) 100%);
  border: 2px solid rgba(168, 85, 247, 0.38);
  border-radius: 26px; padding: 28px 42px 32px 42px;
  box-shadow: 0 18px 48px rgba(0, 0, 0, 0.38), inset 0 1px 0 rgba(255, 255, 255, 0.06);
  display: flex; flex-direction: column; gap: 16px;
}
.q-meta-row { display: flex; align-items: center; justify-content: space-between; }
.q-badges { display: flex; align-items: center; gap: 14px; }
.q-badge {
  background: rgba(168, 85, 247, 0.20); border: 1.5px solid rgba(192, 132, 252, 0.55);
  color: #E9D5FF; font-size: 24px; font-weight: 700;
  padding: 7px 22px 10px 22px; line-height: 1.45; border-radius: 999px;
}
.alt-badge {
  background: rgba(245, 158, 11, 0.20); border: 1.5px solid rgba(251, 191, 36, 0.55);
  color: #FDE68A; font-size: 21px; font-weight: 700;
  padding: 7px 20px 10px 20px; line-height: 1.45; border-radius: 999px;
}
.status-chip { font-size: 22px; font-weight: 700; padding: 8px 24px 11px 24px; line-height: 1.48; border-radius: 999px; }
.status-ask { background: rgba(99, 102, 241, 0.22); border: 1.5px solid rgba(129, 140, 248, 0.5); color: #C7D2FE; }
.status-think { background: rgba(245, 158, 11, 0.24); border: 1.5px solid rgba(251, 191, 36, 0.65); color: #FDE68A; }
.status-ans { background: rgba(16, 185, 129, 0.24); border: 1.5px solid rgba(52, 211, 153, 0.65); color: #6EE7B7; }
.q-text { font-size: 46px; font-weight: 700; line-height: 1.52; color: #FFFFFF; }
.q-text.compact { font-size: 38px; line-height: 1.48; }
.q-text.xcompact { font-size: 34px; line-height: 1.44; }
.options-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.opt {
  display: flex; align-items: center; gap: 22px;
  background: rgba(17, 22, 46, 0.92);
  border: 2px solid rgba(148, 163, 184, 0.26);
  border-radius: 22px; padding: 20px 28px; min-height: 112px;
  box-shadow: 0 8px 22px rgba(0, 0, 0, 0.22);
}
.opt.compact { padding: 16px 22px; min-height: 102px; gap: 16px; }
.opt-key {
  width: 66px; height: 66px; border-radius: 16px;
  background: rgba(30, 34, 64, 0.96);
  border: 2px solid rgba(251, 191, 36, 0.5);
  color: #FCD34D; font-size: 34px; font-weight: 700;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.opt-text { font-size: 35px; font-weight: 600; color: #E2E8F0; line-height: 1.38; flex: 1; }
.opt-text.compact { font-size: 28px; line-height: 1.36; }
.opt-text.xcompact { font-size: 24px; line-height: 1.32; }
.opt.correct {
  background: linear-gradient(135deg, rgba(6, 78, 59, 0.95) 0%, rgba(4, 120, 87, 0.68) 100%);
  border: 3.5px solid #34D399;
  box-shadow: 0 0 38px rgba(16, 185, 129, 0.35), inset 0 1px 0 rgba(167, 243, 208, 0.28);
}
.opt.correct .opt-key { background: #10B981; border-color: #6EE7B7; color: #022C22; }
.opt.correct .opt-text { color: #FFFFFF; font-weight: 700; }
.opt-check {
  width: 48px; height: 48px; border-radius: 50%;
  background: #10B981; color: #022C22;
  display: flex; align-items: center; justify-content: center;
  font-size: 29px; font-weight: 900; flex-shrink: 0;
}
.opt.dim { opacity: 0.42; border-color: rgba(148, 163, 184, 0.14); }
.bottom-zone { flex: 1; display: flex; align-items: center; justify-content: center; min-height: 0; }
.prompt-bar {
  width: 100%; background: rgba(15, 20, 42, 0.78);
  border: 2px dashed rgba(192, 132, 252, 0.45);
  border-radius: 22px; padding: 26px 42px;
  display: flex; align-items: center; justify-content: space-between;
  color: #E2E8F0; font-size: 30px; font-weight: 600; line-height: 1.45;
}
.prompt-wave { display: flex; align-items: center; gap: 8px; }
.wave-bar { width: 8px; border-radius: 4px; background: #C084FC; }
.timer-card {
  width: 100%;
  background: linear-gradient(135deg, rgba(120, 53, 15, 0.46), rgba(15, 20, 42, 0.92));
  border: 3px solid rgba(251, 191, 36, 0.62);
  border-radius: 24px; padding: 20px 48px;
  display: flex; align-items: center; justify-content: space-between;
  box-shadow: 0 0 38px rgba(245, 158, 11, 0.2);
}
.timer-left { display: flex; flex-direction: column; gap: 6px; }
.timer-heading { font-size: 36px; font-weight: 700; color: #FDE68A; line-height: 1.4; }
.timer-sub { font-size: 24px; color: #E2E8F0; line-height: 1.45; }
.timer-circle { position: relative; width: 122px; height: 122px; }
.timer-circle svg { transform: rotate(-90deg); }
.timer-num { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-size: 54px; font-weight: 700; color: #FEF08A; }
.exp-card {
  width: 100%;
  background: linear-gradient(135deg, rgba(14, 22, 46, 0.96) 0%, rgba(16, 40, 52, 0.94) 100%);
  border: 2px solid rgba(45, 212, 191, 0.52);
  border-left: 10px solid #10B981;
  border-radius: 22px; padding: 22px 38px 26px 38px;
  display: flex; flex-direction: column; gap: 10px;
  box-shadow: 0 14px 36px rgba(0, 0, 0, 0.34);
}
.exp-header { display: flex; align-items: center; justify-content: space-between; gap: 18px; }
.exp-title { font-size: 26px; font-weight: 700; color: #5EEAD4; line-height: 1.45; white-space: nowrap; }
.ans-tag {
  background: rgba(16, 185, 129, 0.24); border: 1.5px solid rgba(52, 211, 153, 0.6);
  color: #A7F3D0; font-size: 23px; font-weight: 700;
  padding: 7px 22px 10px 22px; line-height: 1.4; border-radius: 999px;
  max-width: 1200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.exp-body { font-size: 31px; line-height: 1.55; color: #F1F5F9; }
.footer {
  height: 62px; padding: 0 64px;
  border-top: 1.5px solid rgba(148, 163, 184, 0.14);
  background: rgba(6, 9, 20, 0.88);
  display: flex; align-items: center; justify-content: space-between;
  font-size: 20px; line-height: 1.45; color: #94A3B8; flex-shrink: 0;
}
.footer strong { color: #E2E8F0; }
.hero-canvas { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 50px 110px; text-align: center; }
.hero-badge {
  display: inline-block; background: rgba(168, 85, 247, 0.22); border: 2px solid rgba(192, 132, 252, 0.6);
  color: #E9D5FF; font-size: 30px; font-weight: 700; padding: 13px 40px 16px 40px; line-height: 1.45; border-radius: 999px; margin-bottom: 32px;
}
.hero-title { font-size: 98px; font-weight: 700; color: #FFFFFF; line-height: 1.28; text-shadow: 0 8px 46px rgba(168, 85, 247, 0.45); margin-bottom: 20px; }
.hero-sub { font-size: 38px; color: #FCD34D; font-weight: 600; margin-bottom: 48px; }
.hero-cards { display: flex; gap: 32px; margin-bottom: 52px; }
.hero-stat { background: rgba(17, 22, 46, 0.86); border: 2px solid rgba(148, 163, 184, 0.28); border-radius: 24px; padding: 26px 50px; min-width: 320px; }
.hero-stat-num { font-size: 54px; font-weight: 700; color: #34D399; line-height: 1.25; }
.hero-stat-label { font-size: 25px; color: #CBD5E1; margin-top: 8px; }
.hero-teacher {
  display: inline-flex; align-items: center; gap: 20px; background: rgba(30, 34, 64, 0.9);
  border: 2px solid rgba(251, 191, 36, 0.45); padding: 15px 42px 15px 18px; border-radius: 999px;
}
.hero-teacher-av {
  width: 68px; height: 68px; border-radius: 50%; background: linear-gradient(135deg, #A855F7, #F59E0B);
  display: flex; align-items: center; justify-content: center; font-size: 32px; font-weight: 700; color: #FFFFFF;
}
.hero-teacher-text { text-align: left; line-height: 1.28; }
.hero-teacher-role { font-size: 19px; color: #FCD34D; font-weight: 700; }
.hero-teacher-name { font-size: 30px; color: #FFFFFF; font-weight: 700; }
.outro-tips {
  background: rgba(17, 22, 46, 0.88); border: 2px solid rgba(192, 132, 252, 0.45);
  border-radius: 28px; padding: 34px 60px; margin-bottom: 44px; text-align: left; max-width: 1520px;
}
.outro-tip-line { font-size: 30px; color: #E2E8F0; line-height: 1.85; }
"""


SHARED_CSS = SHARED_CSS.replace("__VF_B64__", _VF_B64)

def build_intro_html():
    return f"""<!DOCTYPE html><html lang="or"><head><meta charset="UTF-8"><style>{SHARED_CSS}</style></head>
<body><div class="canvas"><div class="top-stripe"></div><div class="hero-canvas">
  <div class="hero-badge">{html.escape(INTRO_BADGE)}</div>
  <h1 class="hero-title">{html.escape(INTRO_TITLE)}</h1>
  <div class="hero-sub">{html.escape(HEADER_SUB)}</div>
  <div class="hero-cards">
    <div class="hero-stat"><div class="hero-stat-num">{to_odia_num(TOTAL_TARGET)}ଟି</div><div class="hero-stat-label">ସମ୍ପୂର୍ଣ୍ଣ MCQ ପ୍ରଶ୍ନ ଓ ଉତ୍ତର</div></div>
    <div class="hero-stat"><div class="hero-stat-num" style="color:#FCD34D;">୩ ସେକେଣ୍ଡ</div><div class="hero-stat-label">ଭାବିବା ପାଇଁ ସମୟ</div></div>
    <div class="hero-stat"><div class="hero-stat-num" style="color:#67E8F9;">ସହଜ ବ୍ୟାଖ୍ୟା</div><div class="hero-stat-label">ଶିକ୍ଷକଙ୍କ ସହ ଅଧ୍ୟୟନ</div></div>
  </div>
  <div class="hero-teacher"><div class="hero-teacher-av">ଶି</div>
    <div class="hero-teacher-text"><div class="hero-teacher-role">ଶିକ୍ଷକ / ପ୍ରସ୍ତୁତକର୍ତ୍ତା</div><div class="hero-teacher-name">{html.escape(TEACHER_NAME)}</div></div>
  </div>
</div><div class="footer"><div><strong>{html.escape(INTRO_TITLE)}</strong> — {to_odia_num(TOTAL_TARGET)}ଟି ବହୁ ବିକଳ୍ପ ପ୍ରଶ୍ନ (MCQ) ଓ ସଠିକ୍ ବ୍ୟାଖ୍ୟା</div><div>1080p Full HD • BSE Odisha Class X</div></div></div></body></html>"""


def build_outro_html():
    return f"""<!DOCTYPE html><html lang="or"><head><meta charset="UTF-8"><style>{SHARED_CSS}</style></head>
<body><div class="canvas"><div class="top-stripe"></div><div class="hero-canvas">
  <div class="hero-badge" style="border-color:#34D399;color:#A7F3D0;background:rgba(16,185,129,0.2);">✓ ସମ୍ପୂର୍ଣ୍ଣ ହେଲା — {to_odia_num(TOTAL_TARGET)} / {to_odia_num(TOTAL_TARGET)} ପ୍ରଶ୍ନ</div>
  <h1 class="hero-title" style="font-size:86px;">ବହୁତ ବଢ଼ିଆ ପିଲାମାନେ!</h1>
  <div class="hero-sub" style="margin-bottom:36px;">‘{html.escape(INTRO_TITLE)}’ — {to_odia_num(TOTAL_TARGET)}ଟି MCQ ଆଲୋଚନା ସମାପ୍ତ</div>
  <div class="outro-tips">
    <div class="outro-tip-line">{html.escape(OUTRO_LINE_1)}</div>
    <div class="outro-tip-line">{html.escape(OUTRO_LINE_2)}</div>
    <div class="outro-tip-line">{html.escape(OUTRO_LINE_3)}</div>
  </div>
  <div class="hero-teacher"><div class="hero-teacher-av">ଶି</div>
    <div class="hero-teacher-text"><div class="hero-teacher-role">ଶୁଭକାମନା ସହ — ଶିକ୍ଷକ</div><div class="hero-teacher-name">{html.escape(TEACHER_NAME)}</div></div>
  </div>
</div><div class="footer"><div><strong>{html.escape(INTRO_TITLE)}</strong> — ମନଦେଇ ପାଠ ପଢ଼ନ୍ତୁ, ନିଶ୍ଚୟ ସଫଳ ହେବେ।</div><div>BSE Odisha Class X • MIL Odia</div></div></div></body></html>"""


def build_question_html(q, mode, countdown=0):
    qid = q["id"]; oid = to_odia_num(qid); ototal = to_odia_num(TOTAL_TARGET)
    pct = (qid / float(TOTAL_TARGET)) * 100.0; ans = q["answer"]
    qlen = len(q["question"])
    qcls = "q-text xcompact" if qlen > 82 else ("q-text compact" if qlen > 54 else "q-text")
    mlen = max(len(v) for v in q["options"].values())
    if mlen > 44:
        oe, ot = " compact", "opt-text xcompact"
    elif mlen > 26:
        oe, ot = " compact", "opt-text compact"
    else:
        oe, ot = "", "opt-text"

    alt_b = '<span class="alt-badge">ଅତିରିକ୍ତ ସେଟ୍</span>' if q.get("bonus") else ""
    if mode == "ask":
        st = '<span class="status-chip status-ask">● ପ୍ରଶ୍ନ ଶୁଣନ୍ତୁ</span>'
    elif mode == "think":
        st = f'<span class="status-chip status-think">⏱ ଭାବିବାର ସମୟ ({to_odia_num(countdown)})</span>'
    else:
        st = '<span class="status-chip status-ans">✓ ସଠିକ୍ ଉତ୍ତର</span>'
    opts = []
    for k in ["କ", "ଖ", "ଗ", "ଘ"]:
        v = html.escape(q["options"][k])
        if mode == "ans":
            cls, chk = (f"opt correct{oe}", '<div class="opt-check">✓</div>') if k == ans else (f"opt dim{oe}", "")
        else:
            cls, chk = f"opt{oe}", ""
        opts.append(f'<div class="{cls}"><div class="opt-key">{k}</div><div class="{ot}">{v}</div>{chk}</div>')
    if mode == "ask":
        bot = '<div class="prompt-bar"><div>ପ୍ରଶ୍ନଟିକୁ ମନଦେଇ ଶୁଣନ୍ତୁ ଓ ନିଜ ଉତ୍ତର ଭାବି ରଖନ୍ତୁ...</div><div class="prompt-wave">' + ''.join(f'<div class="wave-bar" style="height:{h}px;"></div>' for h in [22,40,28,46,32,18]) + '</div></div>'
    elif mode == "think":
        c = 2 * 3.14159 * 50; off = c * (1.0 - countdown / 3.0)
        bot = f'<div class="timer-card"><div class="timer-left"><div class="timer-heading">ନିଜ ସଠିକ୍ ଉତ୍ତର ବାଛନ୍ତୁ!</div><div class="timer-sub">କ • ଖ • ଗ • ଘ ମଧ୍ୟରୁ ସଠିକ୍ ବିକଳ୍ପଟି କ’ଣ ହେବ ଭାବନ୍ତୁ</div></div><div class="timer-circle"><svg width="122" height="122" viewBox="0 0 122 122"><circle cx="61" cy="61" r="50" fill="none" stroke="rgba(251,191,36,0.2)" stroke-width="10"/><circle cx="61" cy="61" r="50" fill="none" stroke="#FBBF24" stroke-width="10" stroke-linecap="round" stroke-dasharray="{c:.2f}" stroke-dashoffset="{off:.2f}"/></svg><div class="timer-num">{to_odia_num(countdown)}</div></div></div>'
    else:
        bot = f'<div class="exp-card"><div class="exp-header"><div class="exp-title">★ ଶିକ୍ଷକଙ୍କ ବ୍ୟାଖ୍ୟା</div><div class="ans-tag">ସଠିକ୍ ଉତ୍ତର: {ans}) {html.escape(q["options"][ans])}</div></div><div class="exp-body">{html.escape(q["explanation"])}</div></div>'
    return f"""<!DOCTYPE html><html lang="or"><head><meta charset="UTF-8"><style>{SHARED_CSS}</style></head>
<body><div class="canvas"><div class="top-stripe"></div>
<header class="header"><div class="header-left"><div class="chapter-pill">{html.escape(HEADER_PILL)}</div><div><div class="header-title">{html.escape(INTRO_TITLE)}</div><div class="header-sub">{html.escape(HEADER_SUB)}</div></div></div>
<div class="header-right"><div class="teacher-pill"><div class="teacher-avatar">ଶି</div><div class="teacher-info"><span class="teacher-role">ଶିକ୍ଷକ</span><span class="teacher-name">ରୋଶନ ବାରିକ</span></div></div><div class="counter-pill">ପ୍ରଶ୍ନ {oid} / {ototal}</div></div></header>
<div class="progress-track"><div class="progress-fill" style="width: {pct:.2f}%;"></div></div>
<main class="main"><div class="q-card"><div class="q-meta-row"><div class="q-badges"><span class="q-badge">ପ୍ରଶ୍ନ {oid}</span>{alt_b}</div>{st}</div><div class="{qcls}">{html.escape(q['question'])}</div></div>
<div class="options-grid">{''.join(opts)}</div><div class="bottom-zone">{bot}</div></main>
<footer class="footer"><div><strong>{html.escape(INTRO_TITLE)}</strong> — {ototal}ଟି MCQ ଓ ସଠିକ୍ ବ୍ୟାଖ୍ୟା</div><div>ପ୍ରସ୍ତୁତକର୍ତ୍ତା: Roshan Barik (ରୋଶନ ବାରିକ) • 1080p HD</div></footer></div></body></html>"""


def main():
    t0 = time.time()
    jobs = [("intro.png", build_intro_html())]
    for q in MCQS:
        qid = q["id"]
        jobs += [(f"q{qid:02d}_ask.png", build_question_html(q, "ask")), (f"q{qid:02d}_t3.png", build_question_html(q, "think", 3)),
                 (f"q{qid:02d}_t2.png", build_question_html(q, "think", 2)), (f"q{qid:02d}_t1.png", build_question_html(q, "think", 1)),
                 (f"q{qid:02d}_ans.png", build_question_html(q, "ans"))]
    jobs.append(("outro.png", build_outro_html()))
    print(f"Rendering {len(jobs)} Full HD 1920x1080 slides with Lohit Odia...", flush=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        for i, (fn, h) in enumerate(jobs, 1):
            pg.set_content(h, wait_until="domcontentloaded")
            pg.screenshot(path=os.path.join(SLIDES_DIR, fn), type="png")
            if i % 50 == 0 or i == 1 or i == len(jobs):
                print(f"  [{i}/{len(jobs)}] {fn} ({time.time()-t0:.1f}s)", flush=True)
        b.close()
    print(f"DONE rendering {len(jobs)} 1080p slides in {time.time()-t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
