import os
from pathlib import Path
from models.file_entry import FileEntry

def load_files(folder_path: str) -> list[FileEntry]:
    entries = []
    for file in os.listdir(folder_path):
        path = Path(folder_path) / file
        if path.is_file():
            name = path.stem
            ext = path.suffix
            entries.append(FileEntry(
                original_name=name,
                new_name=name,
                extension=ext,
                full_path=str(path)
            ))
    return entries
