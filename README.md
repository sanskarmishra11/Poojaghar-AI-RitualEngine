# Poojaghar — AI Ritual Guidance Engine

The core recommendation/generation engine for **Poojaghar**, an AI-powered Festival & Ritual Assistant. Given a ritual name and regional tradition, it returns step-by-step puja instructions, a personalized samagri (items) checklist, and the primary mantra — with a festival calendar layer on top.

🔗 Live product reference: https://poojaghar-719369704160.asia-southeast1.run.app

## Use Case

This is the **AI/backend logic subcomponent** of Poojaghar — the "brain" that:

- Resolves free-text ritual names (fuzzy matching) to a structured knowledge base
- Returns region-specific variations of the same ritual (e.g. Ganesh Puja performed the Marathi way vs. a generic pan-Indian way)
- Generates a samagri list personalized to the ritual and region
- Maps festivals to their auspicious dates and linked rituals
- Includes an extension stub (`generate_with_llm_stub`) showing how this would plug into an LLM (e.g. Claude/GPT) for rituals outside the static knowledge base

## Tech Stack

- Python 3.10+
- Rule-based / retrieval knowledge engine (JSON-backed)
- `difflib` for fuzzy text matching
- `pytest` for unit testing
- Designed with a clear extension point for LLM-based generation (RAG-ready)

## Project Structure

```
Poojaghar-AI-RitualEngine/
├── ritual_engine/
│   ├── __init__.py
│   └── engine.py          # Core RitualEngine class
├── data/
│   ├── rituals.json         # Ritual knowledge base (steps, samagri, mantras, by region)
│   └── festivals.json       # Festival calendar with auspicious dates
├── tests/
│   └── test_engine.py       # Unit tests (pytest)
├── cli.py                  # CLI demo entrypoint
├── requirements.txt
└── README.md
```

## Usage

```bash
git clone https://github.com/sanskarmishra11/Poojaghar-AI-RitualEngine.git
cd Poojaghar-AI-RitualEngine
pip install -r requirements.txt

# List all rituals in the knowledge base
python cli.py list

# Get a full ritual guide (default region)
python cli.py guide "Satyanarayan Katha"

# Get a region-specific variant
python cli.py guide "Ganesh Puja" --region marathi

# See upcoming festivals
python cli.py upcoming

# Get a festival + its linked ritual guide
python cli.py festival "Ganesh Chaturthi"
```

### As a library

```python
from ritual_engine import RitualEngine

engine = RitualEngine()
guide = engine.get_ritual_guide("Ganesh Puja", region="marathi")
print(guide["steps"])
print(guide["samagri"])
```

## Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Design Notes

- The engine is **data-driven**: adding a new ritual or region only requires editing `data/rituals.json`, no code changes.
- Fuzzy matching (`_resolve_key`) means users can type "ganesh puja", "Ganesh Puja", or minor misspellings and still get a match.
- `generate_with_llm_stub` marks the seam where this static knowledge base would be swapped for/augmented with a live LLM call — useful for rituals not yet catalogued.

## Part of the Poojaghar Ecosystem

1. Poojaghar-UI-UX — Frontend design system
2. **Poojaghar-AI-RitualEngine** (this repo) — AI/rule-based ritual guidance engine
3. Poojaghar-Security-Auth — Authentication & Panditji verification
4. Poojaghar-VideoCall-Booking — Real-time video booking system
5. Poojaghar-Mantra-AudioEngine — TTS & pronunciation scoring
6. Poojaghar-Analytics-BusinessDashboard — Business & revenue analytics

## Author

Sanskar Mishra
