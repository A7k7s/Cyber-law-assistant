import re

from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
# -----------------------------------
# LOAD CLEAN TXT
# -----------------------------------

with open(
    "it_act_clean.txt",
    "r",
    encoding="utf-8"
) as f:
    text = f.read()

# -----------------------------------
# EXTRACT SECTIONS
# -----------------------------------

sections = {}

matches = list(
    re.finditer(
        r"SECTION\s+(\d+[A-Z]?)",
        text
    )
)

for i in range(len(matches)):

    section_no = matches[i].group(1)

    start_pos = matches[i].end()

    if i < len(matches) - 1:
        end_pos = matches[i + 1].start()
    else:
        end_pos = len(text)

    section_text = text[start_pos:end_pos].strip()

    if len(section_text) < 50:
        continue

    sections[section_no] = section_text

print("Sections Found:", len(sections))

# -----------------------------------
# CREATE DOCUMENTS
# -----------------------------------

docs = []

for section_no, section_text in sections.items():

    docs.append(
        Document(
            page_content=section_text,
            metadata={
                "section": section_no
            }
        )
    )

print("Documents Created:", len(docs))

# -----------------------------------
# VERIFY FEW SECTIONS
# -----------------------------------

for doc in docs[:5]:

    print("\n====================")
    print("SECTION:", doc.metadata["section"])
    print(doc.page_content[:300])

# -----------------------------------
# EMBEDDING MODEL
# -----------------------------------

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# -----------------------------------
# CREATE VECTOR DATABASE
# -----------------------------------

db = FAISS.from_documents(
    docs,
    embeddings
)

# -----------------------------------
# SAVE DATABASE
# -----------------------------------

db.save_local("vector_db")

print("\nVector database created successfully!")