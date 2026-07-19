"""
RAG-based College Enquiry Chatbot.

Architecture:
  1. Query comes in (text or transcribed voice)
  2. Intent detection (classify topic)
  3. Retrieve relevant knowledge chunks from ChromaDB (vector store)
  4. Build augmented prompt with retrieved context
  5. Send to LLM (Ollama/llama3 or fallback to rule-based)
  6. Return response with text and optionally synthesized speech

Supports:
  - 15+ college topics
  - Multi-language (via detection + translation)
  - Conversation history (stored in MongoDB)
  - Voice input (Whisper) and output (gTTS)
"""
import logging
import os
from datetime import datetime, timezone
from typing import Optional

logger = logging.getLogger(__name__)

# Optional imports with graceful fallback
try:
    import chromadb
    from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    logger.warning("ChromaDB not available. RAG chatbot using rule-based fallback.")

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False


# ─── Knowledge Base ──────────────────────────────────────────────────────────

KNOWLEDGE_BASE = {
    "admissions": [
        ("What is the admission process?",
         "Admissions open every June-July. Candidates must apply online at our portal, "
         "submit required documents (10th, 12th marksheets, ID proof), and appear for "
         "the entrance test or submit JEE/state CET scores. Merit-based selection is "
         "done after document verification."),
        ("What documents are required for admission?",
         "Required documents: 10th and 12th marksheets, transfer certificate, migration "
         "certificate, character certificate, 4 passport photos, Aadhaar card, "
         "category certificate (if applicable), and domicile certificate."),
    ],
    "courses": [
        ("What courses are offered?",
         "We offer B.Tech in CSE, ECE, ME, CE, EEE; M.Tech in CSE and VLSI; BCA, MCA; "
         "MBA; and PhD programs across 8 departments."),
        ("What is the duration of B.Tech?",
         "B.Tech is a 4-year (8-semester) undergraduate program."),
    ],
    "fees": [
        ("What is the fee structure?",
         "B.Tech tuition fee is approximately ₹85,000/year. Hostel: ₹60,000/year. "
         "Total annual cost including all fees is around ₹1,50,000. "
         "Scholarships are available for meritorious and economically weaker students."),
        ("Are there any scholarships available?",
         "Yes! We offer merit scholarships (top 10% students get 25-50% fee waiver), "
         "government scholarships (SC/ST/OBC), sports scholarships, and need-based "
         "financial assistance. Contact the scholarship cell for details."),
    ],
    "timetable": [
        ("How can I view my timetable?",
         "Log in to the student portal, go to Academic > Timetable. Your weekly "
         "class schedule is displayed with subject, teacher, time, and room details."),
    ],
    "examination": [
        ("When are examinations held?",
         "End-semester exams are held in November-December (odd sem) and April-May "
         "(even sem). Internal exams are conducted twice per semester. "
         "Exact dates are published on the exam portal 30 days in advance."),
        ("How is grading done?",
         "Grading: A+ (90-100, 10 SGPA), A (80-89, 9), B (70-79, 8), C (60-69, 7), "
         "D (50-59, 6), E (40-49, 5), F (Below 40, fail). "
         "Internal: 30%, End-semester: 70%."),
    ],
    "library": [
        ("What are the library timings?",
         "Central library is open Monday-Saturday, 8:00 AM - 8:00 PM. "
         "Digital library resources are available 24/7 online."),
        ("How many books can I borrow?",
         "Students can borrow up to 4 books for 14 days. "
         "Late fee: ₹2/day per book after due date."),
    ],
    "hostel": [
        ("Is hostel facility available?",
         "Yes, separate hostels for boys and girls with 24/7 security, "
         "WiFi, mess facility, laundry, and common rooms. "
         "Apply through the hostel portal before June 30 for new admissions."),
    ],
    "placement": [
        ("What is the placement record?",
         "Our placement rate is 85%+ with 150+ companies visiting annually. "
         "Top recruiters include TCS, Infosys, Wipro, Accenture, Amazon, and "
         "several core engineering companies. Highest package: ₹24 LPA."),
        ("Who can sit for placements?",
         "Students with CGPA ≥ 6.0, no active backlogs, and 75%+ attendance are "
         "eligible. Specific companies may have additional criteria."),
    ],
    "transport": [
        ("Does the college provide bus facility?",
         "Yes, college buses cover 20+ routes covering the city and surrounding areas. "
         "Monthly pass: ₹1,200. Contact the transport office for route details."),
    ],
    "general": [
        ("What are the college timings?",
         "College timings: Monday-Friday 8:30 AM - 4:30 PM, Saturday 8:30 AM - 1:30 PM. "
         "Administrative office: 9:00 AM - 5:00 PM on working days."),
        ("Where is the college located?",
         "Our college is located at [College Address]. "
         "Nearest metro/bus stop: [Stop Name]. GPS: [coordinates]"),
    ],
}


class RagChatbot:
    """
    Retrieval-Augmented Generation chatbot for college enquiries.
    Falls back to rule-based matching when LLM is unavailable.
    """

    def __init__(self, knowledge_dir: str = "ai_models/knowledge"):
        self.knowledge_dir = knowledge_dir
        self.collection = None
        self.ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model_name = os.getenv("OLLAMA_MODEL", "llama3")
        self._init_vector_store()

    def _init_vector_store(self) -> None:
        """Initialize ChromaDB vector store and populate with knowledge base."""
        if not CHROMA_AVAILABLE:
            return

        try:
            os.makedirs(self.knowledge_dir, exist_ok=True)
            client = chromadb.PersistentClient(path=self.knowledge_dir)
            emb_fn = SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )
            self.collection = client.get_or_create_collection(
                name="college_knowledge",
                embedding_function=emb_fn,
                metadata={"hnsw:space": "cosine"},
            )

            # Populate if empty
            if self.collection.count() == 0:
                self._populate_knowledge_base()
                logger.info("Populated ChromaDB with college knowledge base.")
        except Exception as e:
            logger.error(f"ChromaDB init error: {e}")
            self.collection = None

    def _populate_knowledge_base(self) -> None:
        """Insert all Q&A pairs into the vector store."""
        docs, ids, metas = [], [], []
        for idx, (category, qa_pairs) in enumerate(KNOWLEDGE_BASE.items()):
            for q_idx, (question, answer) in enumerate(qa_pairs):
                doc_id = f"{category}_{q_idx}"
                docs.append(f"Q: {question}\nA: {answer}")
                ids.append(doc_id)
                metas.append({"category": category, "question": question})

        if docs:
            self.collection.add(documents=docs, ids=ids, metadatas=metas)

    async def add_qa(self, question: str, answer: str, category: str = "general") -> None:
        """Admin API: add new Q&A to the knowledge base."""
        if self.collection:
            import uuid
            doc_id = str(uuid.uuid4())
            self.collection.add(
                documents=[f"Q: {question}\nA: {answer}"],
                ids=[doc_id],
                metadatas=[{"category": category, "question": question}],
            )

    # ─── Main Chat ────────────────────────────────────────────────────────────

    async def chat(
        self,
        user_message: str,
        session_history: list[dict] | None = None,
        language: str = "en",
    ) -> dict:
        """
        Process a user message and return a chatbot response.

        Returns:
            {
                "response": str,
                "intent": str,
                "confidence": float,
                "sources": list[str],
                "suggestions": list[str],   # follow-up question suggestions
            }
        """
        session_history = session_history or []

        # Retrieve relevant context
        context_docs = self._retrieve(user_message)

        # Try LLM first, fall back to rule-based
        if await self._is_ollama_available():
            response_text = await self._llm_respond(user_message, context_docs, session_history)
        else:
            response_text = self._rule_based_respond(user_message, context_docs)

        intent = self._detect_intent(user_message)
        suggestions = self._generate_suggestions(intent)

        return {
            "response": response_text,
            "intent": intent,
            "confidence": 0.90 if context_docs else 0.60,
            "sources": [doc["category"] for doc in context_docs],
            "suggestions": suggestions,
        }

    def _retrieve(self, query: str, n_results: int = 3) -> list[dict]:
        """Retrieve top-k relevant documents from the vector store."""
        if not self.collection:
            return self._rule_based_retrieve(query)

        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=min(n_results, self.collection.count()),
                include=["documents", "metadatas", "distances"],
            )
            docs = []
            for doc, meta, dist in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
            ):
                if dist < 0.7:  # cosine distance threshold
                    docs.append({
                        "content": doc,
                        "category": meta.get("category", "general"),
                        "relevance": round(1 - dist, 3),
                    })
            return docs
        except Exception as e:
            logger.error(f"Retrieval error: {e}")
            return self._rule_based_retrieve(query)

    def _rule_based_retrieve(self, query: str) -> list[dict]:
        """Keyword-based fallback retrieval."""
        query_lower = query.lower()
        matches = []
        for category, qa_pairs in KNOWLEDGE_BASE.items():
            for question, answer in qa_pairs:
                q_words = set(question.lower().split())
                q_words.update(set(answer.lower().split()[:20]))
                query_words = set(query_lower.split())
                overlap = len(q_words & query_words)
                if overlap >= 2:
                    matches.append({
                        "content": f"Q: {question}\nA: {answer}",
                        "category": category,
                        "relevance": overlap / len(query_words),
                    })
        matches.sort(key=lambda x: x["relevance"], reverse=True)
        return matches[:3]

    async def _llm_respond(
        self, query: str, context_docs: list[dict], history: list[dict]
    ) -> str:
        """Send augmented prompt to Ollama LLM."""
        if not HTTPX_AVAILABLE:
            return self._rule_based_respond(query, context_docs)

        context_text = "\n\n".join([d["content"] for d in context_docs])
        history_text = "\n".join(
            [f"{m['role'].capitalize()}: {m['content']}" for m in history[-4:]]
        )

        system_prompt = (
            "You are a helpful college information assistant. "
            "Answer questions about the college using the provided context. "
            "Be concise, accurate, and friendly. "
            "If the answer is not in the context, say you'll connect them with the admin."
        )

        prompt = f"""Context:
{context_text}

Conversation History:
{history_text}

Student Question: {query}

Answer:"""

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(
                    f"{self.ollama_url}/api/generate",
                    json={
                        "model": self.model_name,
                        "prompt": prompt,
                        "system": system_prompt,
                        "stream": False,
                        "options": {"temperature": 0.3, "num_predict": 300},
                    },
                )
                resp.raise_for_status()
                return resp.json().get("response", "").strip()
        except Exception as e:
            logger.warning(f"Ollama unavailable ({e}), using rule-based response.")
            return self._rule_based_respond(query, context_docs)

    def _rule_based_respond(self, query: str, context_docs: list[dict]) -> str:
        """Generate response from retrieved documents (no LLM)."""
        if not context_docs:
            return (
                "I'm sorry, I couldn't find specific information about your query. "
                "Please contact the admin office or call our helpline for assistance. "
                "You can also email us at info@college.edu."
            )

        best_doc = context_docs[0]["content"]
        # Extract the answer part
        if "\nA: " in best_doc:
            answer = best_doc.split("\nA: ", 1)[1]
        else:
            answer = best_doc

        return answer

    async def _is_ollama_available(self) -> bool:
        """Check if Ollama server is reachable."""
        if not HTTPX_AVAILABLE:
            return False
        try:
            async with httpx.AsyncClient(timeout=3) as client:
                resp = await client.get(f"{self.ollama_url}/api/tags")
                return resp.status_code == 200
        except Exception:
            return False

    def _detect_intent(self, query: str) -> str:
        """Simple keyword-based intent detection."""
        query_lower = query.lower()
        intent_keywords = {
            "admissions": ["admission", "apply", "enroll", "entrance", "join"],
            "fees": ["fee", "cost", "payment", "scholarship", "finance"],
            "courses": ["course", "program", "degree", "branch", "subject"],
            "timetable": ["timetable", "schedule", "class", "timing"],
            "examination": ["exam", "test", "result", "grade", "marks"],
            "library": ["library", "book", "issue", "borrow"],
            "hostel": ["hostel", "accommodation", "room", "dormitory"],
            "placement": ["placement", "job", "company", "package", "recruit"],
            "transport": ["bus", "transport", "route", "vehicle"],
        }
        for intent, keywords in intent_keywords.items():
            if any(kw in query_lower for kw in keywords):
                return intent
        return "general"

    def _generate_suggestions(self, intent: str) -> list[str]:
        """Generate follow-up question suggestions based on intent."""
        suggestions_map = {
            "admissions": [
                "What documents are required?",
                "What is the last date for applications?",
                "Are there entrance exams?",
            ],
            "fees": [
                "Are there any scholarships?",
                "What is the payment mode?",
                "Is there an EMI option?",
            ],
            "courses": [
                "What are the eligibility criteria?",
                "What subjects are in the curriculum?",
                "What is the placement record for this course?",
            ],
            "placement": [
                "Who are the top recruiters?",
                "What is the average package?",
                "How do I register for placement?",
            ],
        }
        return suggestions_map.get(intent, [
            "Tell me about admissions",
            "What courses are available?",
            "What is the fee structure?",
        ])


# Global singleton
chatbot = RagChatbot()
