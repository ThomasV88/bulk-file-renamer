import re

INVALID_CHARS = r'[\\\/:*?"<>|]'

def validate_file_entries(entries):
    names = [e.new_name + e.extension for e in entries]

    duplicates = set([x for x in names if names.count(x) > 1])

    for e in entries:
        full_name = e.new_name + e.extension

        if not e.new_name.strip():
            e.is_valid = False
            e.error_message = "Name cannot be empty"
        elif re.search(INVALID_CHARS, e.new_name):
            e.is_valid = False
            e.error_message = "Invalid characters"
        elif full_name in duplicates:
            e.is_valid = False
            e.error_message = "Duplicate name"
        else:
            e.is_valid = True
            e.error_message = ""
