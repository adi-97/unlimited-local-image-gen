import base64
import socket
import subprocess
import threading
import time

import requests

from app import config


class EngineError(Exception):
    pass


class ImageEngine:
    def __init__(self):
        self.process = None
        self.url = None
        self.lock = threading.Lock()

    def start(self):
        server = next((p for p in (config.BIN / "sd-server.exe", config.BIN / "sd-server") if p.is_file()), None)
        models = (config.DIFFUSION_MODEL, config.TEXT_ENCODER, config.VAE)
        if server is None or not all(m.is_file() for m in models):
            raise EngineError("Model files are missing. Run: python download_models.py")

        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]

        self.url = f"http://127.0.0.1:{port}"
        self.process = subprocess.Popen([
            str(server),
            "--listen-port", str(port),
            "--diffusion-model", str(config.DIFFUSION_MODEL),
            "--llm", str(config.TEXT_ENCODER),
            "--vae", str(config.VAE),
            "--offload-to-cpu",
            "--attn-type", "off,diffusion=flash",
            "--vae-tiling",
            "--vae-tile-size", "512x512",
            "--vae-tile-overlap", "0.25",
        ], cwd=config.BIN)

        try:
            self.wait_until_ready()
        except BaseException:
            self.stop()
            raise

    def wait_until_ready(self, timeout=300):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                raise EngineError("The model server stopped while starting")
            try:
                requests.get(self.url, timeout=2)
                return
            except requests.RequestException:
                time.sleep(0.5)
        raise EngineError("The model server took too long to start")

    def stop(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self.process.wait()

    def generate(self, prompt):
        payload = {
            "prompt": prompt,
            "width": config.WIDTH,
            "height": config.HEIGHT,
            "steps": config.STEPS,
            "cfg_scale": config.CFG_SCALE,
            "seed": -1,
        }
        with self.lock:
            try:
                response = requests.post(f"{self.url}/sdapi/v1/txt2img", json=payload, timeout=900)
                response.raise_for_status()
                return base64.b64decode(response.json()["images"][0])
            except (requests.RequestException, KeyError, IndexError, ValueError) as error:
                raise EngineError("Image generation failed") from error
