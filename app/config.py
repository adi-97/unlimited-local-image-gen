import os
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"
BIN = ROOT / "bin"

HF = "https://huggingface.co"
MODEL_URL = os.environ.get("MODEL_URL", f"{HF}/leejet/Z-Image-Turbo-GGUF/resolve/main/z_image_turbo-Q4_K.gguf")
TEXT_ENCODER_URL = os.environ.get("TEXT_ENCODER_URL", f"{HF}/unsloth/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf")
VAE_URL = os.environ.get("VAE_URL", f"{HF}/Tongyi-MAI/Z-Image-Turbo/resolve/main/vae/diffusion_pytorch_model.safetensors")

WIDTH = 768
HEIGHT = 1360
STEPS = int(os.environ.get("STEPS", 9))
CFG_SCALE = float(os.environ.get("CFG_SCALE", 1.0))


def parse_url(url):
    link = urlparse(url)
    parts = unquote(link.path).strip("/").split("/")
    if link.hostname != "huggingface.co" or len(parts) < 5 or parts[2] not in ("resolve", "blob") or ".." in parts:
        raise ValueError(f"Not a link to a file on Hugging Face: {url}")
    return "/".join(parts[:2]), parts[3], "/".join(parts[4:])


def local_path(url):
    repo, _, filename = parse_url(url)
    return MODELS / repo / filename


DIFFUSION_MODEL = local_path(MODEL_URL)
TEXT_ENCODER = local_path(TEXT_ENCODER_URL)
VAE = local_path(VAE_URL)
