import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from rconsole_apps import app as lib


class Placeholders(unittest.TestCase):
    def test_only_data_placeholders_are_fetched(self):
        data, other = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
        for folder in (data, other):
            (folder / "a b.bin").write_bytes(lib.PLACEHOLDER + b"{}")
        (data / "real.bin").write_bytes(b"x")
        with mock.patch.dict(os.environ, RA_APP_DATA=str(data)):
            res = lib._fetch_first(data / "a b.bin")
            self.assertEqual((res.status, res.headers["X-Rconsole-Hydrate"]), (409, "app-data:a%20b.bin"))
            self.assertIsNone(lib._fetch_first(data / "real.bin"))
            self.assertIsNone(lib._fetch_first(other / "a b.bin"))


if __name__ == "__main__":
    unittest.main()
