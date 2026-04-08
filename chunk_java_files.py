import os
import re

def chunk_java_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        code = f.read()
    # Simple method/class chunking (improve as needed)
    chunks = re.split(r'(?=public |private |protected )', code)
    return [chunk.strip() for chunk in chunks if chunk.strip()]

def chunk_all_java_files(root_dir):
    all_chunks = []
    for subdir, _, files in os.walk(root_dir):
        for f in files:
            if f.endswith('.java'):
                fp = os.path.join(subdir, f)
                chunks = chunk_java_file(fp)
                all_chunks.extend(chunks)
    return all_chunks

if __name__ == "__main__":
    all_chunks = chunk_all_java_files(r"D:\DMGQA\BATON_Family_Product\BATON\Automation\FrontendSuite\POC_Suite")
    with open("java_chunks.txt", "w", encoding='utf-8') as f:
        for chunk in all_chunks:
            f.write(chunk.replace('\n', ' ') + '\n===\n')
    print(f"Chunked {len(all_chunks)} code segments.")