import re
from langchain_community.document_loaders import PyPDFLoader

# -------------------------
# LOAD PDF
# -------------------------

loader = PyPDFLoader("data/it_act_2000_updated.pdf")
pages = loader.load()

text = "\n".join(page.page_content for page in pages)

# -------------------------
# CLEAN TEXT
# -------------------------

clean_lines = []

for line in text.split("\n"):

    line = line.strip()

    if not line:
        continue

    # Remove page numbers
    if re.fullmatch(r"\d+", line):
        continue

    # Remove amendment notes / footnotes
    if any(x in line for x in [
        "Subs. by",
        "Ins. by",
        "Omitted by",
        "w.e.f.",
        "vide notification",
        "Gazette of India",
        "Extraordinary"
    ]):
        continue

    clean_lines.append(line)

text = "\n".join(clean_lines)

# -------------------------
# START FROM ACT BODY
# -------------------------

start = text.find(
    "1. Short title, extent, commencement and application"
)

if start != -1:
    text = text[start:]

# -------------------------
# FIX REFERENCES LIKE:
# 2[69.
# 1[43A.
# -------------------------

text = re.sub(
    r"\d+\[(\d+[A-Z]?\.)",
    r"\1",
    text
)

# -------------------------
# EXTRACT SECTIONS
# -------------------------

sections = {}

matches = list(
    re.finditer(
        r"(?m)^(\d+[A-Z]?)\.\s",
        text
    )
)

for i in range(len(matches)):

    section_no = matches[i].group(1)

    start_pos = matches[i].start()

    if i < len(matches) - 1:
        end_pos = matches[i + 1].start()
    else:
        end_pos = len(text)

    section_text = text[start_pos:end_pos].strip()

    if len(section_text) < 100:
        continue

    if section_no not in sections:
        sections[section_no] = section_text

# -------------------------
# SAVE CLEAN TXT
# -------------------------

with open(
    "it_act_clean.txt",
    "w",
    encoding="utf-8"
) as f:

    for sec_no, sec_text in sections.items():

        f.write("\n")
        f.write("=" * 80)
        f.write("\n")

        f.write(f"SECTION {sec_no}\n\n")

        f.write(sec_text)
        f.write("\n\n")

print("Sections Extracted:", len(sections))
print("Saved as: it_act_clean.txt")