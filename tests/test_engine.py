import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ritual_engine import RitualEngine
from ritual_engine.engine import RitualNotFoundError


@pytest.fixture
def engine():
    return RitualEngine()


def test_list_rituals_not_empty(engine):
    rituals = engine.list_rituals()
    assert len(rituals) > 0
    assert all("key" in r and "name" in r for r in rituals)


def test_get_ritual_guide_default_region(engine):
    guide = engine.get_ritual_guide("Ganesh Puja")
    assert guide["ritual"] == "Ganesh Puja"
    assert len(guide["steps"]) > 0
    assert len(guide["samagri"]) > 0
    assert "mantra" in guide


def test_get_ritual_guide_specific_region(engine):
    guide = engine.get_ritual_guide("Ganesh Puja", region="marathi")
    assert guide["region"] == "marathi"
    assert "Modaks" in " ".join(guide["samagri"])


def test_get_ritual_guide_fuzzy_match(engine):
    guide = engine.get_ritual_guide("ganesh puja")  # lowercase, no exact key match needed
    assert guide["ritual"] == "Ganesh Puja"


def test_unknown_ritual_raises(engine):
    with pytest.raises(RitualNotFoundError):
        engine.get_ritual_guide("Some Totally Unknown Ritual Xyz")


def test_samagri_list_shortcut(engine):
    items = engine.get_samagri_list("Lakshmi Puja")
    assert isinstance(items, list)
    assert len(items) > 0


def test_upcoming_festivals(engine):
    festivals = engine.upcoming_festivals(limit=3)
    assert len(festivals) <= 3
    for f in festivals:
        assert "name" in f and "date" in f


def test_festival_with_linked_ritual(engine):
    result = engine.festival_with_ritual("Ganesh Chaturthi")
    assert result["festival"] == "Ganesh Chaturthi"
    assert result["ritual_guide"] is not None
    assert result["ritual_guide"]["ritual"] == "Ganesh Puja"


def test_festival_without_linked_ritual(engine):
    result = engine.festival_with_ritual("Guru Purnima")
    assert result["ritual_guide"] is None
