import os
import glob
import re
from typing import List, Dict
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import sys

# Configuration
CHROMA_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "chroma_db")
COLLECTION_NAME = "sap_rap_knowledge"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Paths
PROCESS_DIRS = [
    r"c:\neo\sap_rap_mcp\abap-cheat-sheets",
    r"c:\neo\sap_rap_mcp\abap-platform-fiori-feature-showcase",
    r"c:\neo\sap_rap_mcp\abap-platform-rap-workshops",
    r"c:\neo\sap_rap_mcp\abap-platform-rap110",
    r"c:\neo\sap_rap_mcp\abap-platform-rap100",
]
MAIN_SKILL_FILE = r"c:\neo\sap_rap_mcp\SAP_RAP_SKILLS.markdown"

VALID_EXTENSIONS = {'.md', '.abap', '.cds', '.txt'}

def get_chroma_client():
    return chromadb.PersistentClient(path=CHROMA_DB_PATH)

def get_embedding_model():
    return SentenceTransformer(EMBEDDING_MODEL)

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """Simple text chunking with overlap."""
    if not text:
        return []
    
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += (chunk_size - overlap)
    return chunks

def parse_markdown_with_headers(content: str) -> List[Dict]:
    """Parse markdown content into sections based on headers."""
    sections = []
    lines = content.split('\n')
    current_section = []
    current_header = "General"
    
    for line in lines:
        if line.startswith('#'):
            if current_section:
                sections.append({
                    "header": current_header,
                    "content": '\n'.join(current_section)
                })
            current_header = line.strip().lstrip('#').strip()
            current_section = [line]
        else:
            current_section.append(line)
            
    if current_section:
        sections.append({
            "header": current_header,
            "content": '\n'.join(current_section)
        })
    return sections

def process_file(filepath: str) -> List[Dict]:
    """Process a single file and return chunks with metadata."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        filename = os.path.basename(filepath)
        ext = os.path.splitext(filename)[1].lower()
        
        chunks_data = []
        
        if ext == '.md':
            # Special handling for SAP_RAP_SKILLS which uses =========== separator
            if "SAP_RAP_SKILLS" in filename:
                parts = re.split(r'={10,}', content)
                for part in parts:
                    if not part.strip():
                        continue
                    # Further split by markdown headers
                    sections = parse_markdown_with_headers(part)
                    for sec in sections:
                        chunks_data.append({
                            "content": sec["content"],
                            "metadata": {
                                "source": filename,
                                "path": filepath,
                                "header": sec["header"],
                                "type": "skill"
                            }
                        })
            else:
                # Standard markdown
                sections = parse_markdown_with_headers(content)
                for sec in sections:
                    chunks_data.append({
                        "content": sec["content"],
                        "metadata": {
                            "source": filename,
                            "path": filepath,
                            "header": sec["header"],
                            "type": "doc"
                        }
                    })
        elif ext in {'.abap', '.cds', '.txt'}:
             # Code files - chunk by size
            text_chunks = chunk_text(content)
            for i, chunk in enumerate(text_chunks):
                chunks_data.append({
                    "content": chunk,
                    "metadata": {
                        "source": filename,
                        "path": filepath,
                        "chunk_index": i,
                        "type": "code"
                    }
                })
                
        return chunks_data
    except Exception as e:
        print(f"Error processing file {filepath}: {e}")
        return []

def main():
    print("Initializing RAG ingestion...")
    
    # Initialize DB and Model
    client = get_chroma_client()
    collection = client.get_or_create_collection(name=COLLECTION_NAME)
    model = get_embedding_model()
    
    all_chunks = []
    all_metadatas = []
    all_ids = []
    all_documents = []
    
    # 1. Process Main Skill File
    if os.path.exists(MAIN_SKILL_FILE):
        print(f"Processing main skill file: {MAIN_SKILL_FILE}")
        file_chunks = process_file(MAIN_SKILL_FILE)
        all_chunks.extend(file_chunks)
        
    # 2. Process Directories
    for d in PROCESS_DIRS:
        if not os.path.exists(d):
            print(f"Directory not found: {d}")
            continue
            
        print(f"Scanning directory: {d}")
        for root, dirs, files in os.walk(d):
            for file in files:
                if any(file.lower().endswith(ext) for ext in VALID_EXTENSIONS):
                    filepath = os.path.join(root, file)
                    file_chunks = process_file(filepath)
                    all_chunks.extend(file_chunks)
    
    if not all_chunks:
        print("No data found to ingest.")
        return

    print(f"Total chunks to ingest: {len(all_chunks)}")
    
    # Prepare batch data
    batch_size = 64
    for i in range(0, len(all_chunks), batch_size):
        batch = all_chunks[i:i+batch_size]
        
        batch_documents = [item['content'] for item in batch]
        batch_metadatas = [item['metadata'] for item in batch]
        batch_ids = [f"id_{i+j}" for j in range(len(batch))]
        
        # Generate embeddings
        batch_embeddings = model.encode(batch_documents).tolist()
        
        # Upsert to Chroma
        collection.upsert(
            documents=batch_documents,
            embeddings=batch_embeddings,
            metadatas=batch_metadatas,
            ids=batch_ids
        )
        print(f"Processed batch {i//batch_size + 1}/{(len(all_chunks)-1)//batch_size + 1}")
        
    print("Ingestion complete!")

if __name__ == "__main__":
    main()
