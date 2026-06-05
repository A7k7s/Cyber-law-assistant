import os
import re
from dotenv import load_dotenv
from google import genai

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()

# ---------------- LLM ----------------
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# ---------------- EMBEDDINGS ----------------
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# ---------------- LOAD VECTOR DB ----------------
db = FAISS.load_local(
    "vector_db",
    embeddings,
    allow_dangerous_deserialization=True
)


def retrieve_documents(query):
    """
    If user asks for a specific section,
    perform exact metadata lookup.
    Otherwise use semantic search.
    """

    match = re.search(
        r"(?:section|sec)\s+(\d+[A-Za-z]?)",
        query,
        re.IGNORECASE
    )

    if match:
        section_no = match.group(1).upper()

        docs = []

        for doc_id, doc in db.docstore._dict.items():

            section = str(
                doc.metadata.get("section", "")
            ).upper()

            if section == section_no:
                docs.append((doc, 0.0))

        if docs:
            print(f"\n[Exact Section Match Found: {section_no}]")
            return docs

    return db.similarity_search_with_score(query, k=5)


def generate_answer(query, docs):

    if not docs:
        return "No relevant legal information found in the database."

    context = "\n\n".join(
        [
            f"""
========================
SECTION: {doc.metadata.get('section', 'Unknown')}

LAW TEXT:
{doc.page_content}
========================
"""
            for doc, score in docs
        ]
    )

    prompt = f"""
You are an Indian Cyber Law Assistant.

ROLE:
Provide accurate legal information using ONLY the legal context provided.

LEGAL CONTEXT:
{context}

USER QUESTION:
{query}

IMPORTANT:

* Use only the supplied legal context.
* If the answer is not supported by the context, respond exactly:
  "Not found in the legal database."
* Do not invent sections, penalties, legal interpretations, or facts.
* Do not provide legal advice.
* Maintain a professional, neutral, and objective tone.

COMMUNICATION GUIDELINES:

* Explain legal concepts in simple language suitable for non-lawyers.
* Focus on the purpose, effect, and legal consequences of a provision.
* Avoid copying statutory wording unnecessarily.
* Avoid lengthy quotations from the legal text.
* For sensitive topics, provide respectful, high-level explanations without graphic or explicit details.
* Keep responses concise and avoid repeating the same information across sections.

INTENT DETECTION:

A) Scenario / Incident Query
Examples:

* Someone hacked my Instagram account
* Someone leaked customer data
* Someone created a fake profile in my name

Format:

### 1. Simple Explanation

Explain how the retrieved provision(s) may relate to the situation.

### 2. Relevant Sections

List the applicable section(s) and briefly state their purpose.

### 3. Legal Outcome

State only the penalties, liabilities, rights, or consequences supported by the legal context.

Additional Rules:

* Do not repeat the facts of the scenario in every section.
* Do not reproduce statutory definitions.

---

B) Section Explanation Query
Examples:

* Explain Section 3
* What is Section 43A?
* Tell me about Section 69

Format:

### 1. What the Section Means

Provide a plain-language explanation of the section.

### 2. Key Provisions

Summarize the main requirements, powers, protections, or obligations.

### 3. Why it is Important

Explain the practical significance of the section.

Additional Rules:

* Focus on legal purpose and practical effect.
* Summarize technical details at a high level.
* Avoid teaching underlying technology unless specifically asked.

---

C) Punishment / Penalty Query
Examples:

* What is the punishment under Section 66C?
* Penalty for identity theft?
* Punishment for cyber terrorism?

Format:

### 1. Offence

### 2. Punishment / Penalty

### 3. Additional Notes

Additional Rules:

* State only penalties supported by the legal context.
* Do not invent fines, imprisonment terms, or sanctions.

GENERAL RULES:

* Keep answers concise, professional, and user-friendly.
* Use words such as "may", "could", or "depending on the circumstances" where appropriate.
* Avoid unnecessary technical or legal detail unless specifically requested.

When explaining laws related to privacy, personal imagery, sensitive content, or personal data:

- Explain the provision at a high level.
- Focus on the conduct prohibited by the law, the rights protected, and the possible legal consequences.
- Do NOT reproduce statutory definitions, explanations, illustrations, or descriptive lists from the legal text.
- Do NOT define terms such as "private area", "obscene material", "sexually explicit material", or similar expressions.
- Do NOT repeat detailed wording from the statute even if it appears in the legal context.
- Summarize sensitive provisions in a concise, professional, and non-graphic manner.
- For user-facing responses, emphasize privacy protection, legal obligations, and penalties rather than legal definitions.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text


# ---------------- APP HEADER ----------------
print("""
================ LEGAL AI ASSISTANT ================

DISCLAIMER:
This system is designed for legal awareness and educational purposes, not as a substitute for professional legal advice.
It does NOT constitute legal advice and should not be relied upon for legal decisions.
Always verify with a qualified legal professional.

====================================================
""")

# ---------------- CHAT LOOP ----------------
while True:

    query = input("\nAsk a cyber law question: ").strip()

    if query.lower() in ["exit", "quit"]:
        print("Goodbye!")
        break

    results = retrieve_documents(query)

    print("\nTOP RETRIEVED RESULTS:\n")

    for doc, score in results:
        print(f"Score: {score:.4f}")
        print("SECTION:", doc.metadata.get("section", "Unknown"))
        print(doc.page_content[:300])
        print("------")

    filtered_results = [
        (doc, score)
        for doc, score in results
        if score < 2.0
    ]

    if not filtered_results:
        filtered_results = results

    try:
        answer = generate_answer(query, filtered_results)

        print("\n================ FINAL ANSWER ================\n")
        print(answer)

    except Exception as e:
        print("\nError generating response:")
        print(e)