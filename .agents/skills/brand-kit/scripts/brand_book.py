from __future__ import annotations

import argparse
import base64
import hashlib
import math
import re
import tempfile
from dataclasses import dataclass
from html import escape
from pathlib import Path
from string import Template
from typing import Any
from xml.etree import ElementTree

import brand_kit
from book_print import print_pdf

TEMPLATES = Path(__file__).resolve().parents[1] / "assets/brand-book"
RULES = {
    "stretch": "Do not stretch",
    "compress": "Do not compress",
    "skew": "Do not change the slant",
    "mirror": "Do not flip",
    "fade": "Keep full opacity",
    "rotate": "Do not rotate",
    "blur": "Keep edges sharp",
    "shadow": "Do not add shadows",
}
IMAGE_TYPES = {".svg": "svg+xml", ".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp"}
FONT_TYPES = {".woff2": "woff2", ".woff": "woff", ".otf": "otf", ".ttf": "ttf"}


def text(value: str) -> str:
    if not isinstance(value, str):
        raise TypeError("Book copy must be plain text")
    return escape(value).replace("\n", "<br>")


def facts(rows: list[tuple[str, str]]) -> str:
    return "".join(f"<div><dt>{text(k)}</dt><dd>{text(v)}</dd></div>" for k, v in rows)


def asset(root: Path, entry: dict[str, Any], extensions: set[str]) -> tuple[str, bytes]:
    relative = entry["file"]
    if not isinstance(relative, str) or not re.fullmatch(r"assets/[a-zA-Z0-9._/-]+", relative):
        raise ValueError("Expected a kit asset path")
    source = brand_kit.contained_file(root, relative)
    ext = source.suffix.lower()
    if ext not in extensions or not source.is_relative_to(root / "assets"):
        raise ValueError(f"Unsupported or misplaced asset: {relative}")
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError(f"Asset hash mismatch: {relative}")
    return ext, data


def svg_size(data: bytes) -> tuple[float, float] | None:
    xml = data.decode("utf-8-sig")
    if re.search(r"<!DOCTYPE|<!ENTITY|<\?xml-stylesheet", xml, re.IGNORECASE):
        raise ValueError("Use a self-contained SVG without external declarations")
    root = ElementTree.fromstring(xml)
    if root.tag.rsplit("}", 1)[-1] != "svg":
        raise ValueError("Invalid SVG root")
    for node in root.iter():
        tag = node.tag.rsplit("}", 1)[-1].lower()
        if tag in {"script", "foreignobject", "style", "set", "a", "image", "iframe"} or tag.startswith(
            "animate"
        ):
            raise ValueError("Use a static SVG with presentation attributes")
        for key, value in node.attrib.items():
            attr = key.rsplit("}", 1)[-1].lower()
            if (
                attr.startswith("on")
                or attr == "base"
                or (attr in {"href", "src"} and not value.startswith("#"))
                or re.search(r"url\(\s*[^#]|@import|\\", value, re.IGNORECASE)
            ):
                raise ValueError("Use a static SVG without links or active content")
    if "viewBox" not in root.attrib:
        return None
    _, _, w, h = map(float, re.split(r"[,\s]+", root.attrib["viewBox"].strip()))
    if not all(math.isfinite(n) and n > 0 for n in (w, h)):
        raise ValueError("Invalid SVG viewBox")
    return w, h


def store_image(
    root: Path, output: Path, entry: dict[str, Any], stem: str
) -> tuple[str, tuple[float, float] | None]:
    ext, data = asset(root, entry, set(IMAGE_TYPES))
    size = svg_size(data) if ext == ".svg" else None
    filename = f"assets/{stem}{ext}"
    (output / filename).write_bytes(data)
    return filename, size


def font_css(root: Path, fonts: list[dict[str, Any]]) -> str:
    rules = []
    for font in fonts:
        if not font["file"] or font["role"] not in {"headline", "body"}:
            continue
        ext, data = asset(root, font, set(FONT_TYPES))
        url = f"data:font/{FONT_TYPES[ext]};base64,{base64.b64encode(data).decode()}"
        role = font["role"]
        weight = font.get("weight") or 400
        var = "head" if role == "headline" else "body"
        rules.append(
            f'@font-face {{font-family: Book{role}; src: url("{url}"); font-weight: {weight};}}\n'
            f":root {{ --{role}: Book{role}; --sample-{var}: Book{role}; --{var}-weight: {weight}; }}"
        )
    return "\n".join(rules)


def portable_html(output: Path, html: str, css: str) -> str:
    images = {}
    notices = []
    for path in sorted((output / "assets").iterdir()):
        if path.suffix == ".txt":
            notices.append(f"<pre>{escape(path.read_text(encoding='utf-8'))}</pre>")
            continue
        mime = IMAGE_TYPES[path.suffix]
        payload = base64.b64encode(path.read_bytes()).decode("ascii")
        images[f"assets/{path.name}"] = f"data:image/{mime};base64,{payload}"

    html = re.sub(r'src="([^"]+)"', lambda m: f'src="{images[m[1]]}"', html)
    if notices:
        licenses = '<template id="font-notices">' + "".join(notices) + "</template>"
        html = html.replace("</body>", licenses + "\n</body>")
    return html.replace('<link rel="stylesheet" href="book.css">', f"<style>\n{css}\n</style>")


def rgb(color: str) -> tuple[int, ...]:
    return tuple(bytes.fromhex(color[1:]))


def luminance(color: str) -> float:
    def linear(channel: float) -> float:
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4

    return sum(linear(c / 255) * factor for c, factor in zip(rgb(color), (0.2126, 0.7152, 0.0722)))


def contrast(color: str) -> tuple[str, float]:
    light = luminance(color) + 0.05
    return ("#000", light / 0.05) if light / 0.05 >= 1.05 / light else ("#fff", 1.05 / light)


def surface(color: str) -> str:
    return f"--bg:{color};--ink:{contrast(color)[0]}"


@dataclass
class Logo:
    data: dict[str, Any]
    label: str
    usage: str
    path: str
    size: tuple[float, float] | None
    brand_colors: list[str]

    @property
    def image(self) -> str:
        return f'<img src="{self.path}" alt="{text(self.label)}">'

    def allows(self, color: str) -> bool:
        kinds = self.data.get("allowed_backgrounds", [])
        if "brand-color" in kinds and color.upper() in self.brand_colors:
            return True
        return ("light" if contrast(color)[0] == "#000" else "dark") in kinds

    def backing(self, preferred: str) -> str:
        if not self.data.get("allowed_backgrounds"):
            return "#FFFFFF"
        for color in (preferred, "#FFFFFF", "#000000", *self.brand_colors):
            if self.allows(color):
                return color
        raise ValueError(f"No permitted solid background for {self.label}. Supply compatible artwork.")

    def diagram(self, spacing: float | None = None) -> str:
        if not self.size:
            return f'<div class="plain">{self.image}</div>'
        w, h = self.size
        aspect = w / h
        if spacing is None:
            return (
                f'<div class="measure" data-width="{w:g}" data-height="{h:g}" '
                f'style="--ratio:{aspect};--limit:{aspect * 38}cqw">{self.image}</div>'
            )
        outer = (aspect + 2 * spacing) / (1 + 2 * spacing)
        return (
            f'<div class="safe" data-space="{spacing:g} × H" '
            f'style="--width:min(76%,{outer * 38}cqw);--ratio:{outer};'
            f'--v-space:{100 * spacing / (1 + 2 * spacing)}%;--inner:{100 * aspect / (aspect + 2 * spacing)}%"><span></span>{self.image}</div>'
        )


def read_notes(path: Path | None, kit: dict[str, Any]) -> dict[str, Any]:
    if not path:
        return {}
    notes = brand_kit.read_kit(path)
    if (
        not isinstance(notes, dict)
        or notes.get("brand_id") != kit["brand_id"]
        or notes.get("kit_sha256") != brand_kit.canonical_sha256(kit)
    ):
        raise ValueError("Book notes must match this brand and kit hash")
    allowed = {
        "brand_id",
        "kit_sha256",
        "edition",
        "intro",
        "principles",
        "logos",
        "symbol",
        "grid",
        "letters",
        "lockups",
        "type",
        "sample",
        "sentence",
        "misuse",
        "signoff",
        "font_notices",
        "applications",
    }
    if set(notes) - allowed:
        raise ValueError("Unrecognized book notes field")
    for field in ("edition", "intro", "principles", "sample", "sentence", "signoff"):
        if field in notes and not isinstance(notes[field], str):
            raise TypeError(f"{field} must be plain text")
    notices = notes.get("font_notices", [])
    if not isinstance(notices, list) or any(not isinstance(item, dict) for item in notices):
        raise TypeError("Expected a list of font notices")
    examples = notes.get("applications", [])
    if not isinstance(examples, list):
        raise TypeError("Expected a list of applications")
    for example in examples:
        if (
            not isinstance(example, dict)
            or set(example) - {"title", "description", "drawing", "facts"}
            or not isinstance(example.get("title"), str)
            or not example["title"].strip()
            or not isinstance(example.get("drawing"), dict)
            or not isinstance(example.get("facts", {}), dict)
            or not isinstance(example.get("description", ""), str)
        ):
            raise ValueError("Each application needs a title and a verified illustration")
    for key in ("symbol", "grid", "letters", "lockups", "type"):
        block = notes.get(key, {})
        if not isinstance(block, dict) or not isinstance(block.get("facts", {}), dict):
            raise TypeError(f"Invalid notes for {key}")
        fields = {"description", "facts"}
        if key in {"symbol", "grid", "letters"}:
            fields.add("drawing")
        if set(block) - fields or not isinstance(block.get("description", ""), str):
            raise ValueError(f"Check the notes fields for {key}")
    labels = notes.get("logos")
    if "logos" in notes and (
        not isinstance(labels, list)
        or len(labels) != len(kit["logos"])
        or any(not isinstance(note, dict) or set(note) - {"label", "usage"} for note in labels)
    ):
        raise ValueError("Supply one label and usage record per kit logo")
    rules = notes.get("misuse", [])
    if not isinstance(rules, list) or any(k not in RULES for k in rules) or len(set(rules)) != len(rules):
        raise ValueError("Use each registered misuse example at most once")
    return notes


def compose(kit: dict[str, Any], root: Path, output: Path, notes: dict[str, Any], embed: bool) -> int:
    templates = {
        k: Template(v)
        for k, v in re.findall(
            r'<template id="(\w+)">\s*(.*?)\s*</template>',
            (TEMPLATES / "pages.html").read_text(),
            re.DOTALL,
        )
    }
    name = text(kit["name"])
    (output / "assets").mkdir()
    palette = kit["palette"]
    brand_colors = [
        c["hex"].upper() for c in palette if c["role"] in {"primary", "secondary", "accent"}
    ]
    logos = []
    labels = notes.get("logos", [{} for _ in kit["logos"]])
    for i, (entry, note) in enumerate(zip(kit["logos"], labels)):
        label = note.get("label", entry["role"].capitalize())
        usage = note.get("usage", "")
        path, dimensions = store_image(root, output, entry, f"logo-{i + 1}")
        logo = Logo(entry, label, usage, path, dimensions, brand_colors)
        logos.append(logo)
    roles = {logo.data["role"]: logo for logo in reversed(logos)}
    primary = roles.get("primary", logos[0])
    symbol, word = roles.get("mark"), roles.get("wordmark")
    paper = next((c["hex"] for c in palette if c["role"] == "background"), "#FFFFFF")
    colors = brand_colors or [paper]
    first, second, third, fourth = [colors[i % len(colors)] for i in range(4)]
    pages: list[tuple[str, str, str, str]] = []

    def add(layout: str, title: str, bg: str, **values: str) -> None:
        pages.append((layout, title, bg, templates[layout].substitute(values)))

    def tile(logo: Logo, bg: str, label: str, subtitle: str = "") -> str:
        return templates["tile"].substitute(
            surface=surface(logo.backing(bg)),
            title=text(label),
            subtitle=text(subtitle),
            drawing=logo.image,
        )

    def tiles(layout: str, title: str, items: list[str], capacity: int = 6) -> None:
        for i in range(0, len(items), capacity):
            group = items[i : i + capacity]
            columns = len(group) if len(group) <= capacity // 2 else math.ceil(len(group) / 2)
            add(layout, title, primary.backing(paper), tiles="".join(group), columns=str(columns))

    separate = bool(symbol and word and symbol.allows(first) and word.allows(first))
    add(
        "cover",
        "Brand guide",
        first if separate else primary.backing(first),
        edition=text(notes.get("edition", "")),
        symbol=symbol.image if symbol and separate else "",
        wordmark=word.image if word and separate else primary.image,
    )
    add(
        "contents",
        "Contents",
        third,
        principles=text(notes.get("principles", "Brand\nguide.")),
        intro=text(notes.get("intro", kit["name"])),
        links="<!--navigation-->",
    )
    captions = "".join(
        f'<article class="check"><h3>{text(lg.label)}</h3><p>{text(lg.usage)}</p></article>'
        for lg in (symbol, word, primary)
        if lg
    )
    add("identity", "Logo", primary.backing(second), primary=primary.image, captions=captions)
    if len(logos) > 1:
        options = [paper, first, third, second, fourth, "#000000"]
        tiles(
            "variants",
            "Logo variants",
            [tile(lg, options[i % 6], lg.label, lg.usage) for i, lg in enumerate(logos)],
        )

    def study(layout: str, title: str, key: str, logo: Logo, bg: str) -> None:
        block = notes.get(key, {})
        if not block and not logo.size:
            return
        rows = list(block.get("facts", {}).items())
        if not rows and logo.size:
            w, h = logo.size
            rows = [("Width", f"{w:g} units"), ("Height", f"{h:g} units"), ("Ratio", f"{w / h:.3g} to 1")]
        drawing = logo.diagram()
        if "drawing" in block:
            file, _ = store_image(root, output, block["drawing"], key)
            drawing = f'<img class="drawing" src="{file}" alt="{title}">'
        add(
            layout,
            title,
            bg,
            board=surface(logo.backing(paper)),
            drawing=drawing,
            title_text=text(title),
            description=text(
                block.get("description", "The grid follows the bounds of the supplied artwork.")
            ),
            facts=facts(rows),
        )

    if symbol and notes.get("symbol"):
        study("construction", "Icon construction", "symbol", symbol, first)
    study("grid", "Icon on the grid" if symbol else "Logo grid", "grid", symbol or primary, second)
    if word:
        study("letters", "Wordmark", "letters", word, third)
    if len(logos) > 1:
        block = notes.get("lockups", {})
        used = [primary, *[lg for lg in logos if lg != primary][:2]]
        panels = "".join(tile(lg, color, lg.label) for lg, color in zip(used, (paper, first, second)))
        add(
            "lockups",
            "Lockups",
            fourth,
            tiles=panels,
            facts=facts(list(block.get("facts", {}).items())),
            description=text(block.get("description", "Use the supplied artwork for each arrangement.")),
        )

    for i in range(0, len(palette), 6):
        group = palette[i : i + 6]
        swatches = []
        for color in group:
            value = color["hex"]
            ink, score = contrast(value)
            title = color["name"].replace("-", " ").title()
            size = 130 / len(group) / max(6, len(title))
            swatches.append(
                templates["swatch"].substitute(
                    title=text(title),
                    hex=value.upper(),
                    role=text(color["role"].capitalize()),
                    surface=f"{surface(value)};--size:{size:.2f}cqw",
                    rgb=" ".join(map(str, rgb(value))),
                    contrast=f"{'Black' if ink == '#000' else 'White'} on {text(title)} · {score:.1f}:1",
                )
            )
        add("palette", "Color", paper, ink=contrast(group[0]["hex"])[0], swatches="".join(swatches))

    fonts = kit["typography"]
    if fonts:
        block = notes.get("type", {})
        rows = [
            (f["role"].capitalize(), f["family"] + (f" · {f['weight']}" if f.get("weight") else ""))
            for f in fonts
        ]
        rows.extend(block.get("facts", {}).items())
        missing = {"headline", "body"} - {f["role"] for f in fonts if f["file"] and embed}
        description = block.get("description", "")
        if missing:
            description += "\nThe specimen uses a system font for " + " and ".join(sorted(missing)) + "."
        add(
            "type",
            "Typefaces",
            fourth,
            paper=surface(paper),
            facts=facts(rows),
            name=name,
            description=text(description.strip()),
            sample=text(notes.get("sample", kit["name"])),
            sentence=text(
                notes.get("sentence", "ABCDEFGHIJKLMNOPQRSTUVWXYZ\nabcdefghijklmnopqrstuvwxyz 0123456789")
            ),
        )
    for i, example in enumerate(notes.get("applications", []), 1):
        path, _ = store_image(root, output, example["drawing"], f"application-{i}")
        add(
            "application",
            example["title"],
            paper,
            title_text=text(example["title"]),
            description=text(example.get("description", "")),
            facts=facts(list(example.get("facts", {}).items())),
            drawing=path,
        )
    ratio = primary.data.get("clear_space_ratio")
    sizes = [lg for lg in logos if lg.data.get("min_height_px")]
    if ratio is not None or sizes:
        description = "The primary logo has no specified clear space."
        if ratio is not None:
            amount = "half its height" if ratio == 0.5 else f"{ratio:g} times its height"
            description = (
                f"Give the primary logo {amount} of clear space on every side. "
                "Keep type, edges and other marks outside that area."
            )
        rows_html = "".join(
            f'<div><dt style="--sample:{lg.backing(paper)}">{lg.image}{text(lg.label)}</dt><dd>{lg.data["min_height_px"]} px</dd></div>'
            for lg in sizes
        )
        drawing = (
            primary.diagram(ratio) if ratio is not None else f'<div class="plain">{primary.image}</div>'
        )
        add(
            "space",
            "Clear space",
            primary.backing(first),
            paper=surface(paper),
            drawing=drawing,
            description=text(description),
            facts=rows_html or "<div>Unspecified</div>",
        )
    backgrounds = []
    for color in palette:
        bg = color["hex"]
        options_logos = [lg for lg in logos if lg.allows(bg)]
        if options_logos:
            choice = roles.get("inverse") if contrast(bg)[0] == "#fff" else primary
            use = choice if choice in options_logos else options_logos[0]
            backgrounds.append(tile(use, bg, f"{use.label} on {color['name'].replace('-', ' ')}"))
    if backgrounds:
        tiles("backgrounds", "Backgrounds", backgrounds)
    if notes.get("misuse"):
        tiles(
            "misuse",
            "Incorrect use",
            [
                templates["mistake"].substitute(primary=primary.image, effect=k, rule=RULES[k])
                for k in notes["misuse"]
            ],
            8,
        )
    final = symbol or primary
    add(
        "closing",
        "Closing",
        final.backing(fourth),
        symbol=final.image,
        signoff=text(notes.get("signoff", "Fin.")),
    )

    groups = [
        ("identity variants", "Logo"),
        ("construction grid letters lockups", "Construction"),
        ("palette type", "Color and type"),
        ("application", "Applications"),
        ("space backgrounds misuse", "Usage"),
    ]
    links = []
    for layouts, title in groups:
        for i, (layout, _, _, _) in enumerate(pages, 1):
            if layout in layouts.split():
                links.append(f'<a href="#p{i}"><b>{i:02}</b>{title}</a>')
                break
    status = "<small>DRAFT</small>" if kit["status"] == "draft" else "<small></small>"
    rendered = []
    for i, (layout, title, bg, content) in enumerate(pages, 1):
        rendered.append(
            templates["page"].substitute(
                layout=layout,
                surface=surface(bg),
                label=text(title),
                content=content.replace("<!--navigation-->", "".join(links)),
                anchor=f"p{i}",
                status=status,
                number=f'<a href="#p2">Contents · {i:02}</a>' if i > 2 else ("02" if i == 2 else ""),
            )
        )
    html = Template((TEMPLATES / "book.html").read_text()).substitute(name=name, pages="\n".join(rendered))
    css = (TEMPLATES / "book.css").read_text()
    if embed:
        css += font_css(root, fonts)
        for i, notice in enumerate(notes.get("font_notices", []), 1):
            _, data = asset(root, notice, {".txt"})
            (output / f"assets/font-notice-{i}.txt").write_bytes(data)
    (output / "index.html").write_text(html, encoding="utf-8")
    (output / "book.css").write_text(css, encoding="utf-8")
    (output / "brand-book.html").write_text(portable_html(output, html, css), encoding="utf-8")
    return len(pages)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export editable HTML/CSS, standalone brand-book.html and a matching PDF"
    )
    parser.add_argument("kit", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="New directory for the book")
    parser.add_argument("--notes", type=Path, help="Kit-bound editorial notes and drawings")
    parser.add_argument("--expect", help="Expected campaign kit SHA-256")
    parser.add_argument("--allow-draft", action="store_true")
    parser.add_argument("--html-only", action="store_true", help="Write both HTML versions and skip PDF printing")
    parser.add_argument(
        "--include-fonts", action="store_true", help="Embed licensed headline and body font files"
    )
    parser.add_argument("--browser", type=Path)
    args = parser.parse_args()
    try:
        kit, findings = brand_kit.validated(args.kit)
        if kit is None:
            raise ValueError(", ".join(f"{f.path} ({f.rule_id})" for f in brand_kit.blocking(findings)))
        if kit["status"] != "approved" and not args.allow_draft:
            raise ValueError("Draft kit requires --allow-draft for internal review")
        digest = brand_kit.canonical_sha256(kit)
        if args.expect is not None and args.expect != digest:
            raise ValueError("Kit no longer matches the requested pin")
        if not kit["logos"] or not kit["palette"] or not kit["name"]:
            raise ValueError("Supply the brand name, at least one logo and a color")
        notes = read_notes(args.notes, kit)
        out = args.out.absolute()
        if out.exists() or out.is_symlink():
            raise ValueError("Choose a new output directory")
        out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=out.parent, prefix=".book-") as tmp:
            stage = Path(tmp)
            count = compose(kit, args.kit.resolve().parent, stage, notes, args.include_fonts)
            if not args.html_only:
                print_pdf(stage, count, args.browser)
            stage.rename(out)
        brand_kit.emit({"ok": True, "pages": count, "directory": str(out), "kit_sha256": digest})
        return 0
    except (
        ValueError,
        TypeError,
        KeyError,
        OSError,
        ElementTree.ParseError,
        brand_kit.BrandKitError,
    ) as exc:
        brand_kit.emit({"ok": False, "error": str(exc)})
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
