"""
FileManager - core class that manages file operations, undo/redo stacks,
navigation, and search functionality.
"""

import os
from pathlib import Path
from collections import deque

from file_manager.commands import (
    Command, CopyCommand, MoveCommand, RenameCommand,
    DeleteCommand, CreateFileCommand, CreateDirectoryCommand,
)
from file_manager.history import History


class FileManager:
    """
    Main file manager class.

    Demonstrates all 4 OOP pillars:
    - Encapsulation: private __undo_stack, __redo_stack, __current_dir
    - Inheritance: uses Command subclasses
    - Polymorphism: execute() called on any Command subclass
    - Abstraction: works through Command interface, not concrete details

    Demonstrates Composition: FileManager HAS-A History object.
    Demonstrates Command design pattern for undo/redo.
    """

    def __init__(self, start_dir: str = None):
        self.__current_dir = Path(start_dir) if start_dir else Path.cwd()
        self.__undo_stack = deque()
        self.__redo_stack = deque()
        self.__history = History("history.csv")  # Composition

    # ---------- Navigation ----------

    def get_current_dir(self) -> Path:
        """Return current working directory."""
        return self.__current_dir

    def change_directory(self, path: str) -> str:
        """Navigate to a different directory."""
        target = Path(path)
        if not target.is_absolute():
            target = self.__current_dir / path
        if not target.exists():
            raise FileNotFoundError(f"Directory not found: {target}")
        if not target.is_dir():
            raise NotADirectoryError(f"Not a directory: {target}")
        self.__current_dir = target.resolve()
        return f"Changed directory to '{self.__current_dir}'"

    def go_up(self) -> str:
        """Navigate to parent directory."""
        parent = self.__current_dir.parent
        if parent == self.__current_dir:
            return "Already at root directory"
        self.__current_dir = parent
        return f"Moved up to '{self.__current_dir}'"

    def list_directory(self, path: str = None, sort_by: str = "name",
                       show_hidden: bool = False) -> list:
        """
        List contents of current or specified directory.
        sort_by: 'name', 'size', 'modified'
        """
        target = Path(path) if path else self.__current_dir

        if not target.exists():
            raise FileNotFoundError(f"Directory not found: {target}")

        items = []
        for entry in target.iterdir():
            if not show_hidden and entry.name.startswith("."):
                continue
            try:
                stat = entry.stat()
                items.append({
                    "name": entry.name,
                    "type": "dir" if entry.is_dir() else "file",
                    "size": stat.st_size,
                    "modified": stat.st_mtime,
                    "path": str(entry),
                })
            except PermissionError:
                continue

        sort_keys = {
            "name": lambda x: x["name"].lower(),
            "size": lambda x: x["size"],
            "modified": lambda x: x["modified"],
        }
        key = sort_keys.get(sort_by, sort_keys["name"])
        items.sort(key=key)
        # Directories first
        items.sort(key=lambda x: 0 if x["type"] == "dir" else 1)
        return items

    def search(self, keyword: str, path: str = None, recursive: bool = True) -> list:
        """Search for files/directories by name keyword."""
        target = Path(path) if path else self.__current_dir
        results = []

        if recursive:
            for item in target.rglob(f"*{keyword}*"):
                results.append(str(item))
        else:
            for item in target.glob(f"*{keyword}*"):
                results.append(str(item))

        return results

    # ---------- Command execution ----------

    def _execute_command(self, command: Command) -> str:
        """Execute a command, push to undo stack, clear redo stack."""
        result = command.execute()
        self.__undo_stack.append(command)
        self.__redo_stack.clear()
        self.__history.add(command.description(), result, "success")
        return result

    # ---------- File operations ----------

    def copy(self, source: str, destination: str = None) -> str:
        """Copy file or directory."""
        src = self._resolve(source)
        dst = self._resolve(destination) if destination else self.__current_dir
        return self._execute_command(CopyCommand(str(src), str(dst)))

    def move(self, source: str, destination: str) -> str:
        """Move file or directory."""
        src = self._resolve(source)
        dst = self._resolve(destination)
        return self._execute_command(MoveCommand(str(src), str(dst)))

    def rename(self, source: str, new_name: str) -> str:
        """Rename file or directory."""
        src = self._resolve(source)
        return self._execute_command(RenameCommand(str(src), new_name))

    def delete(self, source: str) -> str:
        """Delete file or directory (recoverable via undo)."""
        src = self._resolve(source)
        return self._execute_command(DeleteCommand(str(src)))

    def create_file(self, name: str, path: str = None) -> str:
        """Create a new empty file."""
        target_dir = self._resolve(path) if path else self.__current_dir
        return self._execute_command(CreateFileCommand(str(target_dir / name)))

    def create_directory(self, name: str, path: str = None) -> str:
        """Create a new directory."""
        target_dir = self._resolve(path) if path else self.__current_dir
        return self._execute_command(CreateDirectoryCommand(str(target_dir / name)))

    # ---------- Undo / Redo ----------

    def undo(self) -> str:
        """Undo the last operation."""
        if not self.__undo_stack:
            return "Nothing to undo"
        command = self.__undo_stack.pop()
        result = command.undo()
        self.__redo_stack.append(command)
        self.__history.add(f"UNDO: {command.description()}", result, "undo")
        return result

    def redo(self) -> str:
        """Redo the last undone operation."""
        if not self.__redo_stack:
            return "Nothing to redo"
        command = self.__redo_stack.pop()
        result = command.execute()
        self.__undo_stack.append(command)
        self.__history.add(f"REDO: {command.description()}", result, "redo")
        return result

    def can_undo(self) -> bool:
        return len(self.__undo_stack) > 0

    def can_redo(self) -> bool:
        return len(self.__redo_stack) > 0

    def get_undo_stack(self) -> list:
        """Return list of undoable operation descriptions."""
        return [cmd.description() for cmd in self.__undo_stack]

    def get_redo_stack(self) -> list:
        """Return list of redoable operation descriptions."""
        return [cmd.description() for cmd in self.__redo_stack]

    # ---------- History ----------

    def get_history(self) -> list:
        """Return full operation history."""
        return self.__history.get_all()

    # ---------- Helpers ----------

    def _resolve(self, path: str) -> Path:
        """Resolve relative path against current directory."""
        p = Path(path)
        if not p.is_absolute():
            p = self.__current_dir / path
        return p
