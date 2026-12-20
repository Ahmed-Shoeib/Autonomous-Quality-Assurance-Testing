"""Local functional QA fixtures with independent native and JavaScript forms."""
from collections import Counter
from contextlib import contextmanager
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from threading import Thread
from urllib.parse import parse_qs


LIBRARY_HOME = """<title>Library</title><h1>Community Library</h1>
<a href="/reservation">Reserve a book</a><a href="/signin">Member sign in</a><a href="/session">Session state</a>"""
RESERVATION = """<title>Reservation</title><h1>Book reservation</h1>
<form method="post" action="/reserve">
<label>Reader name<input name="reader" required oninvalid="document.querySelector('#validation').textContent='Reader name is required'"></label>
<label>Pickup branch<select name="branch"><option>Main</option><option>North</option></select></label>
<label><input name="reminder" type="checkbox">Send reminder</label>
<button type="submit">Confirm reservation</button><p role="status" id="validation"></p></form>"""
NATIVE_LOGIN = """<h1>Library sign in</h1>
<form method="post" action="/login">
<label>Member ID<input name="username"></label><label>PIN<input type="password" name="password"></label>
<input type="submit" value="Enter library"></form>"""
STUDIO = """<title>Studio</title><main><h1>Studio access</h1>
<label for="email">Email address</label><input id="email" type="email">
<label for="pw">Passphrase</label><input id="pw" type="password">
<button type="button" id="send">Continue</button><p role="status" id="status"></p>
<a href="/session">Session state</a></main><script>
document.querySelector('#send').addEventListener('click', async () => {
  const data = new URLSearchParams({username: document.querySelector('#email').value,
                                    password: document.querySelector('#pw').value});
  const result = await fetch('/login', {method:'POST', body:data});
  setTimeout(() => { const p=document.createElement('p');p.setAttribute('role','status');
    p.textContent=result.ok?'Studio dashboard ready':'Sign in failed'; statusNode().replaceWith(p); }, 200);
});
function statusNode(){return document.querySelector('#status')}
</script>"""


@contextmanager
def functional_site(kind, *, reservation_heading="Book reservation"):
    counts = Counter()
    submitted = []

    class Site(BaseHTTPRequestHandler):
        def send_page(self, body, status=200, headers=()):
            data = ("<!doctype html>" + body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            for name, value in headers:
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/":
                return self.send_page(LIBRARY_HOME if kind == "library" else STUDIO)
            if self.path == "/reservation" and kind == "library":
                return self.send_page(RESERVATION.replace("Book reservation", reservation_heading))
            if self.path == "/signin" and kind == "library":
                return self.send_page(NATIVE_LOGIN)
            if self.path == "/session":
                signed_in = "session=allowed" in self.headers.get("Cookie", "")
                return self.send_page("<p>Signed in</p>" if signed_in else "<p>Signed out</p>")
            if self.path == "/api/status" and kind == "library":
                data = json.dumps({"service": {"state": "ready"}}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                return self.wfile.write(data)
            return self.send_page("<p>Not found</p>", 404)

        def do_POST(self):
            counts[self.path] += 1
            fields = parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())
            if self.path == "/reserve" and kind == "library":
                if not fields.get("reader"):
                    return self.send_page("<p>Reader name is required</p>", 422)
                submitted.append(fields)
                branch = escape(fields.get("branch", ["Main"])[0])
                reminder = "enabled" if "reminder" in fields else "disabled"
                return self.send_page(f"<title>Confirmed</title><p>Reservation placed</p>"
                                      f"<p>Pickup branch: {branch}</p><p>Reminder: {reminder}</p>")
            if self.path == "/login":
                if fields != {"username": ["reader@example.test"], "password": ["demo-pass"]}:
                    return self.send_page("Login failed", 403)
                return self.send_page("<p>Library member welcome</p>", headers=[("Set-Cookie", "session=allowed; Path=/; HttpOnly")])
            return self.send_page("Not found", 404)

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Site) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}", counts, submitted
        finally:
            server.shutdown()
            thread.join(timeout=5)
