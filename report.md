# File Manager

## 1. Introduction

### What is this application?

This is a terminal-based File Manager written in Python, developed as an OOP coursework project. The application allows users to navigate the file system and perform common file operations: copy, move, rename, delete, create files and directories, and search. It implements full **undo/redo** functionality using the **Command design pattern**, meaning every operation can be reversed.

### How to run the program

**Requirements:** Python 3.10+

```bash
# Clone the repository
git clone https://github.com/Domas242/File-Manager.git
cd File-Manager

# Run the program
python main.py
```

No external libraries are required — only the Python standard library is used.

### How to use the program

After launching, a terminal interface appears. Type commands and press Enter:

| Command | Description |
|---|---|
| `ls` | List files in current directory |
| `ls size` | List files sorted by size |
| `cd <path>` | Navigate to directory |
| `cd ..` | Go up one level |
| `copy <src> <dst>` | Copy file or folder |
| `move <src> <dst>` | Move file or folder |
| `rename <src> <new>` | Rename file or folder |
| `delete <name>` | Delete (recoverable with undo) |
| `mkfile <name>` | Create a new file |
| `mkdir <name>` | Create a new directory |
| `undo` | Undo last operation |
| `redo` | Redo last undone operation |
| `stack` | Show undo/redo stacks |
| `search <keyword>` | Search files by name |
| `history` | Show operation history |
| `help` | Show all commands |
| `exit` | Quit the program |

---

## 2. Body / Analysis

### OOP Pillars

#### Encapsulation

Private attributes are used throughout to protect internal state. In `FileManager`, the undo stack, redo stack, and current directory are all private:

```python
self.__current_dir = Path(start_dir)
self.__undo_stack = deque()
self.__redo_stack = deque()
self.__history = History("history.csv")
```

Access is only possible through public methods like `get_current_dir()`, `can_undo()`, etc. In the `History` class, the internal list of records is also private:

```python
self.__records = []
```

#### Abstraction

The abstract base class `Command` defines the interface for all operations without specifying implementation details:

```python
class Command(ABC):
    @abstractmethod
    def execute(self) -> str:
        pass

    @abstractmethod
    def undo(self) -> str:
        pass

    @abstractmethod
    def description(self) -> str:
        pass
```

`FileManager` works entirely through this interface — it never needs to know the details of how copying or deleting works internally.

#### Inheritance

All concrete operations inherit from `Command`:

```python
class CopyCommand(Command):
    ...

class MoveCommand(Command):
    ...

class RenameCommand(Command):
    ...

class DeleteCommand(Command):
    ...
```

Each subclass overrides `execute()`, `undo()`, and `description()` with its own logic.

#### Polymorphism

`FileManager._execute_command()` accepts any `Command` object and calls the same methods regardless of which subclass it is:

```python
def _execute_command(self, command: Command) -> str:
    result = command.execute()        # polymorphic call
    self.__undo_stack.append(command)
    self.__redo_stack.clear()
    return result
```

And when undoing:

```python
def undo(self) -> str:
    command = self.__undo_stack.pop()
    result = command.undo()           # polymorphic call
    self.__redo_stack.append(command)
    return result
```

The same `undo()` call behaves differently depending on whether `command` is a `DeleteCommand`, `RenameCommand`, etc.

---

### Design Pattern: Command Pattern

The **Command Pattern** is used to implement undo/redo functionality. Each file operation is encapsulated in its own class with `execute()` and `undo()` methods. Two stacks track history:

- `__undo_stack` — stores executed commands
- `__redo_stack` — stores undone commands (available for redo)

When a new operation is performed, `__redo_stack` is cleared — this matches standard undo/redo behaviour in all major applications.

The Command Pattern is the most suitable choice here because:
- It naturally supports undo/redo by storing the reverse operation inside each command
- New operations can be added easily without changing `FileManager`
- Each operation is self-contained and testable in isolation

---

### Composition and Aggregation

**Composition** is demonstrated between `FileManager` and `History`:

```python
class FileManager:
    def __init__(self, start_dir: str = None):
        self.__history = History("history.csv")  # Composition
```

`FileManager` owns its `History` object — when `FileManager` is destroyed, the `History` is too. `History` cannot exist independently of `FileManager` in this context.

---

### Reading from file and writing to file

The `History` class reads and writes operation records using a **CSV file** (`history.csv`):

```python
def _save(self):
    fieldnames = ["timestamp", "operation", "details", "status"]
    with open(self.__filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(self.__records)

def _load(self):
    with open(self.__filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        self.__records = list(reader)
```

Every operation (including undos and redos) is saved with a timestamp, description, and status. The history persists between program sessions.

---

### Testing

Unit tests are in `tests/test_manager.py` using Python's `unittest` framework. Tests cover:

- Creating files and directories
- Copy, move, rename, delete operations
- Undo and redo for each operation
- Edge cases: empty undo/redo stacks, nonexistent files
- Navigation: `cd`, `go_up`, listing
- Search functionality

Run tests:

```bash
python -m unittest discover tests
```

---

## 3. Results and Summary

### Results

- The File Manager successfully implements all six core file operations with full undo/redo support using the Command design pattern.
- The CSV-based history system persists operation logs between sessions and proved straightforward to implement with Python's standard `csv` module.
- The main challenge was implementing undo for deletion — since files cannot be "undeleted" from nothing, a hidden trash directory (`~/.file_manager_trash`) is used to store deleted files temporarily.
- All 4 OOP pillars are demonstrated clearly in the codebase, with each pillar directly mapping to a structural decision rather than being artificially added.
- The unit test suite covers 20+ test cases and catches regressions when modifying core logic.

### Conclusions

This coursework produced a functional terminal-based file manager that applies OOP principles in a practical context. The Command Pattern proved to be the most natural fit for undo/redo functionality, and implementing it deepened understanding of how abstraction and polymorphism work together. The program could be extended in several directions: a graphical interface using `tkinter`, file permissions management, a proper recycle bin with restore-by-name, or bookmark/favorites support for frequently visited directories.

---

## Resources

- [Python pathlib documentation](https://docs.python.org/3/library/pathlib.html)
- [Python shutil documentation](https://docs.python.org/3/library/shutil.html)
- [Command Pattern – Refactoring Guru](https://refactoring.guru/design-patterns/command)
- [Python unittest documentation](https://docs.python.org/3/library/unittest.html)
- [PEP 8 Style Guide](https://pep8.org/)
