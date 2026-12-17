"""Small standard-library JSON API and static file server for the web UI."""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from advisor import plan_trip, real_km
from graph import load_cities, load_segments
from rules import RULES, explain


HOST = "127.0.0.1"
PORT = 8000
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
WEATHER = ("none", "moderate", "heavy")
VEHICLES = ("sedan", "4x4")
STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/styles.css": ("styles.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}


def _rounded(value):
    return round(value)


def _meta():
    cities = load_cities()
    segments = load_segments()
    return {
        "cities": [
            {"name": name, "lat": coordinates[0], "lon": coordinates[1]}
            for name, coordinates in cities.items()
        ],
        "segments": [
            {"a": segment.city_a, "b": segment.city_b, "distance_km": _rounded(segment.distance)}
            for segment in segments
        ],
        "weather": list(WEATHER),
        "vehicles": list(VEHICLES),
        "rules": [
            {"name": rule.name, "description": rule.description, "level": rule.level}
            for rule in RULES
        ],
    }


def _route_edges(path):
    return {
        tuple(sorted((first, second)))
        for first, second in zip(path, path[1:])
    } if path else set()


def _make_plan(payload):
    if not isinstance(payload, dict):
        raise ValueError("Request body must be a JSON object.")

    start = payload.get("start")
    goal = payload.get("goal")
    month = payload.get("month")
    weather = payload.get("weather")
    vehicle = payload.get("vehicle")

    cities = load_cities()
    if not isinstance(start, str) or start not in cities:
        raise ValueError("Choose a valid start city.")
    if not isinstance(goal, str) or goal not in cities:
        raise ValueError("Choose a valid destination city.")
    if start == goal:
        raise ValueError("Start and destination must be different cities.")
    if isinstance(month, bool) or not isinstance(month, int) or not 1 <= month <= 12:
        raise ValueError("Month must be a whole number from 1 to 12.")
    if weather not in WEATHER:
        raise ValueError("Weather must be none, moderate, or heavy.")
    if vehicle not in VEHICLES:
        raise ValueError("Vehicle must be sedan or 4x4.")

    facts = {"month": month, "weather": weather, "vehicle": vehicle}
    plan = plan_trip(start, goal, facts)
    astar_result = plan["results"]["A*"]
    recommended = None
    if astar_result.path is not None:
        recommended = {
            "path": astar_result.path,
            "real_km": _rounded(real_km(plan, astar_result.path)),
            "cost": _rounded(astar_result.cost),
            "expanded": astar_result.expanded,
        }

    route_edges = _route_edges(astar_result.path)
    segments = []
    for segment in plan["segments"]:
        risk, fired = plan["assessment"][segment.key]
        segments.append({
            "a": segment.city_a,
            "b": segment.city_b,
            "distance_km": _rounded(segment.distance),
            "risk": risk,
            "rules": [rule.name for rule in fired],
            "explanation": explain(segment, facts, plan["assessment"]),
            "on_route": segment.key in route_edges,
        })

    algorithms = []
    for name, result in plan["results"].items():
        has_path = result.path is not None
        algorithms.append({
            "name": name,
            "path": result.path,
            "real_km": _rounded(real_km(plan, result.path)) if has_path else None,
            "cost": _rounded(result.cost) if has_path else None,
            "expanded": result.expanded,
            "optimal": (
                has_path
                and astar_result.path is not None
                and abs(result.cost - astar_result.cost) <= 1e-6
            ),
        })

    return {
        "start": start,
        "goal": goal,
        "facts": facts,
        "recommended": recommended,
        "segments": segments,
        "algorithms": algorithms,
    }


class RequestHandler(BaseHTTPRequestHandler):
    """Keep routes explicit so static-file requests cannot escape the frontend folder."""

    def _send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, file_name, content_type):
        try:
            body = (FRONTEND_DIR / file_name).read_bytes()
        except OSError:
            self._send_json(500, {"error": "The web UI file could not be read."})
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/meta":
            try:
                self._send_json(200, _meta())
            except Exception as error:
                self._send_json(500, {"error": f"Could not load route data: {error}"})
            return
        static_file = STATIC_FILES.get(path)
        if static_file:
            self._send_file(*static_file)
            return
        self._send_json(404, {"error": "Not found."})

    def do_POST(self):
        if urlsplit(self.path).path != "/api/plan":
            self._send_json(404, {"error": "Not found."})
            return
        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0 or content_length > 65536:
                raise ValueError("Request body must be between 1 and 65536 bytes.")
            body = self.rfile.read(content_length)
            payload = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Request body must contain valid JSON."})
            return
        except UnicodeDecodeError:
            self._send_json(400, {"error": "Request body must contain valid UTF-8 JSON."})
            return
        except ValueError as error:
            self._send_json(400, {"error": str(error)})
            return
        try:
            self._send_json(200, _make_plan(payload))
        except ValueError as error:
            self._send_json(400, {"error": str(error)})
        except Exception as error:
            self._send_json(500, {"error": f"Could not plan this trip: {error}"})


def main():
    server = ThreadingHTTPServer((HOST, PORT), RequestHandler)
    print(f"Mountain Route Advisor: http://{HOST}:{PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
