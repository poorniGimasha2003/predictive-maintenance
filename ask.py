import chromadb

# 1. load and chunk the manual
text = open("docs/maintenance_manual.md").read()
chunks = [c.strip() for c in text.split("## ")[1:]]

# 2. store in Chroma
client = chromadb.Client()
collection = client.create_collection("manual")
collection.add(documents=chunks, ids=[f"chunk{i}" for i in range(len(chunks))])


def build_prompt(question):
    result = collection.query(query_texts=[question], n_results=2)
    context = "\n\n".join(result["documents"][0])
    return (
        "Answer the question using ONLY the manual sections below.\n"
        "If the answer is not there, say you don't know.\n\n"
        f"Manual sections:\n{context}\n\n"
        f"Question: {question}\nAnswer:"
    )


import ollama


def ask_llm(prompt):
    response = ollama.chat(
        model="llama3.2:3b",
        messages=[{"role": "user", "content": prompt}],
    )
    return response["message"]["content"]


question = "The machine is overheating, what now?"
prompt = build_prompt(question)
print("ANSWER:\n", ask_llm(prompt))