"""Capture model-generated HTML in an isolated browser and retain visual evidence."""

import hashlib
import io
import itertools
import json
import re
import sys
from pathlib import Path
from urllib.request import urlopen

from PIL import Image, ImageChops
from playwright.sync_api import Error, sync_playwright

THREE_URL = "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"
THREE_SHA256 = "170c6789f43217c96b3170f4b42fafe135de7f7cd48497a4218f9757ee1d49fa"
PAGE_URL = "https://giraffe.invalid/index.html"
CSP = (
    "default-src 'none'; "
    f"script-src 'unsafe-inline' {THREE_URL}; "
    "style-src 'unsafe-inline'; img-src data: blob:; "
    "sandbox allow-scripts; base-uri 'none'; form-action 'none'"
)


def extract_html(text):
    """Accept a complete standalone HTML response or one complete fenced document."""
    fenced = re.search(
        r"```(?:html)?[ \t]*\r?\n(.*?)\r?\n[ \t]*```", text, re.IGNORECASE | re.DOTALL
    )
    source = (fenced[1] if fenced else text).strip()
    if not re.match(r"(?:<!doctype html\s*>\s*)?<html\b", source, re.IGNORECASE):
        return None
    if not re.search(r"</html\s*>\s*$", source, re.IGNORECASE):
        return None
    return source


def render(source, output):
    # Fetch only the fixed library from the host. The browser receives its
    # verified bytes via interception and can never reach the model server.
    with urlopen(THREE_URL, timeout=15) as response:
        three = response.read(1024 * 1024)
    if hashlib.sha256(three).hexdigest() != THREE_SHA256:
        raise RuntimeError("pinned Three.js digest mismatch")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            chromium_sandbox=True, args=["--enable-unsafe-swiftshader"], timeout=15000
        )
        try:
            context = browser.new_context(
                viewport={"width": 800, "height": 500}, service_workers="block"
            )
            context.set_default_timeout(4000)
            page = context.new_page()
            context.route_web_socket("**/*", lambda socket: socket.close())

            def route_request(route):
                if (
                    route.request.url == PAGE_URL
                    and route.request.is_navigation_request()
                ):
                    route.fulfill(
                        body=source,
                        content_type="text/html",
                        headers={"content-security-policy": CSP},
                    )
                elif (
                    route.request.url == THREE_URL
                    and route.request.resource_type == "script"
                ):
                    route.fulfill(body=three, content_type="text/javascript")
                else:
                    route.abort()

            context.route("**/*", route_request)
            errors = []
            page.on(
                "pageerror",
                lambda error: (
                    errors.append(str(error)[:500]) if len(errors) < 8 else None
                ),
            )
            frames = []
            has_canvas = False
            try:
                page.goto(PAGE_URL, wait_until="load")
                for _ in range(10):
                    has_canvas |= page.locator("canvas:visible").count() > 0
                    frame = page.screenshot(timeout=4000)
                    frames.append(Image.open(io.BytesIO(frame)).convert("RGB"))
                    page.wait_for_timeout(150)
            except Error as exc:
                if page.is_closed() or not browser.is_connected():
                    raise RuntimeError("capture browser closed unexpectedly") from exc
                errors.append(str(exc).splitlines()[0][:500])

            engine_version = browser.version
        finally:
            browser.close()

    if frames:
        frames[0].save(output / "preview.png")
        frames[0].save(
            output / "walk.gif",
            save_all=True,
            append_images=frames[1:],
            duration=200,
            loop=0,
        )
    largest_change = max(
        (
            ImageChops.difference(left, right)
            .convert("L")
            .point([0] * 16 + [255] * 240)
            .histogram()[255]
            for left, right in itertools.pairwise(frames)
        ),
        default=0,
    )
    return {
        "pass": has_canvas and largest_change >= 400 and not errors,
        "visible_canvas": has_canvas,
        "largest_frame_change_pixels": largest_change,
        "frames": len(frames),
        "page_errors": errors,
        "chromium_version": engine_version,
        "three_sha256": THREE_SHA256,
    }


def main():
    transcript = json.loads(Path(sys.argv[1]).read_text())
    output = Path(sys.argv[2])
    source = extract_html(transcript["final_text"])
    if source is None:
        print(
            json.dumps(
                {"pass": False, "message": "No complete index.html in the response"}
            )
        )
        return
    (output / "index.html").write_text(source, encoding="utf-8")
    print(json.dumps(render(source, output)))


if __name__ == "__main__":
    main()
