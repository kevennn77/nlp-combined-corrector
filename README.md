# nlp-combined-corrector

> **Two-layer text correction: classical NLP pipeline + neural seq2seq/T5, in dual Flask apps**

A post-course self-development project (June 2025 – January 2026), consolidating and extending my earlier
[nlp-grammar-spell-checker](https://github.com/kevennn77/nlp-grammar-spell-checker) project into a single
two-layer text correction pipeline — ~4.1k lines of Python across two correction engines, a Flask web
app, and an 8-file test suite.

## Architecture

Text is corrected in two complementary layers behind a Flask app:

### Layer 1 — Classical NLP (`layer1/`)

- **`spelling_checker.py`** (`EnhancedSpellingChecker`) — SymSpell lookup against a frequency dictionary
  (`frequency_dictionary_clean.txt`) with edit-distance suggestions, phonetic matching via Metaphone
  (`jellyfish`), and context-aware ranking of candidates using a trigram language model.
- **`grammar_checker.py`** (`EnhancedGrammarChecker`) — rule-based pattern corrections, a
  Laplace-smoothed n-gram language model, homophone detection, and Stanford CoreNLP dependency
  parsing for deep grammar analysis.

### Layer 2 — Neural (`layer2/`)

- **`ai_corrector.py`** — `T5GrammarCorrector` (fine-tuned T5 via Hugging Face Transformers on
  PyTorch, with MPS support on Apple Silicon) and `Seq2SeqCorrector` (TensorFlow/Keras), both with
  graceful fallback when the libraries or model weights are unavailable.
- **`keras_models.py`** — custom Keras seq2seq architecture: GRU encoder-decoder with an attention
  mechanism.
- **`tokenizer_utils.py`** — custom tokenizer utilities for the seq2seq pipeline.

### Web apps

- **`app.py`** — the primary Flask entry point. Quick check runs Layer 1 only; deep check runs
  Layer 1 and escalates to Layer 2 when corrections are low-confidence or the sentence structure is
  complex, then merges the results from both layers.
- **`app2.py`** — an earlier commented-out iteration of the same pipeline, kept as a design
  reference (it is a no-op if executed).
- **`config.py`** — tunables for both layers (thresholds, CoreNLP URL, server settings).

## Repository layout

| Path | Contents |
| --- | --- |
| `app.py`, `app2.py`, `config.py` | Flask apps + configuration |
| `layer1/` | Classical spelling & grammar checkers |
| `layer2/` | T5 / Keras seq2seq correctors, Keras model classes, tokenizer utilities |
| `tests/` | 8 test files (~1.2k LOC): unit tests per layer, integration tests, and live smoke scripts |
| `notebooks/` | Training pipelines: seq2seq data prep, seq2seq training, T5 preprocessing, T5 fine-tuning |
| `scripts/` | `prepare_spelling_dict.py` — rebuilds the frequency dictionary from spelling corpora |
| `models/` | Small artifacts: trigram LM, seq2seq tokenizer, T5 tokenizer/config |
| `static/`, `templates/` | Frontend assets for the Flask app |
| `frequency_dictionary_clean.txt` | SymSpell frequency dictionary (564K) |

## Setup

**Prerequisites:** Python 3.8+, Java 8+ (for Stanford CoreNLP), ~8GB RAM recommended.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

NLTK resources (`punkt`) download automatically on first run.

### Stanford CoreNLP (downloaded separately, ~35MB)

The distribution is not included in this repo. Download it into the project root and start the
server (used by the deep grammar checker):

```bash
curl -LO https://nlp.stanford.edu/software/stanford-corenlp-4.5.10.zip
unzip stanford-corenlp-4.5.10.zip
./start_corenlp.sh   # starts CoreNLP on http://127.0.0.1:9002
```

## Running the apps

```bash
python app.py        # primary app on http://127.0.0.1:5000
```

Endpoints:

| Route | Method | Purpose |
| --- | --- | --- |
| `/` | GET | Web UI |
| `/check` | POST | Quick check (Layer 1: spelling → grammar) |
| `/deepcheck` | POST | Deep check (Layer 1 + Layer 2 escalation and merge) |
| `/status` | GET | Which checkers and AI models are loaded/available |

`python app2.py` is a no-op — it is the earlier, fully commented-out draft kept for reference.

### Model weights

Trained neural weights are not included (repo size). The app degrades gracefully to Layer 1
without them. To enable Layer 2:

- drop the fine-tuned T5 weights into `models/t5_grammar_spelling_model/` (tokenizer/config already
  included), and/or
- drop the trained seq2seq model at `models/seq2seq_model.keras`.

Training pipelines for both are in `notebooks/`.

### Training data (not included, ~7.6MB raw)

`layer1` n-gram training and the notebooks expect corpora under `data/`:

- **Grammar:** CoNLL-2014, FCE, JFLEG (test + validation), Lang-8
- **Spelling:** Aspell test set (`aspell.dat`, `missp.dat`), Google-10000 English, SCOWL word
  lists, Wikipedia misspellings

## Tests

```bash
pytest tests/
```

The unit/integration tests run standalone. `tests/test_app_combined.py` and
`tests/test_deep_check_paragraph.py` are live smoke scripts — start the Flask server (and provide
model weights) to exercise the full two-layer flow.

## Related project

This repo consolidates and extends my earlier
[nlp-grammar-spell-checker](https://github.com/kevennn77/nlp-grammar-spell-checker); Layer 1 here is
the combined classical pipeline, with the neural Layer 2 added on top.
