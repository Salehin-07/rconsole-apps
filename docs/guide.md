# Guide: build an app

## 1. Start

`ra new notes` creates a folder with two files that matter:

- `metadata.json` tells Rconsole what the app is ([all keys](metadata.md)).
- `main.py` is the program. It creates an `App`, declares what it does, and calls `app.run()`.

`app.run()` must be the last line: everything has to be declared before it.

## 2. A page

```python
@app.get("/")
def home(req):
    return "<h1>Notes</h1>"
```

A route function gets the [request](api.md#request) and returns what to send: text becomes HTML, a `dict`
or `list` becomes JSON.

Your app lives at `/notes/`, not at `/`. Write **relative** links (`href="add"`, `src="assets/x.js"`) or
use `req.url("add")`.

## 3. A form

```python
from rconsole_apps import Response
from urllib.parse import parse_qs

@app.post("/add")
def add(req):
    text = parse_qs(req.body().decode()).get("text", [""])[0]
    with app.lock:
        app.save("notes", app.load("notes", []) + [text])
    return Response(status=303, headers={"Location": req.url("")})
```

Text from a user must go through `app.escape()` before you put it in a page. Forms sent from other sites
are refused automatically.

## 4. Files and uploads

```python
from rconsole_apps import File

@app.route("/files/<name>", methods=("PUT",))
def upload(req, name):
    size = req.save_to(app.path("files", name), max_bytes=20 * 1024 * 1024)
    return {"size": size}

@app.get("/files/<name>")
def download(req, name):
    return File(app.path("files", name))
```

In the browser: `fetch("files/" + encodeURIComponent(file.name), {method: "PUT", body: file})`.
`app.path()` refuses names that would leave the data folder.

### Where files are kept

Keep everything in `app.data_dir` (or `app.path(...)`). It survives updates, is backed up, and with repo
storage on it is also stored in your repository (Rconsole 1.10.2 or later).

- To let users see it in the file manager, set `"files": true` in `metadata.json`.
- For large files that your app only serves to the browser, set `"lazy_data": true` and
  `"rconsole": "1.10.3"`. They stay in repo storage until `File(...)` first sends them
  ([details](metadata.md)). Never use it for a database or anything your code reads itself.

## 5. Static files

Put HTML, CSS, JavaScript and WebAssembly in a folder of your app and serve it:

```python
app.static("/assets", "assets")     # /notes/assets/app.js -> assets/app.js
```

## 6. A console command

```python
@app.command("note", help="save a note")
def note(args):
    print("saved:", " ".join(args))
```

List it in `metadata.json` too: `"commands": [{"name": "note", "help": "save a note"}]`. A command runs in
the directory the user is in, so it can work on their files. Do not ask for keyboard input. The name must
not clash with a console command or a program on the system.

## 7. A background job

```python
@app.background(every=300)
def check():
    ...
```

It runs once when the app starts, then every 300 seconds. An error is printed to the log and the job
continues. For an app without a page set `"background": true`.

## 8. Debug

- `ra check` for metadata mistakes.
- `python main.py` to run locally; `python main.py --command note hi` to try a command.
- In Rconsole: `app install /home/rconsole/ra-app-notes` installs a local folder, `app update notes`
  copies your changes again, `app logs notes` shows what the app printed.
