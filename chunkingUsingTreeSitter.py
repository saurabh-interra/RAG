from tree_sitter_language_pack import get_language, get_parser
from tree_sitter import Parser
import os
import json    

def extract_methods_from_java(file_path):
    with open(file_path, 'rb') as f:
        source_code = f.read()

    java_language = get_language('java')
    parser = get_parser('java')

    tree = parser.parse(source_code)
    root_node = tree.root_node

    methods = []

    def traverse(node):
        if node.type == 'method_declaration':
            method_name = None
            for child in node.children:
                if child.type == 'identifier':
                    method_name = child.text.decode()
                    break
            method_code = source_code[node.start_byte:node.end_byte].decode()
            methods.append({
                'file': file_path,
                'method_name': method_name,
                'code': method_code
            })
        else:
            for child in node.children:
                traverse(child)

    traverse(root_node)
    return methods

def chunk_all_java_files(root_dir):
    all_methods = []
    for subdir, _, files in os.walk(root_dir):
        for file in files:
            if file.endswith('.java'):
                full_path = os.path.join(subdir, file)
                methods = extract_methods_from_java(full_path)
                all_methods.extend(methods)
    return all_methods

# Usage:
# java_root_dir = '/path/to/java/testcases'
# methods_chunks = chunk_all_java_files(java_root_dir)
# print(f"Extracted {len(methods_chunks)} methods")


# Usage example
java_root_dir = r"D:\DMGQA\BATON_Family_Product\BATON\Automation\FrontendSuite\POC_Suite"
methods_chunks = chunk_all_java_files(java_root_dir)
with open("java_chunks.txt", "w", encoding='utf-8') as f:
    json.dump(methods_chunks, f, indent=2)
print(f"Extracted {len(methods_chunks)} methods from Java files")
# You can then store this list of dicts with 'file', 'method_name', and 'code' as your chunks.
