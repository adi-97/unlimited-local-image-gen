# unlimited-local-image-gen

Generate as many images as you want, for free, on your own computer. Type a prompt and you get an image. There's no API key, no sign-up and no limit on how many you make.

It runs [Z-Image-Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo), an open model, behind a small FastAPI app with a web page.

I built it for my laptop, which has an RTX 3050 with 4 GB of memory. A 768×1360 image takes about a minute there.

## About Z-Image-Turbo

Z-Image-Turbo is an open text-to-image model from Alibaba's Tongyi-MAI team. It has 6 billion parameters and is the fast version of their bigger Z-Image model: it was trained to finish a picture in about 8 steps, where image models often need 20 to 50. It's best at realistic photos, follows long prompts well and can write readable English and Chinese text inside images.

The original is meant for graphics cards with 16 GB of memory. This project uses a compressed 4-bit version and keeps the parts it isn't using in normal RAM, which is how it fits on a 4 GB card.

## Setup

You need Python 3.9+, an NVIDIA card and around 9 GB of free space. I've only run this on Windows.

```sh
git clone https://github.com/adi-97/unlimited-local-image-gen.git
cd unlimited-local-image-gen
pip install -r requirements.txt
python download_models.py
```

The last command gets about 6 GB of models from Hugging Face, plus [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp), which runs them. You only need to do this once. If it stops halfway, run it again and it skips the files you already have.

## Run it

```sh
uvicorn app.main:app
```

Open http://127.0.0.1:8000 and write what you want to see.

You can also call it from code. Send a prompt and you get a PNG back:

```python
import requests

response = requests.post(
    "http://127.0.0.1:8000/generate",
    json={"prompt": "A red fishing boat on a beach at golden hour, oil painting"},
)
response.raise_for_status()

with open("boat.png", "wb") as f:
    f.write(response.content)
```

The API docs are at http://127.0.0.1:8000/docs.

Every request uses a new random seed, so the same prompt gives you a different picture each time. Requests run one at a time because the graphics card can only handle one.

## Using another model

Z-Image-Turbo is the default and the one I've tested. To try another, copy the link to its file on Hugging Face and set it before downloading and starting the app:

```powershell
$env:MODEL_URL = "https://huggingface.co/OWNER/REPO/blob/main/model.gguf"
python download_models.py
uvicorn app.main:app
```

That's enough for other versions of Z-Image-Turbo. A different kind of model usually needs its own text encoder, VAE and settings too, which you can set with `TEXT_ENCODER_URL`, `VAE_URL`, `STEPS` and `CFG_SCALE`. It has to be a model that stable-diffusion.cpp supports.

These only last until you close the terminal. To go back sooner, run `Remove-Item Env:MODEL_URL`, and the same for any others you set.

## Changing things

Image size and the defaults are in `app/config.py`. Keep the width and height multiples of 16.

There's no login, so think twice before opening it up to the internet.

## Models

| Model | What it does | Size | Licence |
|---|---|---|---|
| [Z-Image-Turbo](https://huggingface.co/leejet/Z-Image-Turbo-GGUF) (4-bit) | makes the image | 3.7 GB | Apache 2.0 |
| [Qwen3-4B](https://huggingface.co/unsloth/Qwen3-4B-GGUF) (4-bit) | reads the prompt | 2.4 GB | Apache 2.0 |
| [Z-Image VAE](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo) | turns the result into pixels | 160 MB | Apache 2.0 |

stable-diffusion.cpp is MIT licensed. The models aren't stored in this repo.
