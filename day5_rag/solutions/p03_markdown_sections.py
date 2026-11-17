"""P03 - Structure-Aware Markdown Chunking  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Chunk a Markdown document along its headings, keep the heading path as
context, and split sections that are too long.

    split_markdown(text, source, max_words=120) -> list[Chunk]

Chunk(id, text, metadata). Rules:

Headings
  - A heading is a line starting with 1 to 3 "#" followed by a space:
    "# Title", "## Section", "### Subsection".
  - Track the heading PATH. "## Damaged items" under "# Returns" gives the
    path ["Returns", "Damaged items"]. A new heading replaces the heading at
    its level and drops any deeper ones (a new "##" ends the previous "###").
  - Text before the first heading has the path [].

Bodies
  - The body of a heading is the text until the next heading. Paragraphs
    are separated by blank lines; inside a paragraph, collapse all
    whitespace to single spaces. Ignore empty paragraphs.
  - A heading with no body produces no chunk.
  - If a body has more than max_words words, split it into parts at
    paragraph boundaries: add paragraphs to the current part while the part
    stays within max_words, otherwise start a new part. A single paragraph
    longer than max_words becomes a part on its own (never cut paragraphs).
  - Paragraphs inside a part are joined with a single space.

Each part becomes one Chunk:
  - id: f"{source}#{n}", n counting from 0 across the whole document
  - text: "Returns > Damaged items: <part>" (the path joined with " > ",
    then ": "), or just the part when the path is empty
  - metadata: {"source": source, "section": "Returns > Damaged items",
    "part": <0-based part number within that section>}

Concepts: line-by-line parsing, state (the heading path), greedy packing.

Run the tests:
    uv run pytest day5_rag/solutions/p03_markdown_sections.py
"""

import re
from dataclasses import dataclass

HEADING = re.compile(r"^(#{1,3}) (.+)$")


@dataclass
class Chunk:
    id: str
    text: str
    metadata: dict


def _paragraphs(lines: list[str]) -> list[str]:
    blocks = re.split(r"\n\s*\n", "\n".join(lines))
    return [" ".join(block.split()) for block in blocks if block.strip()]


def _pack(paragraphs: list[str], max_words: int) -> list[str]:
    parts: list[list[str]] = []
    count = 0
    for para in paragraphs:
        words = len(para.split())
        if parts and count + words <= max_words:
            parts[-1].append(para)
            count += words
        else:
            parts.append([para])
            count = words
    return [" ".join(part) for part in parts]


def split_markdown(text: str, source: str, max_words: int = 120) -> list[Chunk]:
    sections: list[tuple[list[str], list[str]]] = [([], [])]  # (path, body lines)
    path: list[str] = []
    for line in text.splitlines():
        match = HEADING.match(line)
        if match:
            level = len(match.group(1))
            path = path[: level - 1] + [match.group(2).strip()]
            sections.append((path, []))
        else:
            sections[-1][1].append(line)

    chunks: list[Chunk] = []
    for section_path, lines in sections:
        label = " > ".join(section_path)
        for part_no, part in enumerate(_pack(_paragraphs(lines), max_words)):
            chunks.append(
                Chunk(
                    id=f"{source}#{len(chunks)}",
                    text=f"{label}: {part}" if label else part,
                    metadata={"source": source, "section": label, "part": part_no},
                )
            )
    return chunks


# --- Tests: don't edit below this line ---------------------------------------

DOC = """Welcome to the help centre.

# Returns

## Return window
You can return items
within 30 days.

Items must be unused.

## Damaged items
### Photos
Send a photo within 7 days.

# Shipping
## Empty section
## Tracking
Every order has a tracking link.
"""


def test_paths_and_ids():
    chunks = split_markdown(DOC, "help.md")
    assert [c.id for c in chunks] == [
        "help.md#0",
        "help.md#1",
        "help.md#2",
        "help.md#3",
    ]
    assert [c.metadata["section"] for c in chunks] == [
        "",
        "Returns > Return window",
        "Returns > Damaged items > Photos",
        "Shipping > Tracking",
    ]


def test_text_has_path_and_collapsed_paragraphs():
    chunks = split_markdown(DOC, "help.md")
    assert chunks[0].text == "Welcome to the help centre."
    assert chunks[1].text == (
        "Returns > Return window: You can return items within 30 days. "
        "Items must be unused."
    )
    assert chunks[3].text == "Shipping > Tracking: Every order has a tracking link."


def test_metadata():
    chunk = split_markdown(DOC, "help.md")[2]
    assert chunk.metadata == {
        "source": "help.md",
        "section": "Returns > Damaged items > Photos",
        "part": 0,
    }


def test_new_heading_drops_deeper_levels():
    text = "# A\n## B\n### C\nc text\n## D\nd text\n"
    chunks = split_markdown(text, "x.md")
    assert [c.metadata["section"] for c in chunks] == ["A > B > C", "A > D"]


def test_four_hashes_is_not_a_heading():
    chunks = split_markdown("# A\n#### not a heading\n", "x.md")
    assert [c.text for c in chunks] == ["A: #### not a heading"]


def test_long_section_split_at_paragraphs():
    paras = ["one two three", "four five", "six seven eight nine", "ten"]
    text = "## Long\n" + "\n\n".join(paras)
    chunks = split_markdown(text, "x.md", max_words=5)
    assert [c.text for c in chunks] == [
        "Long: one two three four five",
        "Long: six seven eight nine ten",
    ]
    assert [c.metadata["part"] for c in chunks] == [0, 1]


def test_oversized_paragraph_is_kept_whole():
    text = "## S\nshort\n\n" + " ".join(["w"] * 10) + "\n\nend"
    chunks = split_markdown(text, "x.md", max_words=4)
    assert [len(c.text.split()) - 1 for c in chunks] == [1, 10, 1]


def test_empty_document():
    assert split_markdown("", "x.md") == []
    assert split_markdown("# Only a title\n\n", "x.md") == []
