import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import os
import json
from typing import List, Optional, Dict, Any
from langchain_core.documents import Document


class VectorStore:
    def __init__(self):
        # Initialize ChromaDB client (runs locally, no API keys needed!)
        self.chroma_client = chromadb.PersistentClient(
            path="./chroma_db"  # Local storage directory
        )

        # Initialize local sentence transformer model (free, no API key needed!)
        try:
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            print("✓ Local embedding model loaded successfully (no API keys needed!)")
        except Exception as e:
            print(f"✗ Error loading embedding model: {e}")
            print("Falling back to basic text search")
            self.embedding_model = None

        # Collection names for different types of content
        self.job_collection = "recruito_jobs"
        self.resume_collection = "recruito_resumes"

        # Create collections if they don't exist
        self._ensure_collections()

    def _ensure_collections(self):
        """Create collections if they don't exist"""
        try:
            # Create job postings collection
            self.chroma_client.get_or_create_collection(
                name=self.job_collection,
                metadata={"description": "Job postings and requirements"}
            )

            # Create resumes collection
            self.chroma_client.get_or_create_collection(
                name=self.resume_collection,
                metadata={"description": "User resumes for matching"}
            )
            print("✓ ChromaDB collections initialized")
        except Exception as e:
            print(f"Warning: Could not create collections: {e}")

    def _get_embedding(self, text: str) -> List[float]:
        """Generate embeddings for text using local model"""
        if self.embedding_model:
            return self.embedding_model.encode(text).tolist()
        else:
            # Fallback: return zero vector (basic functionality but poor results)
            return [0.0] * 384  # all-MiniLM-L6-v2 has 384 dimensions

    def add_job_postings(self, texts: List[str], metadatas: Optional[List[Dict]] = None):
        """Add job postings to vector store"""
        collection = self.chroma_client.get_collection(self.job_collection)

        ids = [f"job_{len(collection.get()['ids'])+i}" for i in range(len(texts))]
        embeddings = [self._get_embedding(text) for text in texts]

        # Prepare metadata for ChromaDB (must be strings or lists)
        processed_metadata = []
        for i, metadata in enumerate(metadatas or []):
            processed_meta = {}
            for key, value in (metadata or {}).items():
                if isinstance(value, (list, dict)):
                    processed_meta[key] = json.dumps(value)
                else:
                    processed_meta[key] = str(value)
            processed_metadata.append(processed_meta)

        collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=processed_metadata,
            ids=ids
        )

        print(f"✓ Added {len(texts)} job postings to ChromaDB")
        return ids

    def add_resume(self, text: str, metadata: Dict) -> str:
        """Add a resume to vector store"""
        collection = self.chroma_client.get_collection(self.resume_collection)

        resume_id = metadata.get("resume_id", f"resume_{len(collection.get()['ids'])}")
        embedding = self._get_embedding(text)

        # Process metadata for ChromaDB
        processed_meta = {}
        for key, value in metadata.items():
            if isinstance(value, (list, dict)):
                processed_meta[key] = json.dumps(value)
            else:
                processed_meta[key] = str(value)

        collection.add(
            embeddings=[embedding],
            documents=[text],
            metadatas=[processed_meta],
            ids=[resume_id]
        )

        print(f"✓ Added resume {resume_id} to ChromaDB")
        return resume_id

    def search_job_postings(self, query: str, k: int = 5, filter_metadata: Optional[Dict] = None) -> List[Document]:
        """Search for job postings similar to query"""
        collection = self.chroma_client.get_collection(self.job_collection)

        query_embedding = self._get_embedding(query)

        # Build where clause for metadata filtering
        where_clause = None
        if filter_metadata:
            where_clause = {}
            for key, value in filter_metadata.items():
                if isinstance(value, (list, dict)):
                    where_clause[key] = json.dumps(value)
                else:
                    where_clause[key] = str(value)

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            where=where_clause
        )

        documents = []
        if results['documents'] and results['metadatas']:
            for i, doc in enumerate(results['documents'][0]):
                metadata = results['metadatas'][0][i] if results['metadatas'][0] else {}

                # Parse JSON metadata back to Python objects
                parsed_metadata = {}
                for key, value in metadata.items():
                    try:
                        parsed_metadata[key] = json.loads(value)
                    except (json.JSONDecodeError, TypeError):
                        parsed_metadata[key] = value

                documents.append(Document(
                    page_content=doc,
                    metadata=parsed_metadata
                ))

        return documents

    def get_resume(self, resume_id: str) -> Optional[Document]:
        """Get a specific resume by ID"""
        collection = self.chroma_client.get_collection(self.resume_collection)

        try:
            result = collection.get(ids=[resume_id])
            if result['documents'] and result['metadatas']:
                doc = result['documents'][0]
                metadata = result['metadatas'][0]

                # Parse JSON metadata back
                parsed_metadata = {}
                for key, value in metadata.items():
                    try:
                        parsed_metadata[key] = json.loads(value)
                    except (json.JSONDecodeError, TypeError):
                        parsed_metadata[key] = value

                return Document(
                    page_content=doc,
                    metadata=parsed_metadata
                )
        except Exception as e:
            print(f"Error retrieving resume {resume_id}: {e}")

        return None

    def find_matching_jobs_for_resume(self, resume_skills: List[str], k: int = 3) -> List[Document]:
        """Find job postings that match resume skills"""
        # Create a search query from resume skills
        query = f"jobs requiring {' or '.join(resume_skills[:5])}"
        return self.search_job_postings(query, k=k)

    # Legacy methods for backward compatibility
    def add_documents(self, texts, metadatas=None):
        """Legacy method - redirects to add_job_postings"""
        return self.add_job_postings(texts, metadatas)

    def similarity_search(self, query, k=5, filter=None):
        """Legacy method - redirects to search_job_postings"""
        return self.search_job_postings(query, k, filter)

