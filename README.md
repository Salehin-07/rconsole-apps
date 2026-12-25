# rconsole-apps

Build **ra-apps**: apps for [Rconsole](https://github.com/Salehin-07/rconsole-ark) (1.10.0 or newer).
Standard library only. Rconsole ships this library, so users of your app install nothing extra.

## Make one

```bash
pip install git+https://github.com/Salehin-07/rconsole-apps
ra new notes            # creates ra-app-notes/
cd ra-app-notes
ra check                # validate metadata.json
python main.py          # http://127.0.0.1:8000/
```

Push the folder to a public GitHub repository named `ra-app-notes`. It then appears in the console's
app store (GitHub search can take a while to list new repositories). Install it directly any time:

```bash
app install your-github-name/notes
app install /home/rconsole/ra-app-notes    # a local folder, while developing
```

## metadata.json (required, at the top level)

| Key | Meaning |
| --- | --- |
| `name` | Required. Must match the repository: `ra-app-<name>`. a-z, 0-9, `-`, up to 28. |
| `entry` | Python file to run. Default `main.py`. |
| `web` | `true` to serve at `/<name>/`. `{"rewrite": false}` turns off link rewriting. |
| `commands` | Console commands: `["notes"]` or `[{"name": "notes", "help": "..."}]`. |
| `background` | `true` for a worker with no page. |
| `requirements` | pip packages, installed into the app's own folder on first start. |
| `title`, `version`, `description`, `author`, `icon` | Shown in the store. |

At least one of `web`, `commands` or `background` is needed.

## The library

```python
from rconsole_apps import App, File, Response

app = App("notes")

@app.get("/")
def home(req):
    return "<form method=post action=add><input name=t></form>"

@app.route("/items/<id>", methods=("GET", "DELETE"))
def item(req, id):
    return {"id": id}                       # dict/list -> JSON

@app.route("/files/<name>", methods=("PUT",))
def upload(req, name):
    req.save_to(app.path("files", name))    # streamed to disk

@app.get("/files/<name>")
def download(req, name):
    return File(app.path("files", name))    # Range requests work

@app.command("notes", help="count notes")
def notes(args):
    print(len(app.load("notes", [])))

@app.background(every=60)
def tick():
    ...

app.static("/assets", "assets")
app.run()
```

- Keep all files in `app.data_dir` (`app.path`, `app.load`, `app.save`). Code is replaced on update; data stays.
- Use relative links (`href="add"`) or `req.url("add")`, because the app lives under `/<name>/`.
- Escape user text with `app.escape()`.
- A non-library app works too: listen on `127.0.0.1:$PORT` and keep files in `$RA_APP_DATA`.

## Limits and safety

- **An app is not sandboxed.** It runs on the host with the console's own user. Only admins can install,
  and they should read the code of anything they don't trust. A web page of an app shares the console's
  origin, so treat it with the same trust.
- Web apps need a login unless the admin installs with `--public`.
- Other users' VMs share the server's network and can reach an app's local port directly.
- The console proxy has no WebSockets, a 30 s timeout, and holds each request and response in memory.
