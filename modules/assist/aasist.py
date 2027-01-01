
import os
import numpy as np
import torch

from ._net import Model as AASISTNet


CKPT_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "AASIST.pth"
)

CUT_LENGTH = 64600

MODEL_ARGS = {
    "architecture": "AASIST",
    "nb_samp": 64600,
    "first_conv": 128,
    "filts": [
        70,
        [1, 32],
        [32, 32],
        [32, 64],
        [64, 64]
    ],
    "gat_dims": [64, 32],
    "pool_ratios": [0.5, 0.7, 0.5, 0.5],
    "temperatures": [2.0, 2.0, 100.0, 100.0]
}


def pad_fixed(audio, max_len=CUT_LENGTH):

    audio = np.asarray(
        audio,
        dtype=np.float32
    ).reshape(-1)

    sample_count = len(audio)

    if sample_count == 0:
        raise ValueError(
            "Audio contains no samples."
        )

    if sample_count >= max_len:
        return audio[:max_len]

    repetitions = max_len // sample_count + 1

    return np.tile(
        audio,
        repetitions
    )[:max_len].astype(np.float32)


class AASIST:

    name = "AASIST"
    expected_sample_rate = 16000

    def __init__(self):

        self.device = (
            "cuda"
            if torch.cuda.is_available()
            else "cpu"
        )

        self.net = None

    def load(self):

        if not os.path.isfile(CKPT_PATH):
            raise FileNotFoundError(
                f"AASIST checkpoint not found: {CKPT_PATH}"
            )

        net = AASISTNet(MODEL_ARGS)

        checkpoint = torch.load(
            CKPT_PATH,
            map_location="cpu",
            weights_only=True
        )

        if isinstance(checkpoint, dict):
            checkpoint = checkpoint.get(
                "state_dict",
                checkpoint
            )

        net.load_state_dict(
            checkpoint,
            strict=True
        )

        self.net = net.eval().to(self.device)

    @torch.no_grad()
    def score_batch(self, audios, sample_rates):

        if self.net is None:
            raise RuntimeError(
                "AASIST model has not been loaded."
            )

        if len(audios) != len(sample_rates):
            raise ValueError(
                "Audio and sample-rate counts do not match."
            )

        if any(
            rate != self.expected_sample_rate
            for rate in sample_rates
        ):
            raise ValueError(
                "AASIST requires 16000 Hz audio."
            )

        samples = np.stack([
            pad_fixed(audio)
            for audio in audios
        ])

        tensor = torch.from_numpy(
            samples
        ).to(self.device)

        _hidden, logits = self.net(tensor)

        bona_fide_scores = logits[:, 1]

        return bona_fide_scores.cpu().float().tolist()

    def unload(self):

        self.net = None
