import numpy as np
import torch
from transformers import AutoTokenizer, AutoModel
import faiss

def embed_code_chunks(chunks):
    tokenizer = AutoTokenizer.from_pretrained("microsoft/codebert-base")
    model = AutoModel.from_pretrained("microsoft/codebert-base")
    embeddings = []
    for text in chunks:
        inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            emb = model(**inputs).last_hidden_state.mean(dim=1).numpy()
        embeddings.append(emb.flatten())
    return np.array(embeddings)

def load_chunks(file):
    with open(file, "r", encoding="utf-8") as f:
        text = f.read()
    return [chunk for chunk in text.split("===\n") if chunk.strip()]

if __name__ == "__main__":
    chunks = load_chunks("java_chunks.txt")
    arr = embed_code_chunks(chunks)
    np.save("faiss_vectors.npy", arr)
    with open("chunks_index.txt","w",encoding="utf-8") as f:
        for c in chunks:
            f.write(c.strip().replace('\n'," ") + '\n<<CHUNK>>\n')
    dimension = arr.shape[1]
    idx = faiss.IndexFlatL2(dimension)
    idx.add(arr)
    faiss.write_index(idx, "faiss_db.index")
    print("Index built & saved.")
