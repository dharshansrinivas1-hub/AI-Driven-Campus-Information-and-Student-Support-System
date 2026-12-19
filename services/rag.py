import os
import json
import math
import re
import logging
from config import Config

logger = logging.getLogger(__name__)

# Try to import document parsers
try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    import docx
except ImportError:
    docx = None

# Try to import ChromaDB and SentenceTransformers
USE_CHROMA = True
try:
    import logging
    logging.getLogger("chromadb.telemetry.product.posthog").setLevel(logging.CRITICAL)
    import chromadb
    from sentence_transformers import SentenceTransformer
    logger.info("ChromaDB and SentenceTransformers imported successfully. Vector search enabled.")
except ImportError:
    USE_CHROMA = False
    logger.warning("ChromaDB or SentenceTransformers missing. Falling back to built-in pure-Python TF-IDF index.")

# --- Pure-Python Fallback Search Engine ---
class FallbackSearchEngine:
    """A lightweight, zero-dependency TF-IDF search engine as a fallback for vector search."""
    def __init__(self, storage_path=None):
        self.storage_path = storage_path or os.path.join(Config.VECTOR_DB_DIR, 'fallback_db.json')
        self.chunks = []
        self.load()

    def load(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    self.chunks = json.load(f)
                logger.info(f"Loaded {len(self.chunks)} chunks from fallback database.")
            except Exception as e:
                logger.error(f"Failed to load fallback database: {e}")
                self.chunks = []
        else:
            self.chunks = []

    def save(self):
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.chunks, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved {len(self.chunks)} chunks to fallback database.")
        except Exception as e:
            logger.error(f"Failed to save fallback database: {e}")

    def add_chunks(self, document_id, text_chunks, metadata):
        # Remove old chunks for this document if updating
        self.delete_document(document_id)
        
        for idx, chunk in enumerate(text_chunks):
            self.chunks.append({
                "id": f"doc_{document_id}_chunk_{idx}",
                "document_id": document_id,
                "text": chunk,
                "metadata": metadata
            })
        self.save()

    def delete_document(self, document_id):
        initial_count = len(self.chunks)
        self.chunks = [c for c in self.chunks if c.get("document_id") != document_id]
        if len(self.chunks) != initial_count:
            self.save()

    def tokenize(self, text):
        return re.findall(r'\w+', text.lower())

    def search(self, query, top_k=3):
        q_tokens = self.tokenize(query)
        if not q_tokens or not self.chunks:
            return []

        scored_chunks = []
        for chunk in self.chunks:
            text = chunk["text"]
            metadata = chunk["metadata"]
            doc_tokens = self.tokenize(text)
            if not doc_tokens:
                continue

            score = 0.0
            overlap = len(set(q_tokens).intersection(set(doc_tokens)))
            
            # Simple TF-IDF score
            for word in set(q_tokens):
                tf = doc_tokens.count(word) / len(doc_tokens)
                
                # Calculate IDF
                docs_with_word = sum(1 for c in self.chunks if word in c["text"].lower())
                idf = math.log((len(self.chunks) + 1) / (docs_with_word + 0.5)) + 1
                
                score += tf * idf
            
            # Apply overlap modifier to prioritize exact phrase matching
            score += overlap * 0.4
            
            if score > 0:
                # Format to look like ChromaDB return format
                scored_chunks.append((score, {
                    "document": text,
                    "metadata": metadata,
                    "id": chunk["id"]
                }))

        # Sort by score descending
        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored_chunks[:top_k]]

# --- ChromaDB Vector Store Engine ---
class ChromaVectorStore:
    def __init__(self):
        from chromadb.config import Settings
        self.client = chromadb.PersistentClient(
            path=Config.VECTOR_DB_DIR,
            settings=Settings(anonymized_telemetry=False)
        )
        logger.info("Initializing SentenceTransformer Model (all-MiniLM-L6-v2)...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.collection = self.client.get_or_create_collection(
            name="campus_info",
            metadata={"hnsw:space": "cosine"}
        )
        logger.info("ChromaDB Vector Store initialized.")

    def add_chunks(self, document_id, text_chunks, metadata):
        # Format list variables
        ids = [f"doc_{document_id}_chunk_{i}" for i in range(len(text_chunks))]
        # Inject document_id into metadata for deletion mapping
        extended_metadata = [dict(metadata, document_id=str(document_id)) for _ in range(len(text_chunks))]
        
        # Calculate embeddings locally
        embeddings = self.model.encode(text_chunks).tolist()
        
        # Add to collection
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=text_chunks,
            metadatas=extended_metadata
        )
        logger.info(f"Added {len(text_chunks)} chunks for document {document_id} to ChromaDB.")

    def delete_document(self, document_id):
        try:
            self.collection.delete(where={"document_id": str(document_id)})
            logger.info(f"Deleted document {document_id} from ChromaDB.")
        except Exception as e:
            logger.error(f"Error deleting document from ChromaDB: {e}")

    def search(self, query, top_k=3):
        query_embedding = self.model.encode([query]).tolist()
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k
        )
        
        formatted_results = []
        if results and results['documents'] and len(results['documents'][0]) > 0:
            for idx in range(len(results['documents'][0])):
                formatted_results.append({
                    "document": results['documents'][0][idx],
                    "metadata": results['metadatas'][0][idx],
                    "id": results['ids'][0][idx]
                })
        return formatted_results

# Initialize stores
if USE_CHROMA:
    try:
        vector_store = ChromaVectorStore()
    except Exception as e:
        logger.error(f"Failed to initialize ChromaDB, falling back to TF-IDF. Error: {e}")
        USE_CHROMA = False
        vector_store = FallbackSearchEngine()
else:
    vector_store = FallbackSearchEngine()

# --- Text Extraction & Chunking Helpers ---
def extract_text_from_pdf(file_path):
    """Extracts text from a PDF file using pdfplumber or PyPDF2."""
    text = ""
    # Try pdfplumber first
    if pdfplumber:
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            if text.strip():
                return text
        except Exception as e:
            logger.error(f"pdfplumber failed: {e}. Trying PyPDF2...")

    # Fallback to PyPDF2
    if PyPDF2:
        try:
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text
        except Exception as e:
            logger.error(f"PyPDF2 failed: {e}")
            
    # If no parser libraries are available or they failed
    logger.error("No valid PDF parsers succeeded or are installed.")
    return ""

def extract_text_from_docx(file_path):
    """Extracts text from a DOCX file using python-docx."""
    if not docx:
        logger.error("docx library is not installed.")
        return ""
    try:
        doc = docx.Document(file_path)
        full_text = []
        # Paragraphs
        for para in doc.paragraphs:
            full_text.append(para.text)
        # Tables
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text for cell in row.cells]
                full_text.append(" | ".join(row_text))
        return "\n".join(full_text)
    except Exception as e:
        logger.error(f"docx reading failed: {e}")
        return ""

def extract_text_from_txt(file_path):
    """Extracts text from a standard TXT file."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        logger.error(f"txt reading failed: {e}")
        return ""

def extract_document_text(file_path, file_type):
    """Routes the file to the correct text extractor based on file type."""
    ext = file_type.lower().strip('.')
    if ext == 'pdf':
        return extract_text_from_pdf(file_path)
    elif ext in ['docx', 'doc']:
        return extract_text_from_docx(file_path)
    elif ext == 'txt':
        return extract_text_from_txt(file_path)
    else:
        logger.warning(f"Unsupported file type: {file_type}")
        return ""

def chunk_text(text, chunk_size=1000, chunk_overlap=200):
    """Chunks text into small paragraphs with overlap to keep context intact."""
    if not text:
        return []
    
    # Clean excessive whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - chunk_overlap
        
    return chunks

def index_document(document_id, title, file_path, file_type, category):
    """Extracts document content, chunks it, and adds it to the active vector database."""
    # Resolve absolute path
    absolute_path = os.path.join(Config.BASE_DIR, 'static', file_path) if not os.path.isabs(file_path) else file_path
    
    text = extract_document_text(absolute_path, file_type)
    if not text or not text.strip():
        logger.error(f"Failed to index document {document_id}: No text could be extracted.")
        return False
        
    chunks = chunk_text(text)
    if not chunks:
        logger.error(f"Failed to index document {document_id}: Text split returned no chunks.")
        return False
        
    metadata = {
        "title": title,
        "category": category,
        "file_type": file_type
    }
    
    try:
        vector_store.add_chunks(document_id, chunks, metadata)
        return True
    except Exception as e:
        logger.error(f"Failed to add document chunks to vector database: {e}")
        return False

def delete_indexed_document(document_id):
    """Deletes all chunks of a document from the active vector database."""
    try:
        vector_store.delete_document(document_id)
        return True
    except Exception as e:
        logger.error(f"Error removing document chunks: {e}")
        return False

def search_knowledge_base(query, category=None, top_k=3):
    """
    Queries the vector database (or fallback) for matching chunks.
    Filters by category if specified.
    """
    try:
        results = vector_store.search(query, top_k=top_k + 2) # Retrieve slightly more to filter manually
        
        # Filter results by category if requested
        if category:
            filtered = []
            for r in results:
                if r['metadata'].get('category', '').lower() == category.lower():
                    filtered.append(r)
            results = filtered[:top_k]
        else:
            results = results[:top_k]
            
        return results
    except Exception as e:
        logger.error(f"Search knowledge base query failed: {e}")
        return []
