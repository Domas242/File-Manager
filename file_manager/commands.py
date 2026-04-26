"""
Command pattern implementation for undo/redo functionality.
Each file operation is encapsulated as a Command object.
"""

import shutil
import os
from abc import ABC, abstractmethod
from pathlib import Path


class Command(ABC):
    """Abstract base class for all file operations (Abstraction + Inheritance)."""

    @abstractmethod
    def execute(self) -> str:
        """Execute the file operation. Returns status message."""
        pass

    @abstractmethod
    def undo(self) -> str:
        """Undo the file operation. Returns status message."""
        pass

    @abstractmethod
    def description(self) -> str:
        """Human-readable description of the command."""
        pass


class CopyCommand(Command):
    """Copies a file or directory from source to destination."""

    def __init__(self, source: str, destination: str):
        self.__source = Path(source)
        self.__destination = Path(destination)
        self.__copied_path = None

    def execute(self) -> str:
        if not self.__source.exists():
            raise FileNotFoundError(f"Source not found: {self.__source}")
        if self.__source.is_dir():
            self.__copied_path = self.__destination / self.__source.name
            shutil.copytree(self.__source, self.__copied_path)
        else:
            self.__copied_path = self.__destination / self.__source.name
            shutil.copy2(self.__source, self.__copied_path)
        return f"Copied '{self.__source.name}' to '{self.__destination}'"

    def undo(self) -> str:
        if self.__copied_path and self.__copied_path.exists():
            if self.__copied_path.is_dir():
                shutil.rmtree(self.__copied_path)
            else:
                self.__copied_path.unlink()
            return f"Undo copy: removed '{self.__copied_path.name}'"
        return "Nothing to undo"

    def description(self) -> str:
        return f"Copy '{self.__source.name}' → '{self.__destination}'"


class MoveCommand(Command):
    """Moves a file or directory from source to destination."""

    def __init__(self, source: str, destination: str):
        self.__source = Path(source)
        self.__destination = Path(destination)
        self.__moved_to = None

    def execute(self) -> str:
        if not self.__source.exists():
            raise FileNotFoundError(f"Source not found: {self.__source}")
        self.__moved_to = self.__destination / self.__source.name
        shutil.move(str(self.__source), str(self.__moved_to))
        return f"Moved '{self.__source.name}' to '{self.__destination}'"

    def undo(self) -> str:
        if self.__moved_to and self.__moved_to.exists():
            shutil.move(str(self.__moved_to), str(self.__source))
            return f"Undo move: returned '{self.__source.name}' to original location"
        return "Nothing to undo"

    def description(self) -> str:
        return f"Move '{self.__source.name}' → '{self.__destination}'"


class RenameCommand(Command):
    """Renames a file or directory."""

    def __init__(self, source: str, new_name: str):
        self.__source = Path(source)
        self.__new_path = self.__source.parent / new_name
        self.__old_name = self.__source.name

    def execute(self) -> str:
        if not self.__source.exists():
            raise FileNotFoundError(f"File not found: {self.__source}")
        if self.__new_path.exists():
            raise FileExistsError(f"'{self.__new_path.name}' already exists")
        self.__source.rename(self.__new_path)
        return f"Renamed '{self.__old_name}' to '{self.__new_path.name}'"

    def undo(self) -> str:
        if self.__new_path.exists():
            self.__new_path.rename(self.__source)
            return f"Undo rename: '{self.__new_path.name}' → '{self.__old_name}'"
        return "Nothing to undo"

    def description(self) -> str:
        return f"Rename '{self.__old_name}' → '{self.__new_path.name}'"


class DeleteCommand(Command):
    """Deletes a file or directory (moves to trash folder for undo support)."""

    TRASH_DIR = Path.home() / ".file_manager_trash"

    def __init__(self, source: str):
        self.__source = Path(source)
        self.__trash_path = None

    def execute(self) -> str:
        if not self.__source.exists():
            raise FileNotFoundError(f"File not found: {self.__source}")
        DeleteCommand.TRASH_DIR.mkdir(exist_ok=True)
        self.__trash_path = DeleteCommand.TRASH_DIR / self.__source.name
        # avoid name collision in trash
        counter = 1
        while self.__trash_path.exists():
            self.__trash_path = DeleteCommand.TRASH_DIR / f"{self.__source.stem}_{counter}{self.__source.suffix}"
            counter += 1
        shutil.move(str(self.__source), str(self.__trash_path))
        return f"Deleted '{self.__source.name}' (moved to trash)"

    def undo(self) -> str:
        if self.__trash_path and self.__trash_path.exists():
            shutil.move(str(self.__trash_path), str(self.__source))
            return f"Undo delete: restored '{self.__source.name}'"
        return "Nothing to undo"

    def description(self) -> str:
        return f"Delete '{self.__source.name}'"


class CreateFileCommand(Command):
    """Creates a new empty file."""

    def __init__(self, path: str):
        self.__path = Path(path)

    def execute(self) -> str:
        if self.__path.exists():
            raise FileExistsError(f"'{self.__path.name}' already exists")
        self.__path.touch()
        return f"Created file '{self.__path.name}'"

    def undo(self) -> str:
        if self.__path.exists():
            self.__path.unlink()
            return f"Undo create: removed '{self.__path.name}'"
        return "Nothing to undo"

    def description(self) -> str:
        return f"Create file '{self.__path.name}'"


class CreateDirectoryCommand(Command):
    """Creates a new directory."""

    def __init__(self, path: str):
        self.__path = Path(path)

    def execute(self) -> str:
        if self.__path.exists():
            raise FileExistsError(f"'{self.__path.name}' already exists")
        self.__path.mkdir(parents=True)
        return f"Created directory '{self.__path.name}'"

    def undo(self) -> str:
        if self.__path.exists() and self.__path.is_dir():
            shutil.rmtree(self.__path)
            return f"Undo create: removed directory '{self.__path.name}'"
        return "Nothing to undo"

    def description(self) -> str:
        return f"Create directory '{self.__path.name}'"
