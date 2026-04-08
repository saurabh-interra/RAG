import numpy as np
import faiss
from transformers import AutoTokenizer, AutoModel
import torch
import requests
from openai import OpenAI


def embed_query(query):
    tokenizer = AutoTokenizer.from_pretrained("microsoft/codebert-base")
    model = AutoModel.from_pretrained("microsoft/codebert-base")
    inputs = tokenizer(query, return_tensors="pt", truncation=True, max_length=512)
    with torch.no_grad():
        emb = model(**inputs).last_hidden_state.mean(dim=1).numpy()
    return emb.flatten()

def load_chunks_index(fname):
    with open(fname, "r", encoding="utf-8") as f:
        return [c for c in f.read().split("<<CHUNK>>\n") if c.strip()]

def retrieve(query, k=5):
    q_vec = embed_query(query)
    idx = faiss.read_index("faiss_db.index")
    vectors = np.load("faiss_vectors.npy")
    chunks = load_chunks_index("chunks_index.txt")
    D, I = idx.search(np.array([q_vec]), k)
    return [chunks[i] for i in I[0]]


def build_prompt(scenario, context_chunks):
    fixed_info = (
        "Environment Info:\n"
        "URL: http://localhost:8080/\n"
        "Username: admin\n"
        "Password: admin\n"
        "\n"
    )
    code_examples = "\n---\n".join(context_chunks)
    rag_instructions = (
        "You are an expert automation developer using the AutomatedBatonSuite, "
        "a hybrid framework built with Java, Selenium WebDriver, and helper libraries (sustainableLib, appSpecificLib, apiSpecificLib all java files). "
        "Below are example test methods and library usages from our codebase.\n\n"
        f"{code_examples}\n\n"
        "Using these code examples as reference, generate a new Java test method to automate the following scenario:\n"
        f"{scenario}\n\n"
        "- Include appropriate calls to existing framework libraries (such as sustainableLib, appSpecificLib, and APISpecific) as in the examples.\n"
        "- Follow our suite’s conventions for method naming, annotations, and assertions.\n"
        "- Write clean and robust code, including necessary setup and teardown if appropriate.\n"
        "- Only output the complete Java method code for the new test, no extra explanation.\n"
        "- save the java file output with all required libraries import.\n"
        "- All rest calling method are define in RestApiCaller.java file."
    )
    return f"{fixed_info}{rag_instructions}"


# initialize client
import os   
import dotenv
dotenv.load_dotenv()

def log_message(message):
    print(f"[LOG] {message}")
    

def call_openai_model(full_prompt, model="gpt-5"):
    if "OPEN_API_KEY" not in os.environ:
        raise ValueError("OPEN_API_KEY environment variable is not set. Please set it to your OPEN API key.")

    client = OpenAI(api_key=os.environ["OPEN_API_KEY"])
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": full_prompt}
        ]
    )
    return response.choices[0].message.content
# def call_llama3_via_ollama(full_prompt):
#     url = "http://localhost:11434/api/generate"
#     payload = {
#         "model": "llama3",
#         "prompt": full_prompt,
#         "stream": False

#     }
#     response = requests.post(url, json=payload)
#     response.raise_for_status()
#     return response.json()["response"]

if __name__ == "__main__":
    user_prompt = input("What code do you want to generate? ")
    top_chunks = retrieve(user_prompt, k=5)
    full_prompt = build_prompt(user_prompt, top_chunks)
    # out = call_llama3_via_ollama(full_prompt)
    out = call_openai_model(full_prompt)
    print("\nGenerated Code:\n")
    print(out)
