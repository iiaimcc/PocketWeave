from pathlib import Path

def pocketweave_root() -> str:
    """Returns the root directory of the pocketweave package."""
    root_path = Path(__file__).parent.parent.parent
    return str(root_path.resolve())