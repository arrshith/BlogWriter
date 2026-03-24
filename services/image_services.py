import os
from pathlib import Path


def generate_image(prompt: str) -> bytes:
    # Stub (replace with Gemini/OpenAI image)
    return b""


def save_image(path: Path, data: bytes):
    path.write_bytes(data)