from pathlib import Path
import re
import shutil
import argparse
import logging

inbox_dir = Path.home() / "Desktop" #Path object here just uses path objects to smartly manipulate directories.
base_dir = Path.home() / "Desktop" / "UNI"  #Path.home() just safely puts me in Users/gmouawad

DRY_RUN = False

type_map = { #made a dictionary here. So "V" can be mapped to real directory names
    "A": "Assignments",
    "N": "Notes",
    "L": "Labs", #for harm replace w tutorial
    "E": "Exam",
}

#-----FILENAME PATTERN------# do 6 letters for harm (subject)
filename_re = re.compile(
    r"^U(?P<year>[1-4])" #^U = start of name must be U. ?P<year>[1-4] means next digit is from 1-4, store as *year* [1-4]
    r"(?P<subject>[A-Z]{4})" #[A-Z] just sets allowed characters. {4} is the amount of characters.
    r"(?P<course>[A-Z0-9]{4})"
    r"(?P<kind>[ANLE])?" #no {} means exactly 1 letter (same as line 19)
    r"_"
    r"(?P<title>.+)" #this means anything after the previous string is thrown into <title>
    r"\.(?P<ext>[^.]+)$" #means find [^.] (anything but a dot) after \. (a dot). Groups into <ext>. $ = end of string
)

def parse_filename(file_path: Path):
    #---
    #Given a Path to a file, try to parse its name using your naming format.
    #Returns a dict of metadata if it matches, otherwise returns None.
    #---

    name = file_path.name
    match = filename_re.match(name) #creates a match object under "re". group 0 is full matched name. Each group following matches the filepattern
    if not match:
        return None
    meta = match.groupdict()
    meta["year"] = int(meta["year"])
    return meta

def scan_source(folder: Path) -> list[Path]: #this means folder is expected to be a path object, that returns a list of path objects (type hint).
    #---returns list of files inside "folder" (NOT RECURSIVE)---#
    
    files: list[Path] = [] #(type hint) files is a list of path objects that is empty rn

    for item in folder.iterdir():
        #skip .ds and non-files
        if item.name.startswith("."):
            continue
        if item.is_file():
            files.append(item)
    return files

def destination_for(meta: dict, base_dir: Path, type_map: dict) -> Path:
    #---BUILD DESTINATION FOR PARSED FILE---#
    year_folder = f"Year {meta['year']}" #f denotes formatted string. Its basically saying year_folder = Year (#)
    subject_folder = meta["subject"]
    course_folder = meta["course"]
    kind = meta.get("kind")
    type_folder = type_map.get(kind, "other") #labels kind as other if no letter is specified

    file_path = base_dir / "COURSES" / year_folder / subject_folder / course_folder

    if kind:
        return file_path / type_folder
    return file_path

def dir_check(folder: Path) -> None: #FOLDER IS A PARAMETER: it expects a function an input, that is a path object
    #---CREATES PARENT FOLDER IF IT DOESNT EXIST---#
    folder.mkdir(parents=True, exist_ok=True)  #makedir is a method of path objects

def resolve_collision(dest_path: Path) -> Path:
    #---If dest path already exists, makes new path w/ (1), (2), etc---#
    if not dest_path.exists():
        return dest_path
    
    stem = dest_path.stem
    suffix = dest_path.suffix 
    parent = dest_path.parent

    i = 1
    while True:
        candidate = parent / f"{stem} ({i}){suffix}"
        if not candidate.exists():
            return candidate
        i += 1

def move(src: Path, dest: Path, dry_run: bool = True):

    final_dest = resolve_collision(dest)

    if dry_run:
        return final_dest
    
    dir_check(final_dest.parent)
    shutil.move(str(src), str(final_dest))
    return final_dest

def execute() -> None:
    files = scan_source(inbox_dir)

    print(f"\nScanning: {inbox_dir}")
    print(f"Found {len(files)} files\n")

    for f in files:
        meta = parse_filename(f)
        if meta is None:
            print(f"UNMATCHED   |   {f.name}")
        else:
             dest_folder = destination_for(meta, base_dir, type_map) #we pass it META and not F (f is the file name) because f has another job to do later.
             final_dest = move(f, dest_folder/f.name, dry_run=DRY_RUN)
             print(f"MATCHED     |   {f.name} -> {final_dest}")

if __name__ == "__main__":
    DRY_RUN = False
    execute()

# when you write a method function; ie. dest_path.exists, you make a reference to the object method. You need () to call it.
# Example: m = dest_path.exists (you assign m a method object that can be called), and the m() RUNS that method object [which is a function]