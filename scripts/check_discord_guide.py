"""Check guide navigation and README text in the HTML, PDF and Word downloads."""
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from xml.etree import ElementTree
from zipfile import ZipFile

from bs4 import BeautifulSoup
import markdown


GUIDE = Path("discord-team-access-flow")
PREFIX = "Pick-Your-AI-Discord-Team-Access-Flow"
WALKTHROUGH = "team-access-flow.html"
# The original downloads omit this introduction and shorten the command rename
# note. Only those exact blocks are exempt, so edits to them still get checked.
LEGACY_INTRO = {
    "Illustrated walkthrough",
    "The detailed walkthrough covers joining the organization, requesting repository access through a team, following multiple channels, and how approvals work. Open the HTML file on GitHub, choose Download raw file, then open the downloaded page in your browser.",
    "During the command rename, Discord may still show /leave. It opens the same picker as /leave-team.",
}


def normalized(text):
    # PDF line wrapping, curly quotes and ligatures vary between renderers.
    text = unicodedata.normalize("NFKC", text).translate(str.maketrans("‘’“”", "''\"\""))
    return re.sub(r"\s+", "", text.replace("\u00ad", ""))


def parse_html(text):
    return BeautifulSoup(text, "html.parser")


def checked_blocks(source):
    legacy = {normalized(text) for text in LEGACY_INTRO}
    for block in source.select("h1,h2,h3,h4,h5,h6,p,li,tr"):
        if block.name == "p" and block.find_parent("li"):
            continue
        if block.name == "li" and block.find(["ol", "ul"]):
            # The child list items are checked independently.
            block = parse_html(str(block))
            for child in block.select("ol,ul"):
                child.decompose()
        text = block.get_text(" ", strip=True)
        if block.name == "h1":
            text = text.removeprefix("Pick Your AI — ")
        if text and not text.startswith("Download:") and normalized(text) not in legacy:
            yield text


def check(guide=GUIDE):
    source = parse_html(
        markdown.markdown((guide / "README.md").read_text(encoding="utf-8"), extensions=["tables", "fenced_code"])
    )
    names = [f"{PREFIX}.{extension}" for extension in ("html", "pdf", "docx")]
    linked = {link.get("href") for link in source.select("a[href]")}
    errors = [f"README is missing a link to {name}" for name in [*names, WALKTHROUGH] if name not in linked]

    walkthrough = parse_html((guide / WALKTHROUGH).read_text(encoding="utf-8"))
    ids = {node["id"] for node in walkthrough.select("[id]")}
    sections = walkthrough.select("nav a")
    if not sections or not walkthrough.h1:
        errors.append("Walkthrough needs a title and section navigation")
    for link in sections:
        href = link.get("href", "")
        if not isinstance(href, str) or not href.startswith("#") or not href[1:].strip():
            errors.append(f"Section link needs a fragment: {link.get_text(strip=True)}")
    navigation = [a["href"][1:] for a in walkthrough.select('a[href^="#"]') if a["href"] != "#"]
    errors.extend(f"Walkthrough link has no target: #{anchor}" for anchor in sorted(set(navigation) - ids))

    html, pdf, docx = [guide / name for name in names]
    with ZipFile(docx) as archive:
        xml = ElementTree.fromstring(archive.read("word/document.xml"))
    word_text = " ".join(node.text or "" for node in xml.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"))
    pdf_text = subprocess.check_output(["pdftotext", "-raw", str(pdf), "-"], text=True)
    formats = {html: parse_html(html.read_text(encoding="utf-8")).get_text(" "), pdf: pdf_text, docx: word_text}
    blocks = list(checked_blocks(source))
    for path, content in formats.items():
        actual = normalized(content)
        for expected in blocks:
            if normalized(expected) not in actual:
                errors.append(f"{path.name} missing README text: {expected[:180]}")
    return errors


if __name__ == "__main__":
    errors = check()
    for error in errors:
        print(error, file=sys.stderr)
    sys.exit(bool(errors))
