import sys
import chromadb
from chromadb.utils import embedding_functions
from modelscope import snapshot_download

if len(sys.argv)<2:
    print("usage: python search.py <search query>")
    sys.exit(1)
query = sys.argv[1]

query = sys.argv[1]

model_dir = snapshot_download("Qwen/Qwen3-Embedding-0.6B")
embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=model_dir)

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection(name="example_product_docs", embedding_function=embed_fn)

# one line to query the collection, automatically embedding the query and returning the top 3 results
results = collection.query(query_texts=[query], n_results=3)

docs = results['documents'][0]
metas = results['metadatas'][0]
dists = results['distances'][0]

print(f"\n query: {query}\n")

for rank, (text, meta, dist) in enumerate(zip(docs, metas, dists), 1):
    similarity = 1 - dist
    print(f" Top {rank} similarity {similarity:.3f}")
    print(f"  title: {meta['title']}")
    print(f"  url: {meta['url']}")
    print(f"  text: {text}\n")


