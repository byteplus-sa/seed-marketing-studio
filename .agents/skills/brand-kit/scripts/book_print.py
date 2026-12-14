from __future__ import annotations

import os
import re
import secrets
import shutil
import subprocess
import tempfile
from contextlib import ExitStack
from pathlib import Path

_CHECK = """
window.addEventListener("load", async () => {
  const errors = [];
  const pages = [...document.querySelectorAll(".page")];
  for (const link of document.querySelectorAll("a")) {
    const href = link.getAttribute("href");
    if (!href?.startsWith("#") || !document.getElementById(href.slice(1))?.matches(".page"))
      errors.push("invalid page link");
  }
  if ([...document.querySelectorAll('link[rel="stylesheet"]')].some(link => !link.sheet))
    errors.push("stylesheet unavailable");
  await Promise.allSettled([...document.fonts].map(font => font.load()));
  await document.fonts.ready;
  if ([...document.fonts].some(font => font.status !== "loaded"))
    errors.push("font unavailable");
  pages.forEach((page, index) => {
    const rect = page.getBoundingClientRect();
    if ([...page.querySelectorAll("img")].some(img => !img.complete || !img.naturalWidth))
      errors.push("image unavailable on page " + (index + 1));
    for (const box of page.querySelectorAll(".check")) {
      const r = box.getBoundingClientRect();
      if (box.scrollWidth > box.clientWidth + 1 || box.scrollHeight > box.clientHeight + 1 ||
          r.left < rect.left - 1 || r.top < rect.top - 1 ||
          r.right > rect.right + 1 || r.bottom > rect.bottom + 1)
        errors.push("overflow on page " + (index + 1));
    }
  });
  document.body.dataset.printCheck = pages.length + "|" + [...new Set(errors)].join(", ");
});
"""


def _browser(explicit: Path | None) -> Path:
    if explicit is not None:
        return explicit.expanduser().resolve(strict=True)
    for name in ("google-chrome", "chromium", "chromium-browser", "msedge"):
        if found := shutil.which(name):
            return Path(found).resolve()
    candidates = [
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
        Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
    ]
    for key in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        if root := os.environ.get(key):
            candidates.extend(
                Path(root) / name
                for name in (
                    "Google/Chrome/Application/chrome.exe",
                    "Microsoft/Edge/Application/msedge.exe",
                )
            )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise ValueError(
        "Install Chrome or Chromium, or specify its executable with --browser"
    )


def _run(browser: Path, work: Path, document: Path, *flags: str) -> bytes:
    args = [
        str(browser),
        "--headless",
        f"--user-data-dir={work / 'profile'}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-background-networking",
        "--disable-component-update",
        "--disable-sync",
        "--disable-extensions",
        "--host-resolver-rules=MAP * ~NOTFOUND",
        "--force-color-profile=srgb",
        "--window-size=1920,1080",
        "--hide-scrollbars",
        "--virtual-time-budget=5000",
        *flags,
        document.as_uri(),
    ]
    try:
        return subprocess.run(args, check=True, capture_output=True, timeout=60).stdout
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        raise ValueError(
            f"Browser failed during {flags[0]} ({type(error).__name__})"
        ) from error


def _check_pdf(pdf: Path, pages: int) -> None:
    with pdf.open("rb") as stream:
        if stream.read(5) != b"%PDF-":
            raise ValueError("Browser did not produce a PDF")
    if not (pdfinfo := shutil.which("pdfinfo")):
        return
    try:
        info = subprocess.run(
            [pdfinfo, "-f", "1", "-l", str(pages), str(pdf)],
            check=True,
            capture_output=True,
            timeout=20,
            env={**os.environ, "LC_ALL": "C"},
        ).stdout
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        raise ValueError("Could not verify PDF geometry with pdfinfo") from error
    count = re.search(rb"^Pages:\s+(\d+)", info, re.MULTILINE)
    sizes = re.findall(rb"^Page\s+\d+ size:\s+1440 x 810 pts", info, re.MULTILINE)
    if not count or int(count[1]) != pages or len(sizes) != pages:
        raise ValueError(f"Expected {pages} PDF pages of 1440 x 810 points")


def print_pdf(directory: Path, pages: int, browser: Path | None = None) -> None:
    folder = directory.resolve(strict=True)
    source, output = folder / "index.html", folder / "brand-book.pdf"
    if output.exists() or output.is_symlink():
        raise ValueError("Refusing to overwrite brand-book.pdf")
    if source.is_symlink() or not source.is_file() or pages < 1:
        raise ValueError("Expected a local index.html and at least one brand book page")
    binary = _browser(browser)
    nonce = secrets.token_hex(16)
    html = source.read_text(encoding="utf-8").replace(
        "script-src 'none'", f"script-src 'nonce-{nonce}'", 1
    )
    html = html.replace(
        "</body>", f'<script nonce="{nonce}">{_CHECK}</script></body>', 1
    )
    with (
        tempfile.TemporaryDirectory(prefix="brand-print-") as scratch,
        ExitStack() as cleanup,
    ):
        work = Path(scratch)
        with tempfile.NamedTemporaryFile(
            dir=folder, suffix=".html", delete=False
        ) as probe:
            probe_path = Path(probe.name)
            cleanup.callback(probe_path.unlink, missing_ok=True)
            probe.write(html.encode("utf-8"))
        dom = _run(binary, work, probe_path, "--dump-dom")
        check = re.search(rb'data-print-check="(\d+)\|([^"]*)"', dom)
        if not check:
            raise ValueError("Browser could not complete the brand book layout check")
        if int(check[1]) != pages:
            raise ValueError(f"Expected {pages} pages, found {int(check[1])}")
        if check[2]:
            raise ValueError(check[2].decode("utf-8"))
        pdf = work / "output.pdf"
        _run(binary, work, source, "--no-pdf-header-footer", f"--print-to-pdf={pdf}")
        _check_pdf(pdf, pages)
        with pdf.open("rb") as rendered, output.open("xb") as target:
            shutil.copyfileobj(rendered, target)
