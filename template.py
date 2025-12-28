import os
from pathlib import Path
import logging

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

list_of_files = [
    "app/__init__.py",
    "app/main.py",
    "app/api/__init__.py",
    "app/api/v1/__init__.py",
    "app/api/v1/routes_user.py",
    "app/core/__init__.py",
    "app/core/config.py",
    "app/models/__init__.py",
    "app/schemas/__init__.py",
    "app/services/__init__.py",
    "app/utils/__init__.py",   
    ".env",
    "requirements.txt",
    "README.md",
    "run.py",
    "setup.py"
]

for filepath in list_of_files:
    filepath = Path(filepath)
    if filepath.parent != Path(""):
        os.makedirs(filepath.parent, exist_ok=True)
        logging.info(f"Created directory: {filepath.parent}")

    if not filepath.exists():
        filepath.touch()
        logging.info(f"Created file: {filepath}")
    else:
        logging.info(f"File already exists: {filepath}")
