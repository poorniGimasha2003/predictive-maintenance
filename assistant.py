import chromadb
import ollama

# 1. Read the manual and cut it into sections
with open("docs/maintenance_manual.md") as f:
    text = f.read()
sections = ["## " + part.strip() for part in text.split("## ")[1:]]

# 2. Store the sections in the vector database (once, at startup)
client = chromadb.Client()
collection = client.get_or_create_collection("manual")
collection.add(documents=sections, ids=[f"s{i}" for i in range(len(sections))])


def answer(question):
    # 3. Retrieve the 2 most relevant sections
    result = collection.query(query_texts=[question], n_results=2)
    context = "\n\n".join(result["documents"][0])

    # 4. Ask the local LLM, using only those sections
    prompt = (
        "Answer the question using ONLY the manual sections below.\n"
        "If the answer is not there, say you don't know.\n\n"
        f"Manual sections:\n{context}\n\n"
        f"Question: {question}\nAnswer:"
    )
    response = ollama.chat(
        model="llama3.2:3b", messages=[{"role": "user", "content": prompt}]
    )
    return response["message"]["content"]


if __name__ == "__main__":
    print(answer("The machine is overheating, what now?"))