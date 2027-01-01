
from pathlib import Path

from modules.image_ai_detection import run_ngiml_detection


image_path = Path(
    r"S:\NEW_YEAR\ngiml-review\test_images\edited.jpg"
)

with open(image_path, "rb") as file:
    image_data = file.read()

results = run_ngiml_detection(
    image_data,
    image_path.name
)

print("\nNGIML TEST RESULTS")
print("-" * 40)

for key, value in results.items():

    print(f"{key}: {value}")
