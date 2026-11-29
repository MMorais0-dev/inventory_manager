"""
AI layer for the inventory program.

It uses the four prompting techniques from my proposal:
  1. Role prompting      - the system prompt says "You are an inventory assistant..."
  2. Grounding (RAG)     - real inventory + the most relevant store documents go in
                           the prompt, with "use ONLY this information"
  3. Step-by-step        - the AI must show its work for any math
  4. Structured output   - tables for lists, and a fixed REORDER line format that
                           Python reads so a human can approve each reorder
"""

import os
import re

STORE_DOCS_FOLDER = "store_docs"
MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
CHUNKS_TO_USE = 3  # how many document pieces go into each prompt

SYSTEM_PROMPT = """You are an inventory assistant for a hardware store.
You help store employees with stock questions and store policy questions.

Rules:
- Use ONLY the inventory data and store documents given in the message.
  If the answer is not there, say so clearly. Never guess or make up products,
  quantities, prices, or policies.
- For any math (totals, values, reorder amounts), show your work step by step,
  then give the final answer.
- When listing several products, use a simple text table that reads well in a terminal.
- Keep answers short and professional.
- If you recommend reordering, add one line per product at the very end, in exactly
  this format (the program reads these lines):
  REORDER: <SKU> | <whole number of units>
  Only recommend reorders. A human employee approves them, so never say they are done.
"""


# ---------- Retrieval (the "R" in RAG) ----------

def load_document_chunks():
    """Split every .txt file in store_docs into paragraphs ("chunks")."""
    chunks = []
    if not os.path.isdir(STORE_DOCS_FOLDER):
        return chunks

    for file_name in sorted(os.listdir(STORE_DOCS_FOLDER)):
        if not file_name.endswith(".txt"):
            continue
        with open(os.path.join(STORE_DOCS_FOLDER, file_name)) as file:
            text = file.read()
        for paragraph in text.split("\n\n"):
            paragraph = paragraph.strip()
            if paragraph:
                chunks.append({"source": file_name, "text": paragraph})
    return chunks


COMMON_WORDS = {
    "the", "a", "an", "is", "are", "can", "do", "does", "i", "we", "you", "it",
    "to", "of", "and", "or", "in", "on", "for", "with", "what", "how", "my",
    "they", "their", "this", "that", "be", "if", "at", "have", "has", "need",
    "should", "many", "much", "about", "least", "any", "all", "our", "us",
    "there", "from", "will", "would", "which", "who", "when", "where", "why",
}


def words_in(text):
    """Lowercase words, without common filler words and a simple plural strip."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    result = set()
    for word in words:
        if word in COMMON_WORDS:
            continue
        if len(word) > 3 and word.endswith("s"):
            word = word[:-1]
        result.add(word)
    return result


def find_relevant_chunks(question, chunks, how_many=CHUNKS_TO_USE):
    """Score each chunk by how many words it shares with the question.

    This is a simple keyword search. A bigger version could use embeddings
    and a vector database, but this is easy to explain and needs no extra tools.
    """
    question_words = words_in(question)
    scored = []
    for chunk in chunks:
        score = len(question_words & words_in(chunk["text"]))
        if score > 0:
            scored.append((score, chunk))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [chunk for score, chunk in scored[:how_many]]


# ---------- Building the prompt ----------

def inventory_as_text(inventory):
    if not inventory:
        return "(the inventory is empty)"
    lines = []
    for product in inventory:
        lines.append(f"SKU {product['sku']}, {product['name']}, qty {product['quantity']}, "
                     f"${product['price']:.2f}")
    return "\n".join(lines)


def build_message(question, inventory):
    chunks = find_relevant_chunks(question, load_document_chunks())
    if chunks:
        docs_text = "\n\n".join(f"[{c['source']}]\n{c['text']}" for c in chunks)
    else:
        docs_text = "(no matching store documents)"

    return f"""Use ONLY the information below to answer.

<inventory>
{inventory_as_text(inventory)}
</inventory>

<store_documents>
{docs_text}
</store_documents>

Question: {question}"""


# ---------- Reading the structured REORDER lines ----------

def split_reorders(answer):
    """Pull 'REORDER: SKU | qty' lines out of the answer.

    Returns the answer without those lines, plus a list of (sku, qty).
    """
    reorders = []
    kept_lines = []
    for line in answer.splitlines():
        match = re.match(r"\s*REORDER:\s*(\d+)\s*\|\s*(\d+)\s*$", line)
        if match:
            reorders.append((match.group(1), int(match.group(2))))  # (sku, qty)
        else:
            kept_lines.append(line)
    return "\n".join(kept_lines).strip(), reorders


# ---------- Calling Claude ----------

def ask(question, inventory):
    """Send the question to Claude. Returns (answer_text, list_of_reorders)."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return ("The AI Assistant needs an API key. Set the ANTHROPIC_API_KEY "
                "environment variable and try again (see README.md)."), []

    try:
        import anthropic
    except ImportError:
        return "Install the Anthropic library first:  pip install anthropic", []

    try:
        client = anthropic.Anthropic()
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_message(question, inventory)}],
        )
        answer = "".join(block.text for block in response.content if block.type == "text")
    except Exception as error:  # network problems, bad key, etc.
        return f"Sorry, the AI Assistant could not answer: {error}", []

    return split_reorders(answer)
