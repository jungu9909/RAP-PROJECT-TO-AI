import os
import glob
import re
from typing import List, Dict
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import sys
import pypdf

# Configuration
CHROMA_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "chroma_db")
COLLECTION_NAME = "sap_rap_knowledge"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Paths
PROCESS_DIRS = [
    r"D:\workspace\saprap\sap_rap_mcp\learning_resources\abap-cheat-sheets",
    r"D:\workspace\saprap\sap_rap_mcp\learning_resources\abap-platform-fiori-feature-showcase",
    r"D:\workspace\saprap\sap_rap_mcp\learning_resources\abap-platform-rap-opensap",
    r"D:\workspace\saprap\sap_rap_mcp\learning_resources\abap-platform-rap-workshops",
    r"D:\workspace\saprap\sap_rap_mcp\learning_resources\abap-platform-rap100",
    r"D:\workspace\saprap\sap_rap_mcp\learning_resources\abap-platform-rap110",
    r"D:\workspace\saprap\sap_rap_mcp\learning_resources\fiori-elements-opensap",
    r"D:\workspace\saprap\sap_rap_mcp\references\internal_standards",
    r"D:\workspace\saprap\sap_rap_mcp\.claude\skills",
    r"D:\workspace\saprap\sap_rap_mcp\projects\gs_rap\MM-수입제비용 배부",
    r"D:\workspace\saprap\sap_rap_mcp\projects\gs_rap\SD-재고 수불부(타계정출고 상세)",
    r"D:\workspace\saprap\sap_rap_mcp\projects\gs_rap\SD-판매계획대비 실적 및 매출이익계획 실적 리포트",
    r"D:\workspace\saprap\sap_rap_mcp\docs",
]
MAIN_SKILL_FILE = r"D:\workspace\saprap\sap_rap_mcp\references\SAP_RAP_SKILLS.markdown"

VALID_EXTENSIONS = {'.md', '.abap', '.cds', '.txt', '.pdf'}

def get_chroma_client():
    return chromadb.PersistentClient(path=CHROMA_DB_PATH)

def get_embedding_model():
    return SentenceTransformer(EMBEDDING_MODEL)

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """
    Smart text chunking that respects word boundaries and newlines.
    tries to keep chunks under chunk_size, but avoids splitting words.
    """
    if not text:
        return []
        
    chunks = []
    current_chunk = []
    current_length = 0
    
    # Split by lines first to preserve code structure where possible
    lines = text.split('\n')
    
    for line in lines:
        line_len = len(line) + 1 # +1 for newline
        
        # If adding this line exceeds chunk size and we have content
        if current_length + line_len > chunk_size and current_chunk:
            # Store current chunk
            chunk_str = '\n'.join(current_chunk)
            chunks.append(chunk_str)
            
            # Start new chunk with overlap
            # Simple overlap: keep last N lines that fit in overlap size
            overlap_chunk = []
            overlap_len = 0
            for prev_line in reversed(current_chunk):
                if overlap_len + len(prev_line) + 1 <= overlap:
                    overlap_chunk.insert(0, prev_line)
                    overlap_len += len(prev_line) + 1
                else:
                    break
            
            current_chunk = overlap_chunk
            current_length = overlap_len
            
        current_chunk.append(line)
        current_length += line_len
        
    # Add the last chunk
    if current_chunk:
        chunks.append('\n'.join(current_chunk))
        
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
            # Special handling for files using separator lines (========== or ##########)
            # Check if likely to have separators (SAP_RAP_SKILLS or files in gs_rap) or just try splitting
            if "SAP_RAP_SKILLS" in filename or re.search(r'={10,}|#{10,}', content):
                parts = re.split(r'={10,}|#{10,}', content)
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
        elif ext == '.pdf':
            reader = pypdf.PdfReader(filepath)
            full_text = ""
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    full_text += f"\n\n--- Page {i+1} ---\n\n{page_text}"
            
            # Chunk the extracted text
            text_chunks = chunk_text(full_text)
            for i, chunk in enumerate(text_chunks):
                chunks_data.append({
                    "content": chunk,
                    "metadata": {
                        "source": filename,
                        "path": filepath,
                        "chunk_index": i,
                        "type": "doc" # Treating PDF as doc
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
    
    # RESET COLLECTION to avoid ghost data
    try:
        print(f"Resetting collection '{COLLECTION_NAME}'...")
        client.delete_collection(name=COLLECTION_NAME)
        print("Collection deleted.")
    except Exception as e:
        print(f"Collection likely didn't exist or couldn't be deleted: {e}")
    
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
