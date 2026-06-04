"""Clear all __pycache__ directories and .pyc files."""
import pathlib
import shutil

count = 0
for d in pathlib.Path(".").rglob("__pycache__"):
    shutil.rmtree(str(d))
    count += 1
    print(f"  removed: {d}")
print(f"\nCleared {count} __pycache__ directories.")
