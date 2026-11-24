"""Exercise a real local Compose deployment using only Python's standard library."""
import json
import secrets
import time
from http.cookiejar import CookieJar
from urllib.request import HTTPCookieProcessor, ProxyHandler, Request, build_opener

ORIGIN = "http://localhost:8080"
API = ORIGIN + "/api/v1"


def main():
    session = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))

    def request(path, body=None):
        payload = None if body is None else json.dumps(body).encode()
        req = Request(API + path, data=payload, headers={"Content-Type": "application/json",
                                                        "Origin": ORIGIN})
        with session.open(req, timeout=45) as response:
            return json.load(response)

    slug = "smoke-" + secrets.token_hex(6)
    request("/register", {"email": slug + "@example.org", "password": secrets.token_urlsafe(24)})
    project = request("/projects", {"slug": slug, "source": "sample:static"})
    path = f"/projects/{project['id']}"
    deployment = request(path + "/deployments", {})
    deadline = time.monotonic() + 780
    previous = None
    while time.monotonic() < deadline:
        history = request(path + "/deployments")
        current = next(item for item in history if item["id"] == deployment["id"])
        state = current["state"]
        if state != previous:
            print(slug, state, flush=True)
            previous = state
        if state == "LIVE":
            break
        if state in {"FAILED", "CANCELLED", "SUPERSEDED", "ROLLED_BACK"}:
            raise RuntimeError(f"Deployment {deployment['id']} ended in {state}")
        time.sleep(2)
    else:
        raise TimeoutError("Deployment did not become live within 13 minutes")

    # Keep authentication cookies away from the application being tested.
    public = build_opener(ProxyHandler({}))
    probe = Request(ORIGIN + "/", headers={"Host": slug + ".localhost"})
    with public.open(probe, timeout=5) as response:
        if b"Static deployment is live" not in response.read(65536):
            raise RuntimeError("The gateway did not serve the deployed sample")
    print("Verified", request(path)["url"])
    request(path + "/actions/delete", {})


if __name__ == "__main__":
    main()
