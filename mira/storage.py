"""Private local artifact handling for trusted project directories."""
from contextlib import contextmanager
from pathlib import Path
import tempfile


def direct(path):
    path = Path(path).absolute()
    if path.resolve() != path or path.is_symlink() or (path.is_file() and path.stat().st_nlink != 1):
        raise ValueError("Refusing linked artifact")
    return path


@contextmanager
def staging(path):
    target = direct(path)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        temp = Path(f.name)
    try:
        yield temp
        temp.replace(direct(target))
    finally:
        temp.unlink(missing_ok=True)


def atomic_text(path, text):
    with staging(path) as temp:
        temp.write_text(text, encoding="utf8")
