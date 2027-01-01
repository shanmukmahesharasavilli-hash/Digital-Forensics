
import io
import wave
import numpy as np
from mutagen import File


def analyze_audio(file_data, filename):

    results = {
        "Analysis": [],
        "Signal Analysis": {},
        "Segment Analysis": {},
        "Frequency Analysis": {}
    }

    try:

        # Audio Metadata

        audio = File(io.BytesIO(file_data))

        if audio is None:
            raise ValueError(
                "Unsupported or invalid audio file."
            )

        results["Format"] = (
            audio.mime[0] if audio.mime else "Unknown"
        )

        results["Duration (Seconds)"] = round(
            audio.info.length, 2
        )

        if hasattr(audio.info, "bitrate"):

            results["Bitrate (kbps)"] = round(
                audio.info.bitrate / 1000, 2
            )

        if hasattr(audio.info, "sample_rate"):

            results["Sample Rate (Hz)"] = (
                audio.info.sample_rate
            )

        # Detailed WAV Analysis

        if filename.lower().endswith(".wav"):

            with wave.open(
                io.BytesIO(file_data), "rb"
            ) as wav:

                channels = wav.getnchannels()
                sample_width = wav.getsampwidth()
                frame_rate = wav.getframerate()
                frame_count = wav.getnframes()

                results["Channels"] = channels

                results["Sample Width (Bytes)"] = (
                    sample_width
                )

                results["Frame Rate (Hz)"] = frame_rate

                results["Total Frames"] = frame_count

                raw_data = wav.readframes(frame_count)

                dtype_map = {
                    1: np.uint8,
                    2: np.int16,
                    4: np.int32
                }

                if sample_width not in dtype_map:

                    results["Analysis"].append(
                        "Detailed signal analysis is unavailable "
                        "for this sample width."
                    )

                else:

                    samples = np.frombuffer(
                        raw_data,
                        dtype=dtype_map[sample_width]
                    )

                    if sample_width == 1:

                        samples = (
                            samples.astype(np.float64) - 128
                        )

                    else:

                        samples = samples.astype(
                            np.float64
                        )

                    if len(samples) == 0:

                        raise ValueError(
                            "No audio samples were available."
                        )

                    max_amplitude = (
                        2 ** (sample_width * 8 - 1)
                    )

                    # Normalize Audio Samples

                    normalized = (
                        samples / max_amplitude
                    )

                    # Signal Analysis

                    average_amplitude = float(
                        np.mean(np.abs(samples))
                    )

                    signal_variation = float(
                        np.std(samples)
                    )

                    rms_amplitude = float(
                        np.sqrt(np.mean(samples ** 2))
                    )

                    results["Signal Analysis"] = {

                        "Average Amplitude": round(
                            average_amplitude, 2
                        ),

                        "Signal Variation": round(
                            signal_variation, 2
                        ),

                        "RMS Amplitude": round(
                            rms_amplitude, 2
                        ),

                        "Normalized Average Amplitude (%)": round(
                            average_amplitude
                            / max_amplitude * 100,
                            2
                        )

                    }

                    # Zero-Crossing Rate

                    zero_crossings = np.sum(
                        np.diff(
                            np.signbit(normalized)
                        )
                    )

                    zero_crossing_rate = (
                        zero_crossings / len(normalized)
                    )

                    results["Signal Analysis"][
                        "Zero-Crossing Rate"
                    ] = round(
                        float(zero_crossing_rate), 5
                    )

                    # Clipping Detection

                    clipping_threshold = (
                        max_amplitude * 0.99
                    )

                    clipped_samples = np.sum(
                        np.abs(samples)
                        >= clipping_threshold
                    )

                    clipping_percentage = (
                        clipped_samples
                        / len(samples) * 100
                    )

                    results["Signal Analysis"][
                        "Clipped Samples (%)"
                    ] = round(
                        float(clipping_percentage), 4
                    )

                    # Segment-Level Energy Analysis

                    samples_per_chunk = max(
                        int(frame_rate * 0.1 * channels),
                        channels
                    )

                    low_energy_chunks = 0
                    total_chunks = 0
                    segment_rms_values = []

                    threshold = max_amplitude * 0.02

                    for start in range(
                        0,
                        len(samples),
                        samples_per_chunk
                    ):

                        chunk = samples[
                            start:start + samples_per_chunk
                        ]

                        if len(chunk) == 0:
                            continue

                        rms = float(
                            np.sqrt(
                                np.mean(chunk ** 2)
                            )
                        )

                        segment_rms_values.append(rms)

                        total_chunks += 1

                        if rms < threshold:

                            low_energy_chunks += 1

                    low_energy_percentage = (
                        low_energy_chunks
                        / total_chunks * 100
                        if total_chunks > 0 else 0
                    )

                    results["Segment Analysis"] = {

                        "Segment Duration (Seconds)": 0.1,

                        "Total Audio Segments": total_chunks,

                        "Low-Energy Segments": (
                            low_energy_chunks
                        ),

                        "Low-Energy Sections (%)": round(
                            low_energy_percentage, 2
                        ),

                        "Minimum Segment RMS": round(
                            min(segment_rms_values), 2
                        ) if segment_rms_values else 0,

                        "Maximum Segment RMS": round(
                            max(segment_rms_values), 2
                        ) if segment_rms_values else 0

                    }

                    # Frequency-Domain Analysis

                    mono_samples = normalized.reshape(
                        -1, channels
                    ).mean(axis=1)

                    fft_sample = mono_samples[
                        :min(len(mono_samples), 65536)
                    ]

                    if len(fft_sample) > 1:

                        fft_values = np.fft.rfft(
                            fft_sample
                        )

                        frequencies = np.fft.rfftfreq(
                            len(fft_sample),
                            d=1 / frame_rate
                        )

                        magnitudes = np.abs(
                            fft_values
                        )

                        dominant_index = int(
                            np.argmax(magnitudes)
                        )

                        dominant_frequency = float(
                            frequencies[dominant_index]
                        )

                        spectral_centroid = float(
                            np.sum(
                                frequencies * magnitudes
                            ) / (
                                np.sum(magnitudes) + 1e-12
                            )
                        )

                        results["Frequency Analysis"] = {

                            "Dominant Frequency (Hz)": round(
                                dominant_frequency, 2
                            ),

                            "Spectral Centroid (Hz)": round(
                                spectral_centroid, 2
                            ),

                            "Frequency Range Analysed (Hz)": (
                                f"0 - {frame_rate / 2:.2f}"
                            )

                        }

                    # Observations

                    results["Analysis"].append(
                        "Audio waveform and signal properties analysed."
                    )

                    results["Analysis"].append(
                        "Amplitude, RMS energy and zero-crossing statistics calculated."
                    )

                    results["Analysis"].append(
                        "Low-energy segments and possible clipping examined."
                    )

                    results["Analysis"].append(
                        "Frequency-domain characteristics examined using FFT."
                    )

        else:

            results["Analysis"].append(
                "Detailed signal analysis is currently available "
                "for WAV files only."
            )

        # General Observations

        results["Analysis"].append(
            "Audio properties extracted successfully."
        )

        results["Analysis"].append(
            "Low-energy sections may represent silence, pauses "
            "or naturally quiet sounds."
        )

        results["Analysis"].append(
            "Clipping and frequency variations may result from "
            "recording conditions or normal audio processing."
        )

        results["Analysis"].append(
            "These measurements do not independently establish "
            "audio authenticity or manipulation."
        )

        results["Analysis"].append(
            "Dedicated AI-based voice cloning and audio deepfake "
            "detection are not yet integrated."
        )

    except Exception as error:

        results["Error"] = str(error)

        results["Analysis"].append(
            "Unable to analyse this audio."
        )

    return results
