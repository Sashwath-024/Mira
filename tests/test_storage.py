import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from mira.storage import atomic_text, staging


class StorageTests(unittest.TestCase):
    def test_failure_preserves_target(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)/"record"
            atomic_text(target,"original")
            with self.assertRaises(RuntimeError):
                with staging(target) as tmp:
                    tmp.write_text("partial")
                    raise RuntimeError("synthetic failure")
            self.assertEqual(target.read_text(),"original")
            self.assertEqual(list(target.parent.iterdir()),[target])

    def test_link_refused(self):
        with tempfile.TemporaryDirectory() as d:
            source = Path(d)/"source"
            source.write_text("original")
            linked = Path(d)/"linked"
            try:
                linked.hardlink_to(source)
            except PermissionError:
                # Some Windows sandboxes forbid creating even a temporary hard link.
                # Exercise the same check against a two-link stat result.
                linked.write_text("stand-in")
                info = source.stat()
                with patch.object(Path, "stat", return_value=info.__class__(
                        (*info[:3], 2, *info[4:]))):
                    with self.assertRaises(ValueError):
                        atomic_text(linked,"unexpected")
                return
            with self.assertRaises(ValueError):
                atomic_text(linked,"unexpected")
            self.assertEqual(source.read_text(),"original")
