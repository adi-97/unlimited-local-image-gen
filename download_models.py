import platform
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from huggingface_hub import hf_hub_download

from app import config

MODELS = [
    ("leejet/Z-Image-Turbo-GGUF", "z_image_turbo-Q4_K.gguf", config.DIFFUSION_MODEL),
    ("unsloth/Qwen3-4B-GGUF", "Qwen3-4B-Q4_K_M.gguf", config.TEXT_ENCODER),
    ("Tongyi-MAI/Z-Image-Turbo", "vae/diffusion_pytorch_model.safetensors", config.VAE),
]

RUNNER_PAGE = "https://github.com/leejet/stable-diffusion.cpp/releases"
RUNNER_URL = f"{RUNNER_PAGE}/download/master-1257-9496c7b"
RUNNER_FILES = [
    "cudart-sd-bin-win-cu12-x64.zip",
    "sd-master-9496c7b-bin-win-cuda12-x64.zip",
]


def download_models():
    for repo, filename, target in MODELS:
        if target.exists():
            print(f"{target.name} is already there")
            continue
        print(f"Downloading {target.name}")
        path = Path(hf_hub_download(repo, filename, local_dir=config.MODELS))
        path.replace(target)


def download_runner():
    if (config.BIN / "sd-server.exe").exists() or (config.BIN / "sd-server").exists():
        print("stable-diffusion.cpp is already there")
        return
    if platform.system() != "Windows":
        print(f"Get stable-diffusion.cpp for your system from {RUNNER_PAGE} and unzip it into {config.BIN}")
        return
    for name in RUNNER_FILES:
        print(f"Downloading {name}")
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / name
            urllib.request.urlretrieve(f"{RUNNER_URL}/{name}", archive)
            with zipfile.ZipFile(archive) as z:
                z.extractall(config.BIN)


if __name__ == "__main__":
    download_models()
    download_runner()
