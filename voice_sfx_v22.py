"""
voice_sfx_v22.py — edge-tts WordBoundary narration + Saul Bass editorial procedural soundscape.
100% $0/month, zero copyrighted audio, mastered to -14 LUFS via FFmpeg.
"""
import asyncio
import json
import os
import subprocess
import time
import wave
import edge_tts
import imageio_ffmpeg
import numpy as np

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


async def _synth_once(text, voice, rate, pitch, mp3_path):
    comm = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate,
        pitch=pitch,
        boundary="WordBoundary",
    )
    words = []
    with open(mp3_path, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = chunk["offset"] / 10_000_000.0
                d = chunk["duration"] / 10_000_000.0
                words.append({"word": chunk["text"], "start": s, "end": s + d})
    return words


def synthesize_voice(text, mp3_path, voice="en-US-AndrewNeural", fallbacks=None, rate="+4%", pitch="-2Hz"):
    voices = [voice] + list(fallbacks or ["en-US-ChristopherNeural", "en-US-GuyNeural"])
    last_err = None
    for v in voices:
        for attempt in range(3):
            try:
                words = asyncio.run(_synth_once(text, v, rate, pitch, mp3_path))
                if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 2000:
                    return words
            except Exception as e:
                last_err = e
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"edge-tts failed across all voices: {last_err}")


def get_audio_duration(path):
    p = subprocess.run([FFMPEG, "-i", path], stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    for line in p.stderr.splitlines():
        if "Duration:" in line:
            t = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = t.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 10.0


def synthesize_saul_bass_soundscape(duration_s, elim_cues, act_cues, winner_t, wav_path, sr=44100):
    """Synthesize warm vintage editorial pulse + tactile paper-stamp thuds + chart ticks + brass winner chord."""
    n = int(duration_s * sr)
    t = np.linspace(0, duration_s, n, dtype=np.float32)

    # Warm upright-bass-like low editorial pulse (65.4Hz C2 + 98Hz G2 gentle fifth)
    pulse_env = 0.55 + 0.45 * np.sin(2 * np.pi * 0.22 * t)
    bed = (0.065 * np.sin(2 * np.pi * 65.41 * t) + 0.032 * np.sin(2 * np.pi * 130.81 * t)) * pulse_env

    # Soft mechanical metronome click every 0.5s (120 BPM crisp editorial pacing)
    step = int(sr * 0.5)
    clen = int(sr * 0.028)
    ct = np.linspace(0, 0.028, clen, dtype=np.float32)
    click = 0.035 * np.sin(2 * np.pi * 1280 * ct) * np.exp(-ct * 145)
    for pos in range(0, n - clen, step):
        bed[pos:pos + clen] += click

    def add_stamp_thud(t0, amp=0.30):
        i0 = int(t0 * sr)
        dur = 0.28
        L = min(int(dur * sr), n - i0)
        if i0 < 0 or L <= 0:
            return
        lt = np.linspace(0, dur, L, dtype=np.float32)
        freq = 125.0 * (42.0 / 125.0) ** (lt / dur)
        phase = 2 * np.pi * np.cumsum(freq) / sr
        bed[i0:i0 + L] += amp * np.sin(phase) * np.exp(-lt * 11.0)

    def add_paper_whoosh(t0, amp=0.14):
        i0 = int(t0 * sr)
        dur = 0.35
        L = min(int(dur * sr), n - i0)
        if i0 < 0 or L <= 0:
            return
        rng = np.random.default_rng(int(t0 * 100) + 7)
        lt = np.linspace(0, dur, L, dtype=np.float32)
        noise = rng.normal(0, 1, L).astype(np.float32)
        # Simple low-pass smoothing
        kernel = np.ones(15, dtype=np.float32) / 15.0
        soft = np.convolve(noise, kernel, mode="same")
        env = np.clip(np.sin(np.pi * (lt / dur)), 0.0, 1.0) ** 1.5
        bed[i0:i0 + L] += amp * soft * env

    def add_winner_chord(t0):
        for off, freq in [(0.0, 261.63), (0.06, 329.63), (0.12, 392.00), (0.20, 523.25)]:
            i0 = int((t0 + off) * sr)
            dur = 1.2
            L = min(int(dur * sr), n - i0)
            if i0 < 0 or L <= 0:
                continue
            lt = np.linspace(0, dur, L, dtype=np.float32)
            bed[i0:i0 + L] += 0.11 * np.sin(2 * np.pi * freq * lt) * np.exp(-lt * 2.4)

    def add_hook_slam(t0=0.02, amp=0.42):
        """Frame-0 cinema sub-bass slam + crisp transient hit to stop mobile scrolling instantly."""
        i0 = int(t0 * sr)
        dur = 0.48
        L = min(int(dur * sr), n - i0)
        if i0 < 0 or L <= 0:
            return
        lt = np.linspace(0, dur, L, dtype=np.float32)
        freq = 155.0 * (34.0 / 155.0) ** (lt / dur)
        phase = 2 * np.pi * np.cumsum(freq) / sr
        sub = np.sin(phase) * np.exp(-lt * 6.5)
        punch = np.sin(2 * np.pi * 620 * lt) * np.exp(-lt * 55.0) * 0.35
        bed[i0:i0 + L] += amp * (sub + punch)

    # Frame-0 Scroll-Stopper Impact Slam + Hook Rewind Snap!
    add_hook_slam(0.02, amp=0.40)
    if duration_s < 120.0:
        add_paper_whoosh(0.88, amp=0.20)  # Short hook -> DAY 000 snap
    else:
        add_paper_whoosh(4.35, amp=0.22)  # Long-form cold-open -> REWIND TO DAY 000 snap

    for ct_elim in elim_cues:
        add_stamp_thud(ct_elim, amp=0.28)
    for ct_act in act_cues:
        add_paper_whoosh(ct_act, amp=0.16)
    if winner_t is not None:
        add_winner_chord(winner_t)

    # Tiny 12ms anti-click ramp at start (preserves full Frame-0 bass slam!) + smooth 0.4s tail fade
    head_fade = min(int(sr * 0.012), n // 8)
    tail_fade = min(int(sr * 0.4), n // 4)
    if head_fade > 0:
        bed[:head_fade] *= np.linspace(0, 1, head_fade, dtype=np.float32)
    if tail_fade > 0:
        bed[-tail_fade:] *= np.linspace(1, 0, tail_fade, dtype=np.float32)

    bed = np.nan_to_num(bed, nan=0.0, posinf=0.95, neginf=-0.95)
    bed = np.clip(bed, -0.95, 0.95)
    stereo = np.stack([bed, bed], axis=-1)
    pcm = (stereo * 32767).astype(np.int16)
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def synthesize_noir_documentary_soundscape(duration_s, beat_cues, finale_t, wav_path, sr=44100):
    """
    Behance Dark Brutalist Noir documentary soundscape:
      - Deep ominous sub-bass cello/synth drone (55Hz A1 + 82.41Hz E2 + subtle 65.41Hz C2 minor color)
      - Crisp archival typewriter/clock ticks on half-second editorial grid
      - Frame-0 sub-bass trailer slam
      - Cinematic film-shutter / metallic whoosh transitions at each dossier beat
      - Dark resolved A-minor cinematic finale chord
    """
    n = int(duration_s * sr)
    t = np.linspace(0, duration_s, n, dtype=np.float32)

    swell = 0.55 + 0.45 * np.sin(2 * np.pi * 0.14 * t)
    bed = (
        0.078 * np.sin(2 * np.pi * 55.00 * t)
        + 0.038 * np.sin(2 * np.pi * 82.41 * t)
        + 0.022 * np.sin(2 * np.pi * 110.00 * t)
    ) * swell

    # Subtle 120 BPM precision projector/chronometer tick
    step = int(sr * 0.5)
    clen = int(sr * 0.024)
    ct = np.linspace(0, 0.024, clen, dtype=np.float32)
    tick = 0.026 * np.sin(2 * np.pi * 1640.0 * ct) * np.exp(-ct * 175.0)
    for pos in range(0, n - clen, step):
        bed[pos:pos + clen] += tick

    def add_trailer_slam(t0, amp=0.44):
        i0 = int(t0 * sr)
        dur = 0.56
        L = min(int(dur * sr), n - i0)
        if i0 < 0 or L <= 0:
            return
        lt = np.linspace(0, dur, L, dtype=np.float32)
        freq = 140.0 * (30.0 / 140.0) ** (lt / dur)
        phase = 2 * np.pi * np.cumsum(freq) / sr
        sub = np.sin(phase) * np.exp(-lt * 5.2)
        transient = np.sin(2 * np.pi * 520.0 * lt) * np.exp(-lt * 48.0) * 0.30
        bed[i0:i0 + L] += amp * (sub + transient)

    def add_shutter_whoosh(t0, amp=0.22):
        i0 = int(t0 * sr)
        dur = 0.36
        L = min(int(dur * sr), n - i0)
        if i0 < 0 or L <= 0:
            return
        rng = np.random.default_rng(int(t0 * 100) + 19)
        lt = np.linspace(0, dur, L, dtype=np.float32)
        noise = rng.normal(0, 1, L).astype(np.float32)
        kernel = np.ones(19, dtype=np.float32) / 19.0
        soft = np.convolve(noise, kernel, mode="same")
        env = np.clip(np.sin(np.pi * (lt / dur)), 0.0, 1.0) ** 1.4
        thump = 0.25 * np.sin(2 * np.pi * 88.0 * lt) * np.exp(-lt * 14.0)
        bed[i0:i0 + L] += amp * (soft * env + thump)

    def add_minor_finale(t0):
        # A-minor cinematic resolution: A2 (110), C3 (130.81), E3 (164.81), A3 (220)
        for off, freq in [(0.0, 110.0), (0.05, 130.81), (0.10, 164.81), (0.18, 220.0)]:
            i0 = int((t0 + off) * sr)
            dur = 1.6
            L = min(int(dur * sr), n - i0)
            if i0 < 0 or L <= 0:
                continue
            lt = np.linspace(0, dur, L, dtype=np.float32)
            bed[i0:i0 + L] += 0.095 * np.sin(2 * np.pi * freq * lt) * np.exp(-lt * 1.9)

    add_trailer_slam(0.02, amp=0.44)
    for bt in beat_cues:
        add_shutter_whoosh(bt, amp=0.22)
    if finale_t is not None:
        add_minor_finale(finale_t)

    head_fade = min(int(sr * 0.012), n // 8)
    tail_fade = min(int(sr * 0.45), n // 4)
    if head_fade > 0:
        bed[:head_fade] *= np.linspace(0, 1, head_fade, dtype=np.float32)
    if tail_fade > 0:
        bed[-tail_fade:] *= np.linspace(1, 0, tail_fade, dtype=np.float32)

    bed = np.nan_to_num(bed, nan=0.0, posinf=0.95, neginf=-0.95)
    bed = np.clip(bed, -0.95, 0.95)
    stereo = np.stack([bed, bed], axis=-1)
    pcm = (stereo * 32767).astype(np.int16)
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def align_words_to_audio(text, audio_path):
    """
    Build WordBoundary-compatible timestamps [{"word", "start", "end"}, ...] for a pre-synthesized
    voiceover file by detecting actual sentence/phrase pauses via 20ms RMS energy.
    """
    import re
    import tempfile

    raw_words = [w for w in text.split() if w.strip()]
    if not raw_words:
        return []

    dur = get_audio_duration(audio_path)
    with tempfile.TemporaryDirectory(prefix="align_vo_") as tmpd:
        wav_path = os.path.join(tmpd, "vo_16k.wav")
        subprocess.run(
            [FFMPEG, "-y", "-i", audio_path, "-ac", "1", "-ar", "16000", wav_path],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        with wave.open(wav_path, "rb") as wf:
            sr = wf.getframerate()
            pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

    dur = max(dur, len(pcm) / float(sr or 16000))
    hop = max(1, int(sr * 0.02))
    rms = np.array([np.sqrt(np.mean(pcm[i:i + hop] ** 2)) for i in range(0, max(1, len(pcm) - hop), hop)])
    silent = rms < 0.015

    # Extract pauses >= 0.45s (sentence boundaries), trimming trailing silence
    pauses = []
    i = 0
    while i < len(silent):
        if silent[i]:
            j = i
            while j < len(silent) and silent[j]:
                j += 1
            t0, t1 = i * 0.02, j * 0.02
            if (j - i) >= 22 and t0 > 0.4 and t1 < dur - 0.15:
                pauses.append((t0, t1, t1 - t0))
            i = j
        else:
            i += 1

    # Detect actual speech start and end (ignore leading/trailing silence)
    active_idx = np.where(~silent)[0]
    speech_start = float(active_idx[0] * 0.02) if len(active_idx) else 0.05
    speech_end = float(min(dur, (active_idx[-1] + 1) * 0.02)) if len(active_idx) else dur

    # Split text into sentences matching sentence-end punctuation (ignoring St./Dr./Mr. abbreviations)
    sentences = [
        s.strip()
        for s in re.split(r"(?<!\bSt)(?<!\bST)(?<!\bDr)(?<!\bMr)(?<!\bMs)(?<=[.!?])\s+", text.strip())
        if s.strip()
    ]
    if len(sentences) > 1 and len(pauses) >= len(sentences) - 1:
        # Pick top (N-1) longest pauses chronologically to match sentence breaks
        chosen = sorted(sorted(pauses, key=lambda p: p[2], reverse=True)[: len(sentences) - 1], key=lambda p: p[0])
        segments = []
        cur_s = speech_start
        for p0, p1, _ in chosen:
            segments.append((cur_s, max(cur_s + 0.25, p0)))
            cur_s = p1
        segments.append((cur_s, max(cur_s + 0.25, speech_end)))
    else:
        segments = [(speech_start, max(speech_start + 0.5, speech_end))]
        sentences = [" ".join(raw_words)]

    out = []
    for sent, (t0, t1) in zip(sentences, segments):
        s_words = [w for w in sent.split() if w.strip()]
        if not s_words:
            continue
        weights = [max(2.0, len(re.sub(r"[^A-Za-z0-9]", "", w)) + (1.5 if w.endswith((",", ";", ":")) else 0.0)) for w in s_words]
        tot_w = sum(weights) or 1.0
        span = max(0.25, t1 - t0)
        cur = t0
        for w, wt in zip(s_words, weights):
            wd = span * (wt / tot_w)
            out.append({"word": w, "start": round(cur, 3), "end": round(cur + wd * 0.92, 3)})
            cur += wd
    return out


def mix_voice_and_sfx(voice_mp3, sfx_wav, out_m4a, total_dur):
    subprocess.run([
        FFMPEG, "-y",
        "-i", voice_mp3,
        "-i", sfx_wav,
        "-filter_complex",
        f"[0:a]volume=1.18,apad=whole_dur={total_dur:.3f}[v];[1:a]volume=0.78[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
        "-map", "[out]", "-c:a", "aac", "-b:a", "192k", "-t", f"{total_dur:.3f}", out_m4a
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def mix_supernova_voice_and_sfx(voice_mp3, sfx_wav, out_m4a, total_dur):
    """SUPERNOVA narration-first master: the sound bed ducks whenever the narrator speaks."""
    subprocess.run([
        FFMPEG, "-y",
        "-i", voice_mp3,
        "-i", sfx_wav,
        "-filter_complex",
        (
            f"[0:a]volume=1.16,apad=whole_dur={total_dur:.3f},asplit=2[v][key];"
            "[1:a]volume=0.66[bed];"
            "[bed][key]sidechaincompress=threshold=0.025:ratio=7:attack=18:release=420[ducked];"
            "[v][ducked]amix=inputs=2:duration=shortest:normalize=0,"
            "loudnorm=I=-14:TP=-1.5:LRA=10[out]"
        ),
        "-map", "[out]", "-c:a", "aac", "-b:a", "192k", "-t", f"{total_dur:.3f}", out_m4a
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
