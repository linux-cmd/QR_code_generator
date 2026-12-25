# QR Code Generator

Turn a link or text into a scannable QR code and download it as a PNG. The generator runs entirely in the browser. No account, network dependency during generation, or upload is required.

**[Open the GitHub Pages demo](https://linux-cmd.github.io/QR_code_generator/)**

1. Enter a URL or plain text.
2. Select **Generate QR code**.
3. Scan the preview or select **Download PNG**.

Input is limited to 1,200 UTF-8 bytes. Shorter inputs produce simpler codes that are easier to scan at small sizes.

## Run locally

From the repository root, start a static server:

```sh
python -m http.server 8000
```

Open http://localhost:8000/. No JavaScript build step is required.

## Smoke test

With Python's `playwright`, `opencv-python`, and `numpy` installed, run `python -m playwright install chromium`, then `python tests/smoke.py`. The test launches a loopback server, exercises the real page in Chromium, and decodes downloaded PNGs to verify the contents.

## Attribution

Created by Abhijay Panwar. Project code is [MIT licensed](LICENSE).

The local encoder is compiled from Nayuki's [QR Code generator v1.8.0 TypeScript source](https://github.com/nayuki/QR-Code-generator/blob/v1.8.0/typescript-javascript/qrcodegen.ts). Its MIT notice is included in [vendor/qrcodegen.js](vendor/qrcodegen.js). It is served locally rather than loaded from a CDN. To reproduce the vendored file, compile the tagged upstream `qrcodegen.ts` with TypeScript 7.0.2: `tsc qrcodegen.ts --target ES2018 --module es2015 --outDir vendor --strict`.
