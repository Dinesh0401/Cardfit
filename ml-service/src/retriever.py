"""
Retriever — RAG Vector Store with ChromaDB & Sentence Transformers
====================================================================

WHY RAG IN A RECOMMENDATION SYSTEM:
    RAG and recommendation serve different purposes:
    - Recommendation (ML model): Scores cards based on financial suitability
      using structured features (income, credit score, spending patterns).
    - RAG (vector search): Retrieves card FACTS (fees, benefits, restrictions)
      using semantic text similarity to ground explanations.

    Vector similarity != recommendation suitability. A card that semantically
    matches "travel and low fees" may not be financially suitable for the
    customer. RAG provides EVIDENCE; the ML model provides SCORES.

WHY CHROMADB:
    ChromaDB is a lightweight, embeddable vector database that runs locally
    without infrastructure. Suitable for educational/portfolio projects.
    In production, this would be replaced by Pinecone, Weaviate, or
    pgvector for scalability.

WHY SENTENCE TRANSFORMERS:
    all-MiniLM-L6-v2 provides good semantic similarity with low latency
    (~80ms per query). It maps card descriptions into 384-dimensional
    embeddings that capture semantic meaning beyond keyword matching.

Author: Dinesh
"""

import os
import json
import pandas as pd
from typing import List, Dict, Optional

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    ST_AVAILABLE = True
except ImportError:
    ST_AVAILABLE = False


class CardVectorStore:
    """
    Vector store for credit card fact sheets.

    Creates one document per card containing structured information
    about fees, eligibility, rewards, and benefits. Supports semantic
    search with metadata filtering.
    """

    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    COLLECTION_NAME = "credit_card_facts"

    def __init__(self, persist_dir: str = None):
        """
        Initialize the vector store.

        Args:
            persist_dir: Directory for persistent ChromaDB storage.
                        If None, uses in-memory storage.
        """
        if not CHROMADB_AVAILABLE:
            raise ImportError(
                "chromadb is required. Install with: pip install chromadb"
            )

        if persist_dir:
            self.client = chromadb.PersistentClient(path=persist_dir)
        else:
            self.client = chromadb.Client()

        self.collection = None
        self._embedding_model = None

    def _get_embedding_model(self):
        """Lazy load the embedding model."""
        if self._embedding_model is None:
            if not ST_AVAILABLE:
                raise ImportError(
                    "sentence-transformers is required. "
                    "Install with: pip install sentence-transformers"
                )
            self._embedding_model = SentenceTransformer(self.EMBEDDING_MODEL)
        return self._embedding_model

    def _card_to_document(self, card: pd.Series) -> str:
        """
        Convert a card row into a structured text document.

        This document is what gets embedded and searched against.
        It contains all verified card facts.

        Args:
            card: Card data row

        Returns:
            Structured text document
        """
        doc = (
            f"Card Name: {card['card_name']}\n"
            f"Issuer: {card['issuer']}\n"
            f"Annual Fee: Rs {card['annual_fee']}\n"
            f"Category: {card.get('category', 'N/A')}\n"
            f"Reward Type: {card['reward_type']}\n"
            f"Cashback Rate: {card['cashback_rate']}%\n"
            f"Minimum Income Required: Rs {card['minimum_income']}\n"
            f"Minimum Credit Score: {card['minimum_credit_score']}\n"
            f"Travel Benefits: {card['travel_benefits']}\n"
            f"Dining Benefits: {card['dining_benefits']}\n"
            f"Fuel Benefits: {card['fuel_benefits']}\n"
            f"Lounge Access: {card['lounge_access']}\n"
            f"Welcome Bonus: {card['welcome_bonus']}\n"
            f"Eligibility: {card['eligibility']}\n"
            f"Restrictions: {card['restrictions']}\n"
            f"Description: {card['description']}"
        )
        return doc

    def _card_to_metadata(self, card: pd.Series) -> dict:
        """
        Extract metadata for ChromaDB filtering.

        Args:
            card: Card data row

        Returns:
            Metadata dictionary (must be flat key-value)
        """
        return {
            "card_id": str(card["card_id"]),
            "card_name": str(card["card_name"]),
            "issuer": str(card["issuer"]),
            "annual_fee": int(card["annual_fee"]),
            "reward_type": str(card["reward_type"]),
            "cashback_rate": float(card["cashback_rate"]),
            "minimum_income": int(card["minimum_income"]),
            "minimum_credit_score": int(card["minimum_credit_score"]),
            "category": str(card.get("category", "unknown")),
        }

    def index_cards(self, cards: pd.DataFrame) -> int:
        """
        Index all cards into the vector store.

        Creates embeddings for each card's structured document and
        stores them with metadata for filtering.

        Args:
            cards: Credit card catalog DataFrame

        Returns:
            Number of cards indexed
        """
        # Delete existing collection if it exists
        try:
            self.client.delete_collection(self.COLLECTION_NAME)
        except Exception:
            pass

        self.collection = self.client.create_collection(
            name=self.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )

        model = self._get_embedding_model()

        documents = []
        metadatas = []
        ids = []
        embeddings = []

        for _, card in cards.iterrows():
            doc = self._card_to_document(card)
            metadata = self._card_to_metadata(card)

            documents.append(doc)
            metadatas.append(metadata)
            ids.append(card["card_id"])

            # Generate embedding
            embedding = model.encode(doc).tolist()
            embeddings.append(embedding)

        # Add to collection
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids,
            embeddings=embeddings
        )

        print(f"Indexed {len(documents)} card documents into vector store")
        return len(documents)

    def search(
        self,
        query: str,
        top_k: int = 5,
        metadata_filter: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Semantic search over card documents.

        Args:
            query: Natural language search query
            top_k: Number of results to return
            metadata_filter: ChromaDB where clause for filtering
                e.g., {"reward_type": "travel"}
                e.g., {"annual_fee": {"$lte": 1000}}

        Returns:
            List of result dicts with keys:
            - card_id
            - card_name
            - document
            - similarity_score
            - metadata
        """
        if self.collection is None:
            raise ValueError("No cards indexed. Call index_cards first.")

        model = self._get_embedding_model()
        query_embedding = model.encode(query).tolist()

        # Build query arguments
        query_args = {
            "query_embeddings": [query_embedding],
            "n_results": top_k,
            "include": ["documents", "metadatas", "distances"]
        }

        if metadata_filter:
            query_args["where"] = metadata_filter

        results = self.collection.query(**query_args)

        # Format results
        formatted = []
        for i in range(len(results["ids"][0])):
            # ChromaDB returns cosine distance; convert to similarity
            distance = results["distances"][0][i]
            similarity = 1.0 - distance  # For cosine distance

            formatted.append({
                "card_id": results["ids"][0][i],
                "card_name": results["metadatas"][0][i].get("card_name", "Unknown"),
                "document": results["documents"][0][i],
                "similarity_score": round(similarity, 4),
                "metadata": results["metadatas"][0][i],
            })

        return formatted

    def search_for_customer(
        self,
        customer: dict,
        top_k: int = 5
    ) -> List[Dict]:
        """
        Build a customer-specific search query and retrieve cards.

        Constructs a natural language query from the customer's profile
        to find semantically relevant cards.

        Args:
            customer: Customer profile dictionary
            top_k: Number of results

        Returns:
            List of search results
        """
        # Build query from customer profile
        query_parts = []

        # Spending focus
        spending_map = {
            "travel_spending": "travel",
            "dining_spending": "dining",
            "fuel_spending": "fuel",
            "online_spending": "online shopping",
            "grocery_spending": "grocery",
        }

        spending_items = []
        for col, label in spending_map.items():
            if col in customer and customer[col] > 0:
                spending_items.append((customer[col], label))

        spending_items.sort(reverse=True)
        if spending_items:
            top_categories = [label for _, label in spending_items[:3]]
            query_parts.append(f"I spend heavily on {', '.join(top_categories)}")

        # Reward preference
        if "preferred_reward_type" in customer:
            query_parts.append(f"I prefer {customer['preferred_reward_type']} rewards")

        # Fee preference
        if "annual_fee_preference" in customer:
            fee_pref = customer["annual_fee_preference"]
            if fee_pref == "zero_fee":
                query_parts.append("I want no annual fee")
            elif fee_pref == "low":
                query_parts.append("I prefer low annual fees")
            elif fee_pref == "high":
                query_parts.append("I am open to high annual fees for premium benefits")

        query = ". ".join(query_parts) + "."

        return self.search(query, top_k=top_k)


# ============================================================
# Lightweight fallback for environments without ChromaDB or low RAM
# ============================================================

class SimpleKeywordRetriever:
    """
    High-performance fallback retriever using TF-IDF and keyword matching
    when ChromaDB or PyTorch/SentenceTransformers encounters memory constraints.
    """

    def __init__(self):
        self.cards = None
        self.documents = {}
        self.card_ids = []
        self.corpus = []
        self._vectorizer = None
        self._tfidf_matrix = None

    def index_cards(self, cards: pd.DataFrame) -> int:
        self.cards = cards
        self.documents = {}
        self.card_ids = []
        self.corpus = []
        
        for _, card in cards.iterrows():
            doc = (
                f"Card: {card['card_name']}. Issuer: {card['issuer']}. "
                f"Reward Type: {card['reward_type']}. Annual Fee: Rs. {card.get('annual_fee', 0)}. "
                f"Benefits: {card.get('description', '')} "
                f"{card.get('travel_benefits', '')} {card.get('dining_benefits', '')} "
                f"{card.get('fuel_benefits', '')}"
            )
            self.documents[card["card_id"]] = {
                "text": doc,
                "card": card.to_dict()
            }
            self.card_ids.append(card["card_id"])
            self.corpus.append(doc)

        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            self._vectorizer = TfidfVectorizer(stop_words='english')
            self._tfidf_matrix = self._vectorizer.fit_transform(self.corpus)
        except Exception:
            self._vectorizer = None
            self._tfidf_matrix = None

        return len(self.documents)

    def search(self, query: str, top_k: int = 5, metadata_filter=None) -> List[Dict]:
        if not self.documents:
            return []

        scores = {}
        if self._vectorizer is not None and self._tfidf_matrix is not None:
            try:
                from sklearn.metrics.pairwise import cosine_similarity
                query_vec = self._vectorizer.transform([query])
                sims = cosine_similarity(query_vec, self._tfidf_matrix)[0]
                for idx, card_id in enumerate(self.card_ids):
                    scores[card_id] = float(sims[idx])
            except Exception:
                pass

        if not scores:
            query_terms = query.lower().split()
            for card_id, data in self.documents.items():
                score = sum(1 for term in query_terms if term in data["text"].lower())
                scores[card_id] = score / max(len(query_terms), 1)

        if metadata_filter:
            if any(isinstance(value, dict) for value in metadata_filter.values()):
                raise ValueError("Keyword retriever supports equality filters only")
            scores = {card_id: score for card_id, score in scores.items()
                      if all(self.documents[card_id]["card"].get(key) == value
                             for key, value in metadata_filter.items())}
        ranked = sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:top_k]

        results = []
        for card_id, score in ranked:
            card = self.documents[card_id]["card"]
            results.append({
                "card_id": card_id,
                "card_name": card.get("card_name", "Unknown"),
                "document": self.documents[card_id]["text"][:500],
                "similarity_score": round(max(0.0, score), 4),
                "metadata": {
                    "card_id": card_id,
                    "card_name": card.get("card_name", ""),
                    "annual_fee": card.get("annual_fee", 0),
                    "reward_type": card.get("reward_type", ""),
                },
            })

        return results

    def search_for_customer(self, customer: dict, top_k: int = 5) -> List[Dict]:
        query_parts = []
        spending_map = {
            "travel_spending": "travel flight lounge",
            "dining_spending": "dining restaurant food delivery",
            "fuel_spending": "fuel petrol surcharge",
            "online_spending": "online shopping amazon flipkart",
            "grocery_spending": "grocery supermarket",
        }

        for col, label in spending_map.items():
            if col in customer and customer[col] > 0:
                query_parts.append(f"high {label} spending")

        if "preferred_reward_type" in customer:
            query_parts.append(f"{customer['preferred_reward_type']} rewards cashback")

        if "annual_fee_preference" in customer:
            fee_pref = customer["annual_fee_preference"]
            if fee_pref == "zero_fee":
                query_parts.append("zero annual fee lifetime free")
            elif fee_pref == "low":
                query_parts.append("low annual fee affordable")
            elif fee_pref == "high":
                query_parts.append("premium lifestyle luxury travel lounge")

        query = " ".join(query_parts)
        return self.search(query, top_k=top_k)


def get_retriever(persist_dir: str = None) -> object:
    """
    Factory function to get the best available retriever.
    Gracefully falls back to TF-IDF retriever if ChromaDB or PyTorch encounters
    memory limitations (e.g. OS error 1455).
    """
    if CHROMADB_AVAILABLE and ST_AVAILABLE:
        try:
            return CardVectorStore(persist_dir=persist_dir)
        except Exception as e:
            print(f"INFO: ChromaDB initialization error ({e}). Falling back to TF-IDF retriever.")
            return SimpleKeywordRetriever()
    else:
        return SimpleKeywordRetriever()
