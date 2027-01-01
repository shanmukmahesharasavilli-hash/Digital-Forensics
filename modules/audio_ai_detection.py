
import numpy as np
import soundfile as sf

from io import BytesIO
from math import gcd
from scipy.signal import resample_poly

from modules.assist.aasist import AASIST


MODEL_SAMPLE_RATE = 16000
WINDOW_SIZE = 64600


def load_audio(file_data):

    audio, sample_rate = sf.read(
        BytesIO(file_data),
        dtype="float32",
        always_2d=True
    )

    if audio.size == 0:
        raise ValueError("Audio file contains no samples.")

    audio = np.mean(audio, axis=1)

    duration = len(audio) / sample_rate

    if sample_rate != MODEL_SAMPLE_RATE:

        divisor = gcd(sample_rate, MODEL_SAMPLE_RATE)

        audio = resample_poly(
            audio,
            MODEL_SAMPLE_RATE // divisor,
            sample_rate // divisor
        ).astype(np.float32)

    return audio, duration


def run_audio_ai_detection(file_data):

    audio, duration = load_audio(file_data)

    if duration < 1.0:
        raise ValueError(
            "Audio is too short for AASIST analysis."
        )

    windows = []

    if len(audio) <= WINDOW_SIZE:

        windows.append(audio)

    else:

        step = WINDOW_SIZE // 2

        for start in range(
            0,
            len(audio) - WINDOW_SIZE + 1,
            step
        ):

            windows.append(
                audio[start:start + WINDOW_SIZE]
            )

        if len(audio) % step != 0:

            windows.append(
                audio[-WINDOW_SIZE:]
            )

    model = AASIST()
    model.load()

    try:

        scores = model.score_batch(
            windows,
            [MODEL_SAMPLE_RATE] * len(windows)
        )

    finally:

        model.unload()

    average_score = float(np.mean(scores))

    return {
        "Model": "AASIST",
        "Audio Duration (seconds)": round(duration, 2),
        "Sample Rate": MODEL_SAMPLE_RATE,
        "Number of Windows Analysed": len(windows),
        "Average Bona-fide Raw Logit": round(
            average_score, 4
        ),
        "Window Raw Logits": [
            round(float(score), 4)
            for score in scores
        ],
        "Model Indication": (
            "Leans towards bona-fide speech"
            if average_score > 0
            else "Leans towards spoofed speech"
        ),
        "Analysis Note": (
            "Raw AASIST logits are model scores, not probabilities. "
            "The zero-logit decision boundary is provisional. "
            "The output is not proof of authenticity or manipulation."
        )
    }
