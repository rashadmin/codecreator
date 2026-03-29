import base64
from pathlib import Path
import re
import requests



MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
HEX_PREFIX_RE = re.compile(r"^0x0[0-9a-f]+", re.IGNORECASE)

EXCLUDED_DIRS = {
    ".git", ".github", ".ipynb_checkpoints",
    "__pycache__", "node_modules","tests"
    ".venv", "venv", ".idea", ".vscode",
    "dist", "build", "data", "dataset",'logs','migrations','env','lib'
}

ALLOWED_EXTENSIONS = {".py", ".ipynb", ".sql"}


EXCLUDED_FILES = {
    ".env", ".env.local", ".env.example",
    ".DS_Store", ".gitignore",
    "package-lock.json", "yarn.lock",
    "poetry.lock", "Pipfile.lock"
}

DATASET_EXTENSIONS = {
    ".csv", ".tsv", ".parquet", ".feather",
    ".h5", ".hdf5", ".arrow",
    ".avro", ".orc",".data",",xlsx"
    ".sqlite", ".db", ".mdb",".tsx",".md",".ts",".json"
}

BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".svg",
    ".pdf", ".zip", ".tar", ".gz", ".7z",
    ".mp4", ".mp3", ".wav",
    ".exe", ".bin", ".dll",
    ".pt", ".pth", ".onnx", ".npy", ".npz"
}

def should_skip(path: str, size: int | None = None) -> bool:
    p = Path(path)
    ext = p.suffix.lower()

    # skip paths with hex-like components (0x0n...)
    if any(HEX_PREFIX_RE.match(part) for part in p.parts):
        return True
    
    # skip directories containing excluded names (anywhere)
    for part in p.parts:
        part_lower = part.lower()
        if any(excl in part_lower for excl in EXCLUDED_DIRS):
            return True

    # skip known filenames
    if p.name in EXCLUDED_FILES:
        return True

    # skip datasets
    if ext in DATASET_EXTENSIONS:
        return True

    # skip binaries
    if ext in BINARY_EXTENSIONS:
        return True

    # size-based rule (allow large notebooks only)
    if size is not None and size > MAX_FILE_SIZE and ext != ".ipynb":
        return True
    
    if Path(path).suffix.lower() in ALLOWED_EXTENSIONS:
        return False


    return True



def get_hex_content(file_content_url,HEADERS,params):
    file_response = requests.get(file_content_url, headers=HEADERS, params=params)
    content = file_response.json()['content']
    return content

def decode(content):
    decoded_bytes = base64.b64decode(content)
    decoded_text = decoded_bytes.decode("utf-8", errors="ignore")
    return decoded_text
def ipynb_to_py(decoded_text):
    import json
    code_cells = []
    for cell in json.loads(decoded_text)['cells']:
        if cell['cell_type']=='code':
            code_cells.extend(cell['source'])
    return ''.join(code_cells)