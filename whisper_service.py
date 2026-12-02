"""Offline Whisper transcription service using faster-whisper + PyAV."""

import io
import threading
import time
from typing import Any, Dict, Tuple

import av
import numpy as np

_MODEL_LOCK = threading.Lock()
_MODEL_CACHE: Dict[Tuple[str, str], Any] = {}


def _decode_audio_to_16k_mono(audio_bytes: bytes) -> Tuple[np.ndarray, float]:
    """Decode webm/wav/mp3/m4a/ogg bytes to 16kHz mono float32 PCM using PyAV."""
    container = av.open(io.BytesIO(audio_bytes))
    audio_stream = next((s for s in container.streams if s.type == "audio"), None)
    if audio_stream is None:
        raise ValueError("No audio stream found in uploaded file.")

    resampler = av.AudioResampler(format="fltp", layout="mono", rate=16000)
    chunks = []
    for frame in container.decode(audio_stream):
        resampled_frames = resampler.resample(frame)
        if not isinstance(resampled_frames, list):
            resampled_frames = [resampled_frames]
        for rf in resampled_frames:
            arr = rf.to_ndarray()
            chunks.append(arr[0])

    # Flush resampler
    for rf in resampler.resample(None):
        arr = rf.to_ndarray()
        chunks.append(arr[0])

    if not chunks:
        return np.zeros(0, dtype=np.float32), 0.0

    pcm = np.concatenate(chunks).astype(np.float32)
    duration_s = round(len(pcm) / 16000.0, 2)
    return pcm, duration_s


def get_whisper_model(model_size: str = "base", device: str = "cpu"):
    """Load and cache a faster-whisper model."""
    from faster_whisper import WhisperModel

    key = (model_size, device)
    with _MODEL_LOCK:
        if key not in _MODEL_CACHE:
            compute_type = "int8" if device == "cpu" else "float16"
            _MODEL_CACHE[key] = WhisperModel(model_size, device=device, compute_type=compute_type)
        return _MODEL_CACHE[key]


def transcribe_audio_bytes(
    audio_bytes: bytes,
    model_size: str = "base",
    device: str = "cpu",
) -> Dict[str, Any]:
    """Transcribe raw audio bytes offline using faster-whisper."""
    t0 = time.perf_counter()
    pcm, duration_s = _decode_audio_to_16k_mono(audio_bytes)
    if len(pcm) == 0:
        return {"text": "", "segments": [], "duration_s": 0.0, "elapsed_s": 0.0}

    model = get_whisper_model(model_size=model_size, device=device)
    segments_iter, info = model.transcribe(pcm, beam_size=5, vad_filter=False)

    segments = []
    text_parts = []
    for seg in segments_iter:
        t = seg.text.strip()
        if t:
            text_parts.append(t)
            segments.append(
                {
                    "start": round(seg.start, 2),
                    "end": round(seg.end, 2),
                    "text": t,
                }
            )

    elapsed_s = round(time.perf_counter() - t0, 2)
    return {
        "text": " ".join(text_parts),
        "segments": segments,
        "language": getattr(info, "language", "en"),
        "duration_s": duration_s,
        "elapsed_s": elapsed_s,
        "model": f"whisper-{model_size} ({device})",
    }
