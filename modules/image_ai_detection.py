
import sys
from pathlib import Path
from io import BytesIO

import numpy as np
from PIL import Image


# =====================================================
# 1. PROJECT AND NGIML PATH CONFIGURATION
# =====================================================

# Project root: Digital-Forensics/
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# NGIML repository location
NGIML_REPO = PROJECT_ROOT / "ngiml-review"

# NGIML pretrained model checkpoint
CHECKPOINT_PATH = (
    NGIML_REPO
    / "checkpoints_cache"
    / "CASIA2-Full-42.pt"
)

# NGIML analysis output directory
OUTPUT_DIRECTORY = (
    PROJECT_ROOT
    / "analysis_outputs"
    / "ngiml"
)


# =====================================================
# 2. NGIML IMAGE MANIPULATION DETECTION
# =====================================================

def run_ngiml_detection(file_data, filename):

    # Check NGIML repository
    if not NGIML_REPO.is_dir():
        raise FileNotFoundError(
            f"NGIML repository not found at: {NGIML_REPO}"
        )

    # Check pretrained checkpoint
    if not CHECKPOINT_PATH.is_file():
        raise FileNotFoundError(
            f"NGIML pretrained checkpoint not found at: "
            f"{CHECKPOINT_PATH}"
        )

    # Add NGIML repository to Python import path
    ngiml_path = str(NGIML_REPO)

    if ngiml_path not in sys.path:
        sys.path.insert(0, ngiml_path)

    # Import NGIML inference module
    try:
        from src.runtime import run_inference

    except ImportError as error:
        raise ImportError(
            f"Unable to import NGIML runtime: {error}"
        ) from error

    # =================================================
    # 3. PREPARE INPUT IMAGE
    # =================================================

    safe_filename = Path(filename).stem

    output_path = OUTPUT_DIRECTORY / safe_filename

    output_path.mkdir(
        parents=True,
        exist_ok=True
    )

    input_path = output_path / "input.png"

    try:
        image = Image.open(
            BytesIO(file_data)
        ).convert("RGB")

        image.save(
            input_path,
            format="PNG"
        )

    except Exception as error:
        raise ValueError(
            f"Unable to process input image: {error}"
        ) from error

    # =================================================
    # 4. RUN NGIML INFERENCE
    # =================================================

    try:
        result = run_inference(
            checkpoint_path=CHECKPOINT_PATH,
            image_path=input_path,
            output_dir=output_path,
            device="cpu"
        )

    except Exception as error:
        raise RuntimeError(
            f"NGIML inference failed: {error}"
        ) from error

    # =================================================
    # 5. PROCESS MODEL PROBABILITY MAP
    # =================================================

    if "probability" not in result:
        raise ValueError(
            "NGIML did not return a probability map."
        )

    probability = result["probability"]

    if hasattr(probability, "detach"):
        probability = (
            probability.detach()
            .cpu()
            .numpy()
        )

    probability = np.squeeze(
        np.asarray(probability)
    )

    if probability.size == 0:
        raise ValueError(
            "NGIML returned an empty probability map."
        )

    if not np.all(np.isfinite(probability)):
        raise ValueError(
            "NGIML returned invalid probability values."
        )

    threshold = float(result["threshold"])

    # =================================================
    # 6. CALCULATE DETECTION STATISTICS
    # =================================================

    positive_ratio = float(
        np.mean(probability >= threshold) * 100
    )

    probability_mean = float(
        np.mean(probability) * 100
    )

    probability_max = float(
        np.max(probability) * 100
    )

    # =================================================
    # 7. PREPARE FINAL RESULTS
    # =================================================

    results = {

        "Model": "NGIML",

        "Checkpoint": CHECKPOINT_PATH.name,

        "Device": result["device"],

        "Threshold": threshold,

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
            "NGIML provides model-based manipulation "
            "localization predictions. Highlighted regions "
            "are not proof of forgery."
        )
    }

    return results
