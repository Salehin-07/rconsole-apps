import json
import os
import sys
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rconsole_apps import App, File, ManifestError, validate  # noqa: E402
from rconsole_apps.manifest import load, logo_src  # noqa: E402


class Manifest(unittest.TestCase):
    def test_example_is_valid(self):
        self.assertEqual(load(ROOT / "examples" / "hello", "ra-app-hello")["name"], "hello")

    def test_optional_fields(self):
        meta = validate({"name": "x", "web": True, "logo_url": "img/logo.png", "creator_link": "https://a.example",
                         "tags": ["games"], "anything_else": 1})
        self.assertEqual((meta["logo_url"], meta["creator_link"], meta["docs_link"], meta["tags"]),
                         ("img/logo.png", "https://a.example", "", ["games"]))
        self.assertEqual(logo_src("img/a b.png", "o/ra-app-x"),
                         "https://raw.githubusercontent.com/o/ra-app-x/HEAD/img/a%20b.png")
        for bad in ({"docs_link": "javascript:alert(1)"}, {"creator_link": 'https://a/"x'},
                    {"logo_url": "http://a.example/l.png"}, {"logo_url": "../l.png"}, {"logo_url": "run.py"},
                    {"tags": "games"}):
            with self.assertRaises(ManifestError, msg=bad):
                validate({"name": "x", "web": True, **bad})

    def test_rejects(self):
        good = {"name": "x", "web": True}
        validate(good)
        for bad in ({"name": "../x"}, {"name": "api"}, {"entry": "../a.py"}, {"web": False},
                    {"requirements": ["--index-url=http://evil"]}, {"commands": ["a b"]}):
            with self.assertRaises(ManifestError, msg=bad):
                validate({**good, **bad})
        with self.assertRaises(ManifestError):
            validate(good, "ra-app-other")


class Server(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["RA_APP_DATA"] = self.tmp.name
        app = App("t")
        app.get("/")(lambda req: req.url("x"))
        app.route("/f/<name>", methods=("PUT",))(lambda req, name: {"size": req.save_to(app.path(name))})
        app.get("/f/<name>")(lambda req, name: File(app.path(name)))
        app.get("/climb")(lambda req: File(app.path("..", "secret")))
        self.app = app
        self.server = app.server(0)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()
        os.environ.pop("RA_APP_DATA", None)

    def call(self, method, path, body=None, headers=None):
        c = HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        c.request(method, path, body, headers or {})
        r = c.getresponse()
        out = r.status, r.read()
        c.close()
        return out

    def test_routes_upload_and_range(self):
        self.assertEqual(self.call("GET", "/", headers={"X-Forwarded-Prefix": "/t"}), (200, b"/t/x"))
        status, body = self.call("PUT", "/f/a.bin", b"0123456789")
        self.assertEqual((status, json.loads(body)), (200, {"size": 10}))
        self.assertEqual(self.call("GET", "/f/a.bin", headers={"Range": "bytes=2-4"}), (206, b"234"))
        self.assertEqual(self.call("GET", "/f/a.bin", headers={"Range": "bytes=-3"}), (206, b"789"))
        self.assertEqual(self.call("GET", "/f/a.bin", headers={"Range": "bytes=50-"})[0], 416)
        self.assertEqual(self.call("GET", "/nope")[0], 404)
        self.assertEqual(self.call("POST", "/")[0], 405)

    def test_safety(self):
        self.assertEqual(self.call("PUT", "/f/a", b"x", {"Sec-Fetch-Site": "cross-site"})[0], 403)
        self.assertEqual(self.call("PUT", "/f/a", b"x", {"Origin": "http://evil.test"})[0], 403)
        self.assertEqual(self.call("GET", "/climb")[0], 404)



class SharedFiles(unittest.TestCase):
    def check(self, value):
        data = {"name": "demo", "web": True}
        if value is not None:
            data["files"] = value
        return validate(data)["files"]

    def test_values(self):
        self.assertEqual(self.check(None), [])
        self.assertEqual(self.check(False), [])
        self.assertEqual(self.check(True), ["data"])
        self.assertEqual(self.check(["data/a/", "./data/b", "data/a"]), ["data/a", "data/b"])

    def test_bad_values(self):
        for bad in ("data", [""], ["."], ["/etc"], ["data/../.."], [1], ["a\\b"]):
            with self.assertRaises(ManifestError, msg=repr(bad)):
                self.check(bad)


if __name__ == "__main__":
    unittest.main()
