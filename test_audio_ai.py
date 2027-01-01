
from modules.audio_ai_detection import run_audio_ai_detection

audio_path = "test_audio.wav"

with open(audio_path, "rb") as file:
    audio_data = file.read()

results = run_audio_ai_detection(audio_data)

for key, value in results.items():
    print(f"{key}: {value}")
