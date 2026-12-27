# Publishing and safety

## Publish

1. Make the GitHub repository public and name it `ra-app-<name>`.
2. Put `metadata.json` and your code at the top level.
3. Run `ra check`, commit and push.
4. On the GitHub repository page, add the topic **`rconsole-app`** (the gear next to *About*).

The topic puts the app in everyone's store; GitHub search can take a while to pick it up. Without it, the app
is still installable by `owner/name`. Symbolic links are not allowed, and the download limit is 64 MB.

## Install and update

```bash
app store [word]
app install owner/name          # --yes for owners the admin does not trust, --public for no login
app update name
app uninstall name              # deletes the app and its data; --keep-data keeps the data
```

Nothing updates by itself. An update replaces the code and keeps the data.

## Where app data is kept

The data folder is part of backups. With repo storage on (Rconsole 1.10.2 or later) it is stored in the repo
instead, so the backup limits of 20 MB per file and 40 MB per snapshot no longer apply to it. Without repo
storage they do, unless the server has a persistent disk. `app uninstall` without `--keep-data` deletes the
stored copy too.

## Safety

- **An app is not sandboxed.** It runs on the server as the console's user. Only admins can install apps.
- A web app's page has the same origin as the console, so hostile page script could act as the visitor.
- Web apps need a console login unless installed with `--public`.
- Users of other VMs share the server's network and can reach an app's port directly.
- A logo hosted elsewhere means the browser contacts that host.

## Limits

From Rconsole 1.10.0: The proxy streams uploads and downloads over 1 MB (responses need a `Content-Length`; rewritten HTML/CSS is still buffered). No WebSockets. It gives up if the app is silent for 120 seconds.
Older builds hold each request and response in memory and time out after 30 seconds, so keep files modest there.
