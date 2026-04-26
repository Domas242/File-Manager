"""
Unit tests for File Manager.
Tests core functionality: operations, undo/redo, history, navigation.
"""

import unittest
import tempfile
import os
from pathlib import Path

from file_manager import FileManager
from file_manager.commands import (
    CopyCommand, MoveCommand, RenameCommand,
    DeleteCommand, CreateFileCommand, CreateDirectoryCommand,
)


class TestCreateOperations(unittest.TestCase):
    """Tests for file and directory creation."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.fm = FileManager(self.tmp)

    def test_create_file(self):
        result = self.fm.create_file("test.txt")
        self.assertIn("test.txt", result)
        self.assertTrue((Path(self.tmp) / "test.txt").exists())

    def test_create_directory(self):
        result = self.fm.create_directory("new_folder")
        self.assertIn("new_folder", result)
        self.assertTrue((Path(self.tmp) / "new_folder").is_dir())

    def test_create_file_already_exists(self):
        self.fm.create_file("exists.txt")
        with self.assertRaises(FileExistsError):
            self.fm.create_file("exists.txt")


class TestCopyOperation(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.fm = FileManager(self.tmp)
        self.src = Path(self.tmp) / "source.txt"
        self.src.write_text("hello")
        self.dst_dir = Path(self.tmp) / "destination"
        self.dst_dir.mkdir()

    def test_copy_file(self):
        self.fm.copy("source.txt", str(self.dst_dir))
        self.assertTrue((self.dst_dir / "source.txt").exists())
        self.assertTrue(self.src.exists())  # original still there

    def test_copy_nonexistent(self):
        with self.assertRaises(FileNotFoundError):
            self.fm.copy("nonexistent.txt", str(self.dst_dir))


class TestMoveOperation(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.fm = FileManager(self.tmp)
        self.src = Path(self.tmp) / "tomove.txt"
        self.src.write_text("data")
        self.dst_dir = Path(self.tmp) / "moved_here"
        self.dst_dir.mkdir()

    def test_move_file(self):
        self.fm.move("tomove.txt", str(self.dst_dir))
        self.assertTrue((self.dst_dir / "tomove.txt").exists())
        self.assertFalse(self.src.exists())

    def test_move_nonexistent(self):
        with self.assertRaises(FileNotFoundError):
            self.fm.move("ghost.txt", str(self.dst_dir))


class TestRenameOperation(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.fm = FileManager(self.tmp)
        self.src = Path(self.tmp) / "old_name.txt"
        self.src.write_text("content")

    def test_rename_file(self):
        self.fm.rename("old_name.txt", "new_name.txt")
        self.assertFalse(self.src.exists())
        self.assertTrue((Path(self.tmp) / "new_name.txt").exists())

    def test_rename_nonexistent(self):
        with self.assertRaises(FileNotFoundError):
            self.fm.rename("no_file.txt", "whatever.txt")


class TestDeleteOperation(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.fm = FileManager(self.tmp)
        self.src = Path(self.tmp) / "to_delete.txt"
        self.src.write_text("bye")

    def test_delete_file(self):
        self.fm.delete("to_delete.txt")
        self.assertFalse(self.src.exists())

    def test_delete_nonexistent(self):
        with self.assertRaises(FileNotFoundError):
            self.fm.delete("ghost.txt")


class TestUndoRedo(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.fm = FileManager(self.tmp)

    def test_undo_create_file(self):
        self.fm.create_file("undo_me.txt")
        self.assertTrue((Path(self.tmp) / "undo_me.txt").exists())
        self.fm.undo()
        self.assertFalse((Path(self.tmp) / "undo_me.txt").exists())

    def test_redo_create_file(self):
        self.fm.create_file("redo_me.txt")
        self.fm.undo()
        self.assertFalse((Path(self.tmp) / "redo_me.txt").exists())
        self.fm.redo()
        self.assertTrue((Path(self.tmp) / "redo_me.txt").exists())

    def test_undo_rename(self):
        f = Path(self.tmp) / "before.txt"
        f.write_text("x")
        self.fm.rename("before.txt", "after.txt")
        self.fm.undo()
        self.assertTrue(f.exists())
        self.assertFalse((Path(self.tmp) / "after.txt").exists())

    def test_undo_delete_restores_file(self):
        f = Path(self.tmp) / "restore_me.txt"
        f.write_text("restore")
        self.fm.delete("restore_me.txt")
        self.assertFalse(f.exists())
        self.fm.undo()
        self.assertTrue(f.exists())

    def test_undo_empty_stack(self):
        result = self.fm.undo()
        self.assertEqual(result, "Nothing to undo")

    def test_redo_empty_stack(self):
        result = self.fm.redo()
        self.assertEqual(result, "Nothing to redo")

    def test_redo_cleared_after_new_operation(self):
        self.fm.create_file("a.txt")
        self.fm.undo()
        self.assertTrue(self.fm.can_redo())
        self.fm.create_file("b.txt")
        self.assertFalse(self.fm.can_redo())


class TestNavigation(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.fm = FileManager(self.tmp)
        self.subdir = Path(self.tmp) / "subdir"
        self.subdir.mkdir()

    def test_change_directory(self):
        self.fm.change_directory(str(self.subdir))
        self.assertEqual(self.fm.get_current_dir(), self.subdir.resolve())

    def test_go_up(self):
        self.fm.change_directory(str(self.subdir))
        self.fm.go_up()
        self.assertEqual(self.fm.get_current_dir(), Path(self.tmp).resolve())

    def test_change_to_nonexistent(self):
        with self.assertRaises(FileNotFoundError):
            self.fm.change_directory("/nonexistent/path/xyz")

    def test_list_directory(self):
        Path(self.tmp, "file1.txt").write_text("a")
        Path(self.tmp, "file2.txt").write_text("b")
        items = self.fm.list_directory()
        names = [i["name"] for i in items]
        self.assertIn("file1.txt", names)
        self.assertIn("file2.txt", names)


class TestSearch(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.fm = FileManager(self.tmp)
        Path(self.tmp, "report_2024.txt").write_text("x")
        Path(self.tmp, "report_2025.txt").write_text("x")
        Path(self.tmp, "notes.txt").write_text("x")

    def test_search_finds_matches(self):
        results = self.fm.search("report")
        self.assertEqual(len(results), 2)

    def test_search_no_results(self):
        results = self.fm.search("zzznomatch")
        self.assertEqual(len(results), 0)


if __name__ == "__main__":
    unittest.main()
