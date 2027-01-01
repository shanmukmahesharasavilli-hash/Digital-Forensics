
import sys
from pathlib import Path
from io import BytesIO

import numpy as np
from PIL import Image


# Locate the separately cloned NGIML repository
NGIML_REPO = (
    Path(__file__).resolve().parents[2] / "ngiml-review"
)

CHECKPOINT_PATH = (
    NGIML_REPO
    / "checkpoints_cache"
    / "CASIA2-Full-42.pt"
)

OUTPUT_DIRECTORY = (
    Path(__file__).resolve().parents[1]
    / "analysis_outputs"
    / "ngiml"
)


def run_ngiml_detection(file_data, filename):

    if not NGIML_REPO.exists():
        raise FileNotFoundError(
            "NGIML repository was not found."
        )

    if not CHECKPOINT_PATH.exists():
        raise FileNotFoundError(
            "NGIML pretrained checkpoint was not found."
        )

    if str(NGIML_REPO) not in sys.path:
        sys.path.insert(0, str(NGIML_REPO))

    try:
        from src.runtime import run_inference

    except ImportError as error:
        raise ImportError(
            f"Unable to import NGIML: {error}"
        )

    safe_filename = Path(filename).stem

    output_path = OUTPUT_DIRECTORY / safe_filename
    output_path.mkdir(parents=True, exist_ok=True)

    input_path = output_path / "input.png"

    image = Image.open(
        BytesIO(file_data)
    ).convert("RGB")

    image.save(input_path, format="PNG")

    result = run_inference(
        checkpoint_path=CHECKPOINT_PATH,
        image_path=input_path,
        output_dir=output_path,
        device="cpu"
    )

    probability = result["probability"]

    if hasattr(probability, "detach"):
        probability = probability.detach().cpu().numpy()

    probability = np.squeeze(probability)

    positive_ratio = float(
        np.mean(probability >= result["threshold"]) * 100
    )

    probability_mean = float(
        np.mean(probability) * 100
    )

    probability_max = float(
        np.max(probability) * 100
    )

    results = {
        "Model": "NGIML",
        "Checkpoint": CHECKPOINT_PATH.name,
        "Device": result["device"],
        "Threshold": result["threshold"],
        "Mean Probability (%)": round(
            probability_mean, 2
        ),
        "Maximum Probability (%)": round(
            probability_max, 2
        ),
        "Predicted Positive Area (%)": round(
            positive_ratio, 2
        ),
        "Inference Mode": result["inference_mode"],
        "Output Directory": str(output_path),
        "Probability Map": (
            output_path / "probability_map.png"
        ),
        "Binary Mask": (
            output_path / "binary_mask.png"
        ),
        "Overlay": (
            output_path / "overlay.png"
        ),
        "Analysis Note": (
            "NGIML provides model-based manipulation localization "
            "predictions. Highlighted regions are not proof of forgery."
        )
    }

    return results

