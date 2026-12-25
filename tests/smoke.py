"""Browser smoke test. No app dependencies or external web requests."""

import os
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import cv2
import numpy as np
from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parent.parent


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def main():
    handler = partial(QuietHandler, directory=str(ROOT))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = f"http://127.0.0.1:{server.server_port}"
        external = []
        errors = []
        try:
            with sync_playwright() as playwright, tempfile.TemporaryDirectory() as tmp:
                browser = playwright.chromium.launch(
                    executable_path=os.environ.get("QR_TEST_CHROMIUM"),
                )
                page = browser.new_page(viewport={"width": 320, "height": 640})
                page.on("pageerror", lambda error: errors.append(str(error)))

                def local_only(route):
                    if route.request.url.startswith(origin + "/"):
                        route.continue_()
                    else:
                        external.append(route.request.url)
                        route.abort()

                page.route("**/*", local_only)
                page.goto(origin + "/")
                title = page.get_by_role("heading", name="QR Code Generator")
                expect(title).to_be_visible()
                assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
                text = page.get_by_label("Link or text")
                generate = page.get_by_role("button", name="Generate QR code")
                expect(generate).to_be_enabled()
                generate.click()
                expect(page.get_by_role("alert")).to_have_text("Enter a link or some text first.")
                expect(text).to_be_focused()

                for i, payload in enumerate(("https://example.com/path?test=1", "Hello, world!\nLine two.", "Caf\u00e9 \u2713")):
                    text.fill(payload)
                    expect(page.locator("#qr-result")).to_be_hidden()
                    generate.click()
                    expect(page.get_by_role("status")).to_have_text("QR code ready to scan or download.")
                    with page.expect_download() as downloaded:
                        page.get_by_role("button", name="Download PNG").click()
                    path = Path(tmp) / f"sample-{i}.png"
                    downloaded.value.save_as(path)
                    image = cv2.imdecode(np.frombuffer(path.read_bytes(), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
                    assert image is not None, "Invalid PNG"
                    assert np.all(image[0, :] == 255) and np.all(image[:, 0] == 255)
                    decoded, _, _ = cv2.QRCodeDetector().detectAndDecode(image)
                    assert decoded == payload, (decoded, payload)
                    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")

                page.set_viewport_size({"width": 1440, "height": 900})
                text.fill("a" * 1200)
                generate.click()
                expect(page.get_by_role("status")).to_have_text("QR code ready to scan or download.")
                assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
                text.fill("\u00e9" * 601)
                generate.click()
                expect(page.get_by_role("alert")).to_contain_text("1,200 UTF-8 bytes")
                expect(page.get_by_role("button", name="Download PNG")).to_be_hidden()
                assert not errors, errors
                page.route("**/vendor/qrcodegen.js", lambda route: route.abort())
                page.reload()
                expect(title).to_be_visible()
                expect(page.get_by_role("status")).to_contain_text("did not load")
                expect(generate).to_be_disabled()
                assert not external, external
                browser.close()
        finally:
            server.shutdown()
            thread.join()
    print("Passed: mobile layout, empty/oversized input, URL/text/Unicode PNG decoding, local-only requests, and encoder failure state.")


if __name__ == "__main__":
    main()
