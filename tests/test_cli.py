import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "resources" / "test.txt"


class TestCLI(unittest.TestCase):
    def run_cli(
        self, *args: str | Path, cwd: str | Path = ROOT, env: dict[str, str] | None = None
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "workday", *args],
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_original_command_from_another_directory(self):
        with TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, ROOT / "src" / "wordpaths.py", FIXTURE, "cat", "dog"],
                cwd=directory,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "cat -> cot -> cog -> dog\n")
        self.assertEqual(result.stderr, "")

    def test_verbose_output_goes_to_stderr(self):
        result = self.run_cli("--verbose", FIXTURE, "cat", "dog")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "cat -> cot -> cog -> dog\n")
        self.assertIn("unique words", result.stderr)

    def test_rereads_edited_dictionary_and_reports_disconnected_words(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "words.txt"
            path.write_text("cat\ncot\ncog\ndog\n", encoding="utf-8")
            initial = self.run_cli(path, "cat", "dog", cwd=directory)
            path.write_text("cat\ncot\ndog\n", encoding="utf-8")
            result = self.run_cli(path, "cat", "dog", cwd=directory)
            self.assertEqual(list(Path(directory).iterdir()), [path])
        self.assertEqual(initial.returncode, 0, initial.stderr)
        self.assertEqual(initial.stdout, "cat -> cot -> cog -> dog\n")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, "No path found from 'cat' to 'dog'.\n")
        self.assertEqual(result.stderr, "")

    def test_input_errors_do_not_print_ladders(self):
        with TemporaryDirectory() as directory:
            unreadable = Path(directory) / "invalid-utf8.txt"
            unreadable.write_bytes(b"\xff")
            cases = (
                ((Path(directory) / "XXXX.txt", "cat", "dog"), "could not read dictionary"),
                ((unreadable, "cat", "dog"), "could not read dictionary"),
                ((FIXTURE, "xxxxx", "yyyyy"), "'xxxxx' is not in the dictionary"),
                ((FIXTURE, "cat"), "required: end"),
            )
            for args, message in cases:
                with self.subTest(args=args):
                    result = self.run_cli(*args)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(message, result.stderr)
                    self.assertNotIn("Traceback", result.stderr)

    def test_latin1_dictionary(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "words.txt"
            path.write_text("café\ncafe\nsafe\n", encoding="latin-1")
            result = self.run_cli("--encoding", "latin-1", path, "café", "safe")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "café -> cafe -> safe\n")
        self.assertEqual(result.stderr, "")

    def test_stdout_escapes_unencodable_characters(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "words.txt"
            path.write_text("café\ncafe\nsafe\nnote\n", encoding="latin-1")
            for encoding in ("ascii", "cp1251"):
                env = {**os.environ, "PYTHONIOENCODING": f"{encoding}:strict"}
                for end, code, output in (
                    ("safe", 0, r"caf\xe9 -> cafe -> safe"),
                    ("note", 1, r"No path found from 'caf\xe9' to 'note'."),
                ):
                    with self.subTest(encoding=encoding, end=end):
                        result = self.run_cli("--encoding", "latin-1", path, "café", end, env=env)
                        self.assertEqual(result.returncode, code, result.stderr)
                        self.assertEqual(result.stdout, output + "\n")
                        self.assertEqual(result.stderr, "")

    def test_help(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("usage: workday", result.stdout)
