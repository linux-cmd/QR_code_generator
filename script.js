"use strict";

const form = document.getElementById("qr-form");
const input = document.getElementById("input-text");
const error = document.getElementById("input-error");
const status = document.getElementById("result-status");
const result = document.getElementById("qr-result");
const canvas = document.getElementById("qr-code");
const generate = document.getElementById("generate-btn");
const download = document.getElementById("download-btn");
const maxBytes = 1200;

function clearResult() {
  result.hidden = true;
  status.textContent = "";
}

function clearError() {
  error.textContent = "";
  input.removeAttribute("aria-invalid");
}

function showInputError(message) {
  input.setAttribute("aria-invalid", "true");
  error.textContent = message;
  input.focus();
}

if (!window.qrcodegen || typeof TextEncoder !== "function") {
  status.textContent = "The QR generator did not load. Reload the page and try again.";
} else {
  generate.disabled = false;
  input.addEventListener("input", () => {
    clearError();
    clearResult();
  });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    clearError();
    clearResult();
    const value = input.value;
    if (!value.trim()) {
      showInputError("Enter a link or some text first.");
      return;
    }
    const bytes = new TextEncoder().encode(value);
    if (bytes.length > maxBytes) {
      showInputError("This text is too long. Shorten it to 1,200 UTF-8 bytes or fewer.");
      return;
    }
    try {
      const { QrCode, QrSegment } = window.qrcodegen;
      // ECI 26 tells compatible readers that non-ASCII byte data uses UTF-8.
      const segments = bytes.some((byte) => byte > 127)
        ? [QrSegment.makeEci(26), QrSegment.makeBytes(bytes)]
        : QrSegment.makeSegments(value);
      const qr = QrCode.encodeSegments(segments, QrCode.Ecc.MEDIUM);
      const quietZone = 4;
      const scale = Math.max(4, Math.ceil(384 / (qr.size + 2 * quietZone)));
      const edge = (qr.size + 2 * quietZone) * scale;
      canvas.width = canvas.height = edge;
      const context = canvas.getContext("2d");
      context.fillStyle = "#fff";
      context.fillRect(0, 0, edge, edge);
      context.fillStyle = "#000";
      for (let y = 0; y < qr.size; y++) {
        for (let x = 0; x < qr.size; x++) {
          if (qr.getModule(x, y)) {
            context.fillRect((x + quietZone) * scale, (y + quietZone) * scale, scale, scale);
          }
        }
      }
      result.hidden = false;
      status.textContent = "QR code ready to scan or download.";
    } catch {
      status.textContent = "Could not generate a QR code. Try shorter text or reload the page.";
    }
  });
  download.addEventListener("click", () => {
    if (result.hidden) return;
    const link = document.createElement("a");
    link.href = canvas.toDataURL("image/png");
    link.download = "qr-code.png";
    link.click();
  });
}

