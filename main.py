"""
File Manager - main entry point.
Terminal-based interface for navigating and managing files.
"""

import os
import sys
from datetime import datetime
from pathlib import Path

from file_manager import FileManager


def format_size(size: int) -> str:
    """Convert bytes to human-readable size."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def format_time(timestamp: float) -> str:
    """Convert timestamp to readable date."""
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")


def print_header(fm: FileManager):
    """Print current directory header."""
    print("\n" + "=" * 60)
    print(f"  📁  {fm.get_current_dir()}")
    undo_count = len(fm.get_undo_stack())
    redo_count = len(fm.get_redo_stack())
    print(f"  Undo: {undo_count}  |  Redo: {redo_count}")
    print("=" * 60)


def print_listing(items: list):
    """Print directory listing in a formatted table."""
    if not items:
        print("  (empty directory)")
        return
    print(f"  {'Type':<6} {'Name':<35} {'Size':<10} {'Modified'}")
    print("  " + "-" * 68)
    for item in items:
        icon = "[DIR]" if item["type"] == "dir" else "[FILE]"
        size = "-" if item["type"] == "dir" else format_size(item["size"])
        modified = format_time(item["modified"])
        print(f"  {icon:<6} {item['name']:<35} {size:<10} {modified}")


def print_help():
    """Print available commands."""
    print("""
  NAVIGATION
    ls [sort]           list files (sort: name/size/modified)
    cd <path>           change directory
    cd ..               go up one level

  FILE OPERATIONS
    copy <src> <dst>    copy file/folder to destination
    move <src> <dst>    move file/folder to destination
    rename <src> <new>  rename file/folder
    delete <name>       delete file/folder (recoverable)
    mkfile <name>       create new empty file
    mkdir <name>        create new directory

  UNDO / REDO
    undo                undo last operation
    redo                redo last undone operation
    stack               show undo/redo stacks

  OTHER
    search <keyword>    search files by name
    history             show operation history
    help                show this help
    exit                quit
""")


def run():
    fm = FileManager()
    print("\n  File Manager  |  type 'help' for commands")
    print_header(fm)
    print_listing(fm.list_directory())

    while True:
        try:
            raw = input("\n> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            sys.exit(0)

        if not raw:
            continue

        parts = raw.split(maxsplit=2)
        cmd = parts[0].lower()

        try:
            if cmd == "exit":
                print("Goodbye!")
                break

            elif cmd == "help":
                print_help()

            elif cmd == "ls":
                sort_by = parts[1] if len(parts) > 1 else "name"
                items = fm.list_directory(sort_by=sort_by)
                print_header(fm)
                print_listing(items)

            elif cmd == "cd":
                if len(parts) < 2:
                    print("Usage: cd <path>")
                    continue
                path = parts[1]
                if path == "..":
                    print(fm.go_up())
                else:
                    print(fm.change_directory(path))
                items = fm.list_directory()
                print_header(fm)
                print_listing(items)

            elif cmd == "copy":
                if len(parts) < 3:
                    print("Usage: copy <source> <destination>")
                    continue
                print(fm.copy(parts[1], parts[2]))

            elif cmd == "move":
                if len(parts) < 3:
                    print("Usage: move <source> <destination>")
                    continue
                print(fm.move(parts[1], parts[2]))

            elif cmd == "rename":
                if len(parts) < 3:
                    print("Usage: rename <source> <new_name>")
                    continue
                print(fm.rename(parts[1], parts[2]))

            elif cmd == "delete":
                if len(parts) < 2:
                    print("Usage: delete <name>")
                    continue
                confirm = input(f"  Delete '{parts[1]}'? (y/n): ").strip().lower()
                if confirm == "y":
                    print(fm.delete(parts[1]))
                else:
                    print("Cancelled.")

            elif cmd == "mkfile":
                if len(parts) < 2:
                    print("Usage: mkfile <name>")
                    continue
                print(fm.create_file(parts[1]))

            elif cmd == "mkdir":
                if len(parts) < 2:
                    print("Usage: mkdir <name>")
                    continue
                print(fm.create_directory(parts[1]))

            elif cmd == "undo":
                print(fm.undo())

            elif cmd == "redo":
                print(fm.redo())

            elif cmd == "stack":
                undo_list = fm.get_undo_stack()
                redo_list = fm.get_redo_stack()
                print(f"\n  Undo stack ({len(undo_list)}):")
                for i, op in enumerate(reversed(undo_list), 1):
                    print(f"    {i}. {op}")
                print(f"\n  Redo stack ({len(redo_list)}):")
                for i, op in enumerate(reversed(redo_list), 1):
                    print(f"    {i}. {op}")

            elif cmd == "search":
                if len(parts) < 2:
                    print("Usage: search <keyword>")
                    continue
                results = fm.search(parts[1])
                print(f"\n  Found {len(results)} result(s):")
                for r in results:
                    print(f"    {r}")

            elif cmd == "history":
                records = fm.get_history()
                print(f"\n  Operation history ({len(records)} entries):")
                print(f"  {'Time':<20} {'Operation':<40} {'Status'}")
                print("  " + "-" * 70)
                for r in records[-20:]:
                    print(f"  {r['timestamp']:<20} {r['operation']:<40} {r['status']}")

            else:
                print(f"  Unknown command: '{cmd}'. Type 'help' for commands.")

        except (FileNotFoundError, FileExistsError, NotADirectoryError,
                PermissionError) as e:
            print(f"  Error: {e}")
        except Exception as e:
            print(f"  Unexpected error: {e}")


if __name__ == "__main__":
    run()
