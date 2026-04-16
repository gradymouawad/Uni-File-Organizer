from pathlib import Path
import re
import shutil
import argparse
import logging

inbox_dir = Path.home() / "Desktop"
base_dir = Path.home() / ".Trash"

dr = False       #flip to false to move

def scan_source(folder: Path) -> list[Path]:

    files = []

    for item in folder.iterdir():
        if item.name.startswith("Screenshot") and item.is_file():
            files.append(item)

    return files 

def move(src: Path, trash_dir: Path, dryrun: bool) -> Path:
    dest = trash_dir / src.name

    if dryrun:
        print(f"would trash: {src.name}")
        return dest
    
    shutil.move(str(src), str(dest))
    return dest

def execute() -> None:

    screenshots = scan_source(inbox_dir) 
    print(f"Found {len(screenshots)} screenshots")
    
    for item in screenshots:
        move(item, base_dir, dr)
        
if __name__ == "__main__":
    execute()