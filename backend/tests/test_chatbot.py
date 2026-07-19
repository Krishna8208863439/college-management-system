"""Tests for RAG chatbot module."""
import pytest
from app.ai.chatbot.rag_chatbot import RagChatbot, KNOWLEDGE_BASE


@pytest.fixture
def bot(tmp_path):
    """Fresh chatbot with temp knowledge directory."""
    return RagChatbot(knowledge_dir=str(tmp_path / "knowledge"))


def test_knowledge_base_not_empty():
    assert len(KNOWLEDGE_BASE) >= 8
    for category, pairs in KNOWLEDGE_BASE.items():
        assert len(pairs) >= 1
        for q, a in pairs:
            assert len(q) > 0
            assert len(a) > 0


def test_detect_intent_admissions(bot):
    assert bot._detect_intent("how to apply for admission") == "admissions"
    assert bot._detect_intent("enrollment process") == "admissions"


def test_detect_intent_fees(bot):
    assert bot._detect_intent("what is the fee structure") == "fees"
    assert bot._detect_intent("scholarship available") == "fees"


def test_detect_intent_placement(bot):
    assert bot._detect_intent("placement drive companies") == "placement"
    assert bot._detect_intent("job package salary") == "placement"


def test_detect_intent_general(bot):
    assert bot._detect_intent("hello there") == "general"


def test_generate_suggestions_fees(bot):
    suggestions = bot._generate_suggestions("fees")
    assert len(suggestions) >= 2
    assert all(isinstance(s, str) for s in suggestions)


def test_rule_based_retrieve(bot):
    docs = bot._rule_based_retrieve("admission process documents")
    assert isinstance(docs, list)
    if docs:
        assert "content" in docs[0]
        assert "category" in docs[0]
        assert "relevance" in docs[0]


def test_rule_based_respond_with_docs(bot):
    docs = [{"content": "Q: What is the fee?\nA: The fee is ₹85,000.", "category": "fees"}]
    response = bot._rule_based_respond("fee structure", docs)
    assert "₹85,000" in response or "fee" in response.lower()


def test_rule_based_respond_no_docs(bot):
    response = bot._rule_based_respond("some unknown query", [])
    assert "sorry" in response.lower() or "contact" in response.lower()


@pytest.mark.asyncio
async def test_chat_returns_response(bot):
    result = await bot.chat("What courses are offered?")
    assert isinstance(result, dict)
    assert "response" in result
    assert len(result["response"]) > 10
    assert "intent" in result
    assert "suggestions" in result
    assert isinstance(result["suggestions"], list)


@pytest.mark.asyncio
async def test_chat_admissions_query(bot):
    result = await bot.chat("How do I apply for admission?")
    assert result["intent"] == "admissions"
    assert len(result["response"]) > 20


@pytest.mark.asyncio
async def test_chat_with_history(bot):
    history = [
        {"role": "user", "content": "What courses do you offer?"},
        {"role": "assistant", "content": "We offer B.Tech, M.Tech, MBA..."},
    ]
    result = await bot.chat("What about fee structure?", session_history=history)
    assert "response" in result
    assert len(result["response"]) > 10


@pytest.mark.asyncio
async def test_add_qa(bot):
    await bot.add_qa(
        question="What is the canteen timing?",
        answer="Canteen is open 8 AM to 8 PM.",
        category="general"
    )
    # After adding, should be retrievable
    result = await bot.chat("canteen timing")
    assert "response" in result
