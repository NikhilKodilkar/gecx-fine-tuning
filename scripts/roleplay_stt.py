"""
Phase 7 STT: Whisper → Agent:/Caller: transcripts → JSONL.

Default model is large-v3 (full run later). Prep smoke tests must use --device cpu
and must not touch the GPU (Phase 2/4 may be using the 4090).

Full batch to data/pub/roleplay_60.jsonl waits until Nikhil confirms Phase 2 is done
and all 60 recordings exist.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import wave
from pathlib import Path

import numpy as np


def _force_cpu_env() -> None:
    # Hide GPUs from CUDA before torch/whisper import when device=cpu.
    os.environ["CUDA_VISIBLE_DEVICES"] = ""


def write_silent_wav(path: Path, seconds: float = 1.0, rate: int = 16000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    n_frames = int(rate * seconds)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(b"\x00\x00" * n_frames)


def split_stereo_pcm(frames: bytes, sample_width: int = 2) -> tuple[bytes, bytes]:
    """Interleaved stereo PCM → (left, right) mono PCM."""
    frame_size = sample_width * 2
    left = bytearray()
    right = bytearray()
    i = 0
    n = len(frames)
    while i + frame_size <= n:
        left.extend(frames[i : i + sample_width])
        right.extend(frames[i + sample_width : i + frame_size])
        i += frame_size
    return bytes(left), bytes(right)


def pcm16_to_float32(pcm: bytes) -> np.ndarray:
    audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32)
    audio /= 32768.0
    return audio


def load_wav_as_float32(path: Path, target_sr: int = 16000) -> np.ndarray:
    """
    Load 16-bit PCM WAV without ffmpeg (Whisper's default loader needs ffmpeg).
    Mono or mixdown stereo → float32 at target_sr (linear resample if needed).
    """
    with wave.open(str(path), "rb") as wf:
        channels = wf.getnchannels()
        rate = wf.getframerate()
        width = wf.getsampwidth()
        frames = wf.readframes(wf.getnframes())
    if width != 2:
        raise ValueError(f"Expected 16-bit PCM wav, got sample width {width}")
    if channels == 2:
        left, right = split_stereo_pcm(frames, width)
        audio = 0.5 * (pcm16_to_float32(left) + pcm16_to_float32(right))
    elif channels == 1:
        audio = pcm16_to_float32(frames)
    else:
        raise ValueError(f"Unsupported channel count: {channels}")

    if rate != target_sr:
        if audio.size == 0:
            return audio
        duration = audio.size / float(rate)
        new_len = max(1, int(duration * target_sr))
        x_old = np.linspace(0.0, 1.0, num=audio.size, endpoint=False)
        x_new = np.linspace(0.0, 1.0, num=new_len, endpoint=False)
        audio = np.interp(x_new, x_old, audio).astype(np.float32)
    return audio


def transcribe_audio(model, audio: np.ndarray) -> dict:
    # Pass ndarray to avoid ffmpeg. fp16 False for CPU.
    return model.transcribe(
        audio,
        language="en",
        fp16=False,
        verbose=False,
    )


def transcribe_file(model, audio_path: Path) -> dict:
    suffix = audio_path.suffix.lower()
    if suffix == ".wav":
        audio = load_wav_as_float32(audio_path)
        return transcribe_audio(model, audio)
    # Non-wav still goes through whisper's ffmpeg-based loader.
    return model.transcribe(
        str(audio_path),
        language="en",
        fp16=False,
        verbose=False,
    )


def segments_to_turns_mono(result: dict, first_speaker: str = "Agent") -> list[tuple[str, str]]:
    """
    Map Whisper segments to alternating Agent/Caller turns using pause gaps.
    A gap >= 0.6s starts a new turn with the other speaker.
    Prefer stereo capture for reliable speaker labels.
    """
    segments = result.get("segments") or []
    if not segments:
        text = (result.get("text") or "").strip()
        if not text:
            return []
        return [(first_speaker, text)]

    turns: list[tuple[str, str]] = []
    speaker = first_speaker
    buf: list[str] = []
    prev_end = None
    gap_threshold = 0.6

    def flush() -> None:
        nonlocal buf
        text = " ".join(buf).strip()
        buf = []
        if text:
            turns.append((speaker, text))

    for seg in segments:
        text = (seg.get("text") or "").strip()
        if not text:
            continue
        start = float(seg.get("start") or 0.0)
        end = float(seg.get("end") or start)
        if prev_end is not None and (start - prev_end) >= gap_threshold and buf:
            flush()
            speaker = "Caller" if speaker == "Agent" else "Agent"
        buf.append(text)
        prev_end = end

    flush()
    return turns


def format_transcript(turns: list[tuple[str, str]]) -> str:
    lines = []
    for speaker, text in turns:
        lines.append(f"{speaker}: {text}")
    return "\n".join(lines)


def _resample_mono(pcm: bytes, rate: int, target_sr: int = 16000) -> np.ndarray:
    audio = pcm16_to_float32(pcm)
    if rate == target_sr or audio.size == 0:
        return audio
    duration = audio.size / float(rate)
    new_len = max(1, int(duration * target_sr))
    x_old = np.linspace(0.0, 1.0, num=audio.size, endpoint=False)
    x_new = np.linspace(0.0, 1.0, num=new_len, endpoint=False)
    return np.interp(x_new, x_old, audio).astype(np.float32)


def stereo_to_turns(model, audio_path: Path, tmp_dir: Path) -> list[tuple[str, str]]:
    del tmp_dir  # kept in signature for call-site compatibility; wav path needs no temp files
    with wave.open(str(audio_path), "rb") as wf:
        channels = wf.getnchannels()
        rate = wf.getframerate()
        width = wf.getsampwidth()
        frames = wf.readframes(wf.getnframes())
    if channels != 2 or width != 2:
        raise ValueError("stereo mode requires 16-bit stereo WAV")

    left, right = split_stereo_pcm(frames, width)
    agent_res = transcribe_audio(model, _resample_mono(left, rate))
    caller_res = transcribe_audio(model, _resample_mono(right, rate))

    # Merge by timestamp from each channel's segments.
    events: list[tuple[float, str, str]] = []
    for seg in agent_res.get("segments") or []:
        text = (seg.get("text") or "").strip()
        if text:
            events.append((float(seg.get("start") or 0.0), "Agent", text))
    for seg in caller_res.get("segments") or []:
        text = (seg.get("text") or "").strip()
        if text:
            events.append((float(seg.get("start") or 0.0), "Caller", text))

    if not events:
        # Fall back to full-channel texts if no segments (e.g. silence).
        a = (agent_res.get("text") or "").strip()
        c = (caller_res.get("text") or "").strip()
        turns = []
        if a:
            turns.append(("Agent", a))
        if c:
            turns.append(("Caller", c))
        return turns

    events.sort(key=lambda x: x[0])
    turns: list[tuple[str, str]] = []
    for _start, speaker, text in events:
        if turns and turns[-1][0] == speaker:
            prev_s, prev_t = turns[-1]
            turns[-1] = (prev_s, f"{prev_t} {text}".strip())
        else:
            turns.append((speaker, text))
    return turns


def build_record(card_id: str, audio_path: Path, transcript: str, meta: dict) -> dict:
    return {
        "id": card_id,
        "source": "roleplay",
        "audio_path": str(audio_path).replace("\\", "/"),
        "transcript": transcript,
        "messages_preview": transcript,
        "stt": meta,
    }


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="GECX Phase 7 role-play STT (Whisper)")
    p.add_argument("--audio", type=str, help="Path to wav/audio file")
    p.add_argument("--card-id", type=str, default="RP-UNKNOWN", help="Card id e.g. RP-001")
    p.add_argument(
        "--model",
        type=str,
        default="large-v3",
        help="Whisper model name (default large-v3; use tiny for CPU smoke)",
    )
    p.add_argument(
        "--device",
        type=str,
        default="cpu",
        choices=["cpu", "cuda"],
        help="Inference device. Prep must use cpu.",
    )
    p.add_argument(
        "--speaker-mode",
        type=str,
        default="auto",
        choices=["auto", "stereo", "mono"],
        help="auto: stereo if 2ch else mono pause turns",
    )
    p.add_argument("--first-speaker", type=str, default="Agent", choices=["Agent", "Caller"])
    p.add_argument(
        "--out-jsonl",
        type=str,
        default="",
        help="Append/write JSONL path (e.g. data/pub/roleplay_60.jsonl)",
    )
    p.add_argument(
        "--make-smoke-wav",
        type=str,
        default="",
        help="Write a short silent wav to this path and exit",
    )
    p.add_argument(
        "--audio-dir",
        type=str,
        default="",
        help="Batch: directory of RP-*.wav files (full run; waits for Phase 2)",
    )
    p.add_argument(
        "--confirm-phase2-done",
        action="store_true",
        help="Required with --audio-dir for full large-v3 batch",
    )
    return p.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(__file__).resolve().parents[1]

    if args.make_smoke_wav:
        out = Path(args.make_smoke_wav)
        write_silent_wav(out, seconds=1.0)
        print(f"Wrote silent sample: {out}")
        return 0

    if args.device == "cpu":
        _force_cpu_env()
    elif args.device == "cuda":
        print(
            "Refusing to proceed without explicit awareness: GPU may be in use by Phase 2/4.",
            file=sys.stderr,
        )
        print(
            "For prep, use --device cpu. Re-run with CUDA only after Nikhil confirms Phase 2 done.",
            file=sys.stderr,
        )
        return 2

    if args.audio_dir:
        if not args.confirm_phase2_done:
            print(
                "Full batch blocked: pass --confirm-phase2-done after Nikhil confirms Phase 2 "
                "GPU work is finished, and ensure all recordings exist.",
                file=sys.stderr,
            )
            return 3
        if args.device != "cpu" and args.model == "large-v3":
            # Still allow CPU large-v3 if someone insists; GPU needs confirm flag already.
            pass

    try:
        import whisper
    except ImportError:
        print(
            "openai-whisper is not installed. Install when ready:\n"
            "  pip install -U openai-whisper\n"
            "Prep smoke can use --model tiny on CPU after install.",
            file=sys.stderr,
        )
        return 4

    import torch

    if args.device == "cpu":
        torch_device = "cpu"
    else:
        torch_device = "cuda"

    # Double-check we did not get a GPU when asking for CPU.
    if args.device == "cpu" and torch.cuda.is_available():
        # CUDA_VISIBLE_DEVICES="" should make this False; if not, still force cpu on model.
        print("Note: torch.cuda.is_available() was True; forcing model device=cpu anyway.")

    print(f"Loading Whisper model={args.model} device={torch_device} (GPU unused if cpu)")
    model = whisper.load_model(args.model, device=torch_device)

    jobs: list[tuple[str, Path]] = []
    if args.audio_dir:
        audio_dir = Path(args.audio_dir)
        for path in sorted(audio_dir.iterdir()):
            name = path.name
            if not name.lower().endswith(".wav"):
                continue
            # RP-001_xx_yy.wav → RP-001
            stem = path.stem
            card_id = stem.split("_", 1)[0] if "_" in stem else stem
            jobs.append((card_id, path))
        out_path = Path(args.out_jsonl) if args.out_jsonl else root / "data" / "pub" / "roleplay_60.jsonl"
    elif args.audio:
        jobs.append((args.card_id, Path(args.audio)))
        out_path = (
            Path(args.out_jsonl)
            if args.out_jsonl
            else root / "data" / "pub" / "roleplay_smoke.jsonl"
        )
    else:
        print("Provide --audio or --audio-dir (or --make-smoke-wav).", file=sys.stderr)
        return 5

    tmp_dir = root / "pub" / "roleplay" / "sample" / "_stt_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    records = []
    for card_id, audio_path in jobs:
        if not audio_path.is_file():
            print(f"Missing audio: {audio_path}", file=sys.stderr)
            return 6

        mode = args.speaker_mode
        if mode == "auto":
            with wave.open(str(audio_path), "rb") as wf:
                ch = wf.getnchannels()
            mode = "stereo" if ch == 2 else "mono"

        if mode == "stereo":
            turns = stereo_to_turns(model, audio_path, tmp_dir)
        else:
            result = transcribe_file(model, audio_path)
            turns = segments_to_turns_mono(result, first_speaker=args.first_speaker)
            # Keep raw result text available if segments empty (silence).
            if not turns:
                turns = []

        transcript = format_transcript(turns)
        meta = {
            "model": args.model,
            "device": args.device,
            "speaker_mode": mode,
            "gpu_used": False if args.device == "cpu" else True,
        }
        rec = build_record(card_id, audio_path, transcript, meta)
        records.append(rec)
        print(f"{card_id}: {len(turns)} turns; transcript_chars={len(transcript)}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"Wrote {len(records)} record(s) → {out_path}")
    print("Full 60-call large-v3 run: wait for Phase 2 confirmation + recordings.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
