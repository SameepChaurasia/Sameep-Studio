"""Reads your keys from the .env file in the project root. A key is never printed; an environment variable wins over the file."""
import os
from pathlib import Path


def studio_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_api_keys() -> dict[str, str]:
    """Every NAME=value pair of .env, also exported so that tools started from here (kaggle, huggingface) see them."""
    file, keys = studio_root() / '.env', {}
    for line in file.read_text(encoding='utf-8-sig').splitlines() if file.is_file() else []:
        name, eq, value = line.strip().partition('=')
        name = name.strip()
        if not eq or name.startswith('#'):
            continue
        keys[name] = os.environ.get(name) or value.strip().strip('"').strip("'")
        if keys[name]:
            os.environ[name] = keys[name]
    return keys


def require_key(name: str) -> str:
    value = load_api_keys().get(name) or os.environ.get(name, '')
    if not value:
        raise SystemExit(f'{name} is empty. Put it into the .env file ({studio_root() / ".env"}). INSTALL.md says where to get it.')
    return value
