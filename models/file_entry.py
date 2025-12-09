from dataclasses import dataclass

@dataclass
class FileEntry:
    original_name: str
    new_name: str
    extension: str
    full_path: str
    is_valid: bool = True
    error_message: str = ""
