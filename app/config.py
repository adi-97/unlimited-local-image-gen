from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"
BIN = ROOT / "bin"

DIFFUSION_MODEL = MODELS / "z_image_turbo-Q4_K.gguf"
TEXT_ENCODER = MODELS / "Qwen3-4B-Q4_K_M.gguf"
VAE = MODELS / "vae.safetensors"

WIDTH = 768
HEIGHT = 1360
STEPS = 9
CFG_SCALE = 1.0
