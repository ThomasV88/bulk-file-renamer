import os
from pathlib import Path
import uuid

def rename_files(entries):
    temp_mapping = {}

    # Phase 1: unique temp names
    for e in entries:
        old = Path(e.full_path)
        temp = old.with_name(old.stem + "_" + str(uuid.uuid4()) + e.extension)
        os.rename(old, temp)
        temp_mapping[temp] = e

    # Phase 2: rename to final names
    for temp_path, e in temp_mapping.items():
        new_path = Path(temp_path.parent) / (e.new_name + e.extension)
        os.rename(temp_path, new_path)
