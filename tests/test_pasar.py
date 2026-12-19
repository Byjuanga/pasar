import importlib.machinery, importlib.util, os, shutil, subprocess, tempfile, threading, unittest
import xml.etree.ElementTree as ET
import urllib.error, urllib.request
from pathlib import Path
from unittest import mock

loader = importlib.machinery.SourceFileLoader("pasar", str(Path(__file__).parent.parent / "pasar"))
spec = importlib.util.spec_from_loader("pasar", loader)
pasar = importlib.util.module_from_spec(spec)
import sys; sys.dont_write_bytecode = True
loader.exec_module(pasar)


class QR(unittest.TestCase):
    @unittest.skipUnless(shutil.which("zbarimg"), "needs zbarimg")
    def test_decodes_every_version(self):
        for size in (5, 14, 15, 26, 40, 42, 60, 62, 80, 84, 100, 106):
            text = ("http://192.168.1.34:8765/aZ_-9" * 5)[:size]
            grid, k, b = pasar.qr_matrix(text), 6, 4
            n = len(grid) + 2 * b
            rows = [[0] * n] * b + [[0] * b + [int(c) for c in r] + [0] * b for r in grid] + [[0] * n] * b
            pix = "\n".join(" ".join(str(c) for c in r for _ in range(k)) for r in rows for _ in range(k))
            with tempfile.NamedTemporaryFile("w", suffix=".pbm") as f:
                f.write(f"P1\n{n*k} {n*k}\n{pix}\n"); f.flush()
                out = subprocess.run(["zbarimg", "-q", "--raw", f.name], capture_output=True, text=True).stdout
            self.assertEqual(out.strip(), text, size)


class Web(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "in"; self.dir.mkdir()
        self.file = Path(tmp.name) / "año <b>.bin"; self.file.write_bytes(bytes(range(256)) * 4000)
        self.app = pasar.App([self.file], "</textarea><script>@files", self.dir, once=True)
        self.app.log = lambda m: None
        self.srv = pasar.Server(("127.0.0.1", 0), pasar.Handler); self.srv.app = self.app
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close); self.addCleanup(self.srv.shutdown)
        self.root = f"http://127.0.0.1:{self.srv.server_address[1]}/"
        self.base = self.root + self.app.token + "/"

    def get(self, url, data=None):
        with urllib.request.urlopen(url, data) as r:
            return r.read()

    def test_page_escapes(self):
        page = self.get(self.base).decode()
        self.assertIn("año &lt;b&gt;.bin", page)
        self.assertIn("&lt;/textarea&gt;&lt;script&gt;@files", page)

    def test_wrong_token(self):
        for path in ("", "bad/", "bad/file/0", self.app.token):
            with self.assertRaises(urllib.error.HTTPError) as e:
                self.get(self.root + path)
            self.assertEqual(e.exception.code, 404); e.exception.close()

    def test_download_and_once(self):
        self.assertEqual(self.get(self.base + "file/0"), self.file.read_bytes())
        self.assertTrue(self.app.finished.wait(2))

    def test_upload_never_overwrites_or_escapes(self):
        for data in (b"one", b"two"):
            self.get(self.base + "upload?name=..%2F..%2Fx.txt", data)
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["x (1).txt", "x.txt"])
        self.assertEqual((self.dir / "x.txt").read_bytes(), b"one")

    def test_text_strips_escapes(self):
        with mock.patch.object(pasar, "clipboard_write", return_value=True) as w:
            self.get(self.base + "text", "hola\x1b[31m ñ".encode())
        w.assert_called_once_with("hola[31m ñ")

    def test_names(self):
        self.assertEqual(pasar.safe_name(".bashrc"), "bashrc")
        self.assertEqual(pasar.safe_name(".."), "archivo")
        self.assertLessEqual(len(pasar.safe_name("ñ" * 500 + ".jpg").encode()), 200)


class Integration(unittest.TestCase):
    def test_install_twice_and_uninstall(self):
        with tempfile.TemporaryDirectory() as d:
            uca = Path(d) / "c/Thunar/uca.xml"; uca.parent.mkdir(parents=True)
            original = "<actions>\n<action><name>mine</name><unique-id>1</unique-id></action>\n</actions>\n"
            uca.write_text(original)
            env = {"XDG_DATA_HOME": d + "/s", "XDG_CONFIG_HOME": d + "/c"}
            with mock.patch.dict("os.environ", env), mock.patch("builtins.print"), \
                    mock.patch.object(pasar.subprocess, "run"):
                pasar.integrate(True); pasar.integrate(True)
                names = [a.findtext("name") for a in ET.parse(uca).getroot()]
                self.assertEqual(names, ["mine", pasar.T["menu"]])
                pasar.integrate(False)
            self.assertEqual(uca.read_text(), original)
            self.assertEqual([p for p in (Path(d) / "s").rglob("*") if p.is_file()], [])


class Notifications(unittest.TestCase):
    def run_notify(self, items, choice):
        """Use fake desktop commands that record how they were called."""
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "log"
            for name, extra in (("notify-send", f"echo {choice}"), ("xdg-open", ""), ("gdbus", "")):
                f = Path(d) / name
                f.write_text(f'#!/bin/sh\n{{ printf "%s|" {name} "$@"; echo; }} >> "{log}"\n{extra}\n')
                f.chmod(0o755)
            real, procs = subprocess.Popen, []
            with mock.patch.dict("os.environ", PATH=d + ":" + os.environ["PATH"]), \
                    mock.patch.object(pasar.subprocess, "Popen", lambda *a, **k: procs.append(real(*a, **k)) or procs[-1]):
                pasar.notify(items)
                for p in procs:
                    p.wait(5)
            return log.read_text()

    def test_open_file(self):
        out = self.run_notify([Path("/tmp/a <b>'$(x).jpg")], "open")
        self.assertIn("a &lt;b&gt;'$(x).jpg", out)
        self.assertIn("xdg-open|/tmp/a <b>'$(x).jpg|", out)

    def test_several_files_show_folder(self):
        out = self.run_notify([Path("/tmp/a'b"), Path("/tmp/c")], "show")
        self.assertNotIn("--action=open", out)
        self.assertIn("['file:///tmp/a%27b', 'file:///tmp/c']", out)

    def test_only_web_links_can_be_opened(self):
        self.assertIn("xdg-open|https://example.com|", self.run_notify(["https://example.com"], "open"))
        self.assertNotIn("--action", self.run_notify(["file:///etc/passwd"], "x"))


if __name__ == "__main__":
    unittest.main()
