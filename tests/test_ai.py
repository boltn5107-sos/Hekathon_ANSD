import pytest
from src.ai.assistant import answer_question, get_data_sources


def test_answer_question_population():
    result = answer_question("Quelle region a la plus forte population ?")
    assert result["answer"] is not None


def test_answer_question_chomage():
    result = answer_question("Quel est le taux de chomage a Dakar ?")
    assert result["answer"] is not None


def test_answer_question_comparison():
    result = answer_question("Comparaison Dakar vs Thies")
    assert result["answer"] is not None
    assert "Dakar" in result["answer"]


def test_answer_question_unknown():
    result = answer_question("blablabla")
    assert result["answer"] is not None


def test_get_data_sources():
    sources = get_data_sources()
    assert len(sources) == 5
    assert any(s["name"] == "population" for s in sources)
