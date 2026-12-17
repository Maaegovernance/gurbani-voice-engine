"""Test: Gurbani-AI-sevadaar/sttm-asr-conformer-v5 (Apache-2.0) as the
engine's verification witness — a Gurbani-specific ASR (kirtan / sehaj
path / nitnem), run locally via its int8 CTC ONNX export.

Usage (in a venv with onnxruntime + soundfile + numpy):
    python sttm_asr_test.py audio1.wav [audio2.wav ...]

Features follow the model's documented input: 80-bin log-mel,
16 kHz mono, clips <= 30 s, NeMo-style preprocessor values
(25 ms Hann window, 10 ms hop, n_fft 512, pre-emphasis 0.97,
per-feature normalisation). Greedy CTC decode with tokens.txt
(blank = last class). Output: Gurmukhi text, no punctuation.
"""
import sys
from pathlib import Path

import numpy as np

SR = 16000
WIN, HOP, NFFT, NMELS = 400, 160, 512, 80


def log_mel(audio: np.ndarray) -> np.ndarray:
    x = np.append(audio[0], audio[1:] - 0.97 * audio[:-1])  # pre-emphasis
    # frame with centre padding (reflect), like torch STFT center=True
    pad = NFFT // 2
    xp = np.pad(x, pad, mode="reflect")
    frames = np.lib.stride_tricks.sliding_window_view(xp, NFFT)[::HOP]
    frames = frames[: (len(x) + HOP - 1) // HOP + 1] if len(frames) else frames
    win = np.hanning(WIN)
    windowed = np.zeros((frames.shape[0], NFFT), dtype=np.float32)
    windowed[:, :WIN] = frames[:, :WIN] * win
    spec = np.abs(np.fft.rfft(windowed, n=NFFT)) ** 2
    # mel filterbank (Slaney-style, as librosa default)
    def hz2mel(f):
        return 2595.0 * np.log10(1.0 + f / 700.0)
    def mel2hz(m):
        return 700.0 * (10.0 ** (m / 2595.0) - 1.0)
    pts = mel2hz(np.linspace(hz2mel(0), hz2mel(8000), NMELS + 2))
    bins = np.floor((NFFT + 1) * pts / SR).astype(int)
    fb = np.zeros((NMELS, spec.shape[1]), dtype=np.float32)
    for i in range(NMELS):
        for j in range(bins[i], bins[i + 1]):
            fb[i, j] = (j - bins[i]) / max(1, bins[i + 1] - bins[i])
        for j in range(bins[i + 1], bins[i + 2]):
            fb[i, j] = (bins[i + 2] - j) / max(1, bins[i + 2] - bins[i + 1])
    mel = spec @ fb.T
    feats = np.log(np.maximum(mel, 1e-10)).T  # (80, T)
    # per-feature normalisation (NeMo default)
    feats = (feats - feats.mean(axis=1, keepdims=True)) / (
        feats.std(axis=1, keepdims=True) + 1e-5)
    return feats.astype(np.float32)


def main() -> int:
    import onnxruntime as ort
    import soundfile as sf
    from huggingface_hub import hf_hub_download

    repo = "Gurbani-AI-sevadaar/sttm-asr-conformer-v5"
    model_path = hf_hub_download(
        repo, "onnx-pa-only/int8/indicconformer-pa-ctc.onnx")
    tokens_path = hf_hub_download(repo, "onnx-pa-only/tokens.txt")
    tokens = [l.rstrip("\n") for l in open(tokens_path, encoding="utf-8")]
    blank = len(tokens)  # blank is the class after the last token
    sess = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])

    for f in sys.argv[1:]:
        audio, sr = sf.read(f, dtype="float32")
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        if sr != SR:
            import subprocess, tempfile, os
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f,
                                "-ar", str(SR), "-ac", "1", t.name], check=True)
                audio, sr = sf.read(t.name, dtype="float32")
                os.unlink(t.name)
        feats = log_mel(audio)
        out = sess.run(None, {"audio_signal": feats[None, :, :],
                              "length": np.array([feats.shape[1]],
                                                 dtype=np.int64)})
        ids = out[0][0].argmax(axis=-1)
        text, prev = [], -1
        for i in ids:
            if i != prev and i != blank:
                text.append(tokens[i])
            prev = i
        print(f"{Path(f).name} => {''.join(text)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
