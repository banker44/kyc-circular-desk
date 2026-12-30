# 🤖 KYC Circular Desk

A training robot for bank staff. It answers questions on the **Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025** (RBI/DOR/2025-26/169, updated as on 27 November 2026) and shows the exact paragraph behind every answer.

Built by **Pushpraj Singh**, author of *Python for Bankers and Finance Professionals*, as a demonstration of what a banker can build with Python.

## How it works

A LangChain (LCEL) pipeline in `engine.py`:

1. **Split**: a mixed question ("What is a small account and who won the World Cup?") becomes separate parts.
2. **Route**: each part is classified: on the circular, partly on it, other banking topics, general knowledge, small talk, silly, misuse, personal data, prompt injection, code or gibberish.
3. **Retrieve**: a BM25 retriever (`CircularRetriever`, a LangChain `BaseRetriever`) searches the paragraph-level pieces of the Direction, together with plain-language answer cards written from it.
4. **Compose**: the reply gives a plain-language answer and quotes the paragraph it rests on.

No language model writes the answers, so the desk cannot invent a rule.

## Files

| File | What it is |
|---|---|
| `app.py` | Streamlit interface |
| `engine.py` | Router, retriever and LangChain pipeline |
| `data/kyc_chunks.json` | The Direction, split into paragraph-level pieces with references |
| `data/answer_cards.py` | Answer cards, each citing its paragraph |
| `data/make_kb.py` | Script that built `kyc_chunks.json` from the official text |
| `tests/battery.py`, `tests/run_battery.py` | 240+ test questions: genuine, typos, Hindi, silly, off-topic, rude, misuse, mixed |

Run the tests with `python tests/run_battery.py`. Run the app with `streamlit run app.py`.

## Disclaimer

Training aid only, not legal advice. Always check the current official text on rbi.org.in and your bank's KYC policy. Do not enter real customer data.
