"""First-party development fixtures. Keep this module out of the runner image."""
import json
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

from sqlalchemy import text


@contextmanager
def serve(respond):
    class Handler(BaseHTTPRequestHandler):
        def handle_request(self):
            url = urlsplit(self.path)
            form = parse_qs(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode())
            status, body, headers = respond(self.command, url.path, parse_qs(url.query), form, self.headers)
            content_type = "text/html; charset=utf-8"
            if not isinstance(body, str):
                body = json.dumps(body)
                content_type = "application/json"
            body = body.encode()
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            for name, value in headers.items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(body)

        do_GET = do_POST = do_DELETE = handle_request

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join(timeout=5)


SHOP = """<!doctype html><title>Catalog</title><h1>Shopping catalog</h1>
<button>Show stock</button><button>Sort by price</button><button>Add notebook</button>
<label>Notebook quantity<select><option>1</option><option>2</option></select></label>
<p role="status" id="result"></p><p id="items">Satchel, Notebook, Pencil case</p>
<p id="cart"></p><script>
const [stock, sort, add] = document.querySelectorAll('button');
const quantity = document.querySelector('select');
const cart = document.querySelector('#cart');
function display() {
    cart.textContent = 'Notebook quantity: ' + (localStorage.getItem('quantity') || '0');
}
stock.onclick = () => {
    result.setAttribute('aria-busy', 'true');
    setTimeout(() => {
        result.textContent = 'In stock products';
        result.setAttribute('aria-busy', 'false');
    }, 180);
};
sort.onclick = () => { items.textContent = 'Notebook, Pencil case, Satchel'; };
add.onclick = () => { localStorage.setItem('quantity', '1'); quantity.value = '1'; display(); };
quantity.onchange = () => { localStorage.setItem('quantity', quantity.value); display(); };
quantity.value = localStorage.getItem('quantity') || '1';
display();
</script>"""


@contextmanager
def shopping():
    with serve(lambda method, path, *_: (200, SHOP, {}) if method == "GET" and path == "/"
               else (404, "", {})) as url:
        yield url


BOOKING = """<!doctype html><title>Bookings</title><h1>Practice bookings</h1>
<form method="post" action="/review">
<label>Booking date<input type="date" name="date" required value="2030-03-15"></label>
<label>Test reference<input name="marker" required></label>
<button type="button">Check availability</button><button type="submit">Review booking</button></form>
<p id="availability" role="status"></p>
<script>
const field = document.querySelector('[name=date]');
const notice = document.querySelector('#availability');
field.onchange = () => { notice.textContent = 'Selected date: ' + field.value; };
document.querySelector('[type=button]').onclick = async () => {
    notice.textContent = '';
    notice.setAttribute('aria-busy', 'true');
    const response = await fetch('/availability?date=' + encodeURIComponent(field.value));
    const data = await response.json();
    setTimeout(() => { notice.textContent = data.message; notice.setAttribute('aria-busy', 'false'); }, 180);
};
</script>"""
DAY = "2030-03-15"


@contextmanager
def booking(engine):
    table = "booking_" + uuid4().hex[:12]
    from html import escape

    def read(marker):
        with engine.connect() as db:
            return db.execute(text(f"SELECT marker, day FROM {table} WHERE marker=:marker"),
                              {"marker": marker}).mappings().all()

    def respond(method, path, query, form, headers):
        date = form.get("date", query.get("date", [""]))[0]
        marker = form.get("marker", query.get("reference", [""]))[0]
        if method == "GET" and path == "/":
            return 200, BOOKING, {}
        if method == "GET" and path == "/availability":
            return 200, {"message": "Slots available" if date == DAY else "Date is outside the booking window"}, {}
        if method == "POST" and path in {"/review", "/reserve"}:
            if date != DAY:
                return 422, '<p role="status">Date is outside the booking window</p>', {}
            if not marker or len(marker) > 80 or not marker.isascii() or not marker.replace("-", "").replace("_", "").isalnum():
                return 422, '<p role="status">A test reference is required</p>', {}
            if path == "/review":
                return 200, (f'<p>Review booking for {DAY}</p><form action="/reserve" method="post">'
                             f'<input type="hidden" name="date" value="{DAY}">'
                             f'<input type="hidden" name="marker" value="{escape(marker)}">'
                             '<button>Place booking</button></form>'), {}
            with engine.begin() as db:
                db.execute(text(f"INSERT INTO {table} VALUES (:marker,:day) ON CONFLICT DO NOTHING"),
                           {"marker": marker, "day": DAY})
            return 200, f'<p role="status">Booking confirmed: {DAY}</p>', {}
        if method == "GET" and path == "/bookings":
            return 200, {"results": [dict(id=row["marker"], owner=row["marker"], details={"day": row["day"]})
                                    for row in read(marker)]}, {}
        if path.startswith("/bookings/"):
            marker = path.split("/")[-1]
            rows = read(marker)
            if not rows:
                return 404, {}, {}
            if method == "GET":
                return 200, {"id": marker, "owner": marker, "details": {"day": rows[0]["day"]}}, {"ETag": '"booking-v1"'}
            if method == "DELETE" and marker != "unrelated" and headers.get("If-Match") == '"booking-v1"':
                with engine.begin() as db:
                    db.execute(text(f"DELETE FROM {table} WHERE marker=:marker"), {"marker": marker})
                return 204, "", {}
        return 404, "", {}

    with engine.begin() as db:
        db.execute(text(f"CREATE TABLE {table} (marker VARCHAR(80) PRIMARY KEY, day VARCHAR(10) NOT NULL)"))
        db.execute(text(f"INSERT INTO {table} VALUES ('unrelated', :day)"), {"day": DAY})
    try:
        with serve(respond) as url:
            profile = {
                "database_url_env": "QA_VERIFIER_PHASE_E",
                "resources": {"submit_path": "/reserve", "marker_alias": "marker",
                              "lookup_path": "/bookings", "lookup_parameter": "reference",
                              "items": ["results"], "id_field": "id", "owner_field": "owner",
                              "item_path": "/bookings/{id}", "remove": True},
                "checks": [
                    {"id": "api-day", "layer": "api", "path": "/bookings/{id}", "item": True,
                     "field": ["details", "day"], "expected": DAY, "depends_on": ["booked"]},
                    {"id": "db-day", "layer": "database", "table": table, "key_column": "marker",
                     "column": "day", "expected": DAY, "depends_on": ["api-day"]},
                ],
            }
            yield url, profile, read
    finally:
        with engine.begin() as db:
            db.execute(text(f"DROP TABLE {table}"))
