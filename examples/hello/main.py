from rconsole_apps import App

app = App("hello")


@app.get("/")
def home(req):
    count = app.load("visits", 0) + 1
    app.save("visits", count)
    return f"<h1>Hello 👋</h1><p>Visit number {count}.</p>"


@app.command("greet", help="say hello")
def greet(args):
    print("Hello", " ".join(args) or "from an ra-app")


app.run()
