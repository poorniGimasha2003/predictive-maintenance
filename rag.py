import chromadb

text = open("docs/maintenance_manual.md").read()
chunks = [c.strip() for c in text.split("## ")[1:]]   # one chunk per section
print("chunks:", len(chunks))

client = chromadb.Client()
collection = client.create_collection("manual")
collection.add(
    documents=chunks,
    ids=[f"chunk{i}" for i in range(len(chunks))],
)

question = "The machine is overheating, what now?"
result = collection.query(query_texts=[question], n_results=2)

for doc in result["documents"][0]:
    print("---")
    print(doc)