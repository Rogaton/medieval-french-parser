# Medieval French Neural-Symbolic Dependency Parser

**Hybrid dependency parser for Old French (842-1400 CE) combining neural parsing with Prolog-based grammatical validation**

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)

> Neural-symbolic architecture for medieval French, combining state-of-the-art neural NLP with symbolic grammar validation based on Old French linguistic rules.

---

## Overview

This parser extends the neural-symbolic hybrid architecture proven successful in the [Coptic dependency parser](https://github.com/Rogaton/coptic-dependency-parser) and [Old Slavonic parser](https://github.com/Rogaton/oldslavnet-modernized) to medieval French.

**Architecture:**
- **Neural Component**: DiaParser (biaffine attention) trained on UD Old French SRCMF
- **Symbolic Component**: Prolog rules for Old French grammar validation
  - V2 word order constraints
  - Two-case system (subject/oblique)
  - Clitic positioning (Tobler-Mussafia law)
  - Agreement patterns
  - Negation licensing

---

## Features

✨ **Neural + Symbolic Hybrid**
- Catches parser hallucinations with explicit grammatical rules
- Leverages 150+ years of Old French philological scholarship
- Automatically corrects common parsing errors

🏰 **Medieval French Linguistic Coverage**
- Period: Old French (842-ca. 1400 CE)
- Two-case system validation
- V2 word order in main clauses
- Clitic pronoun positioning
- Bipartite negation (ne...pas/mie/point)
- Past participle agreement

📚 **Trained on SRCMF**
- UD Old French SRCMF corpus (PROFITEROLE project)
- ~14MB training data
- Universal Dependencies format

---

## Installation

### Prerequisites

- **Python 3.9 or higher**
- **SWI-Prolog** (for grammatical validation)

### Quick Start

1. **Clone the repository:**

```bash
git clone https://github.com/Rogaton/medieval-french-parser.git
cd medieval-french-parser
```

2. **Create virtual environment:**

```bash
python3.9 -m venv .venv
source .venv/bin/activate  # On Linux/macOS
# .venv\Scripts\activate  # On Windows
```

3. **Install dependencies:**

```bash
pip install -r requirements.txt
```

4. **Install SWI-Prolog:**

```bash
# Ubuntu/Debian:
sudo apt install swi-prolog

# macOS:
brew install swi-prolog

# Then install Python bindings:
pip install pyswip
```

---

## Usage

### Command Line

```bash
python oldfrench_parser.py \
  --input path/to/input.conllu \
  --output path/to/output.conllu \
  --validate  # Enable Prolog validation
```

### Python API

```python
from oldfrench_parser import OldFrenchParser

# Initialize parser with Prolog validation
parser = OldFrenchParser(use_prolog=True)

# Parse Old French text
text = "En l'an mil et deus cens fu l'estoire"  # "In the year 1200 was the story"
result = parser.parse(text)

# Access parsed data
for sentence in result['sentences']:
    for word in sentence:
        print(f"{word['text']}\t{word['lemma']}\t{word['upos']}\t{word['deprel']}")
```

---

## Training Your Own Model

### 1. Data Preparation

The UD Old French SRCMF corpus is included in `data/UD_Old_French-SRCMF/`:

```bash
ls data/UD_Old_French-SRCMF/
# fro_profiterole-ud-train.conllu  (14MB)
# fro_profiterole-ud-dev.conllu    (1.7MB)
# fro_profiterole-ud-test.conllu   (1.7MB)
```

### 2. Train DiaParser Model

```bash
python scripts/train_diaparser.py \
  --train data/UD_Old_French-SRCMF/fro_profiterole-ud-train.conllu \
  --dev data/UD_Old_French-SRCMF/fro_profiterole-ud-dev.conllu \
  --test data/UD_Old_French-SRCMF/fro_profiterole-ud-test.conllu \
  --output data/models/oldfrench_parser
```

**Target Performance** (based on HOPS benchmarks):
- UAS: ~92-93%
- LAS: ~90-91%

Training takes ~3-4 hours on CPU for 100 epochs.

---

## Architecture

### Neural Component (DiaParser)

- **Tokenizer**: Character-based or pretrained
- **Embeddings**: FastText or CamemBERT-finetuned
- **Parser**: Biaffine attention dependency parser

### Symbolic Component (Prolog)

Validates and corrects neural output using Old French grammatical rules:

#### Core Validation Rules:

**1. V2 Word Order**
```prolog
% Verb must be in second position in main clauses (excluding subordinates)
validate_v2(Sentence) :-
    is_main_clause(Sentence),
    find_finite_verb(Sentence, VerbPos),
    (VerbPos = 2 -> true ; report_v2_violation(Sentence)).
```

**2. Two-Case System**
```prolog
% Subject case for nsubj, oblique for everything else
validate_case(Word, Deprel) :-
    get_feature(Word, 'Case', Case),
    (Deprel = 'nsubj' -> Case = 'Nom' ; Case = 'Obl').
```

**3. Clitic Positioning (Tobler-Mussafia)**
```prolog
% No sentence-initial clitics in main clauses
validate_clitic_position(Sentence) :-
    \+ (first_word(Sentence, Word), is_clitic(Word), is_main_clause(Sentence)).
```

**4. Clitic Ordering**
```prolog
% me-te-se-le-lui-y-en sequence
clitic_order([me, te, se, le, lui, y, en]).

validate_clitic_sequence(Clitics) :-
    check_order(Clitics, clitic_order).
```

**5. Past Participle Agreement**
```prolog
% With auxiliary 'estre': agrees with subject
% With auxiliary 'avoir': agrees with preceding direct object
validate_participle_agreement(Participle, Auxiliary, Context).
```

---

## Project Status

**Current (v0.1 - In Development):**
- [x] Project structure
- [x] UD Old French SRCMF corpus downloaded
- [x] DiaParser installed
- [ ] **Train neural parser** ← Current step
- [ ] **Design Prolog rules** ← Next
- [ ] **Integrate neural-symbolic pipeline**
- [ ] Evaluation and benchmarking

**Planned Features:**
- [ ] Diachronic variation handling (9th-15th century)
- [ ] Dialectal variants (Anglo-Norman, Picard, etc.)
- [ ] Integration with BFM and other corpora
- [ ] Web demo (Hugging Face Spaces)
- [ ] Unified ancient language framework

---

## Medieval French Linguistic Phenomena

### Two-Case System

Old French retained a simplified Latin case system:

| Case | Function | Example |
|------|----------|---------|
| **Cas sujet** (Nom) | Subject, predicate | *li rois* "the king" (subj) |
| **Cas régime** (Obl) | Object, prepositional | *le roi* "the king" (obj) |

### V2 Word Order

Main clauses require verb in second position:

```
✓ En l'an mil fu l'estoire
  [Prep phrase] [Verb] [Subject]
  "In the year 1000 was the story"

✗ *En l'an mil l'estoire fu
  [Prep phrase] [Subject] [Verb]
```

### Clitic Pronouns

**Tobler-Mussafia Law**: No sentence-initial clitics in main clauses

```
✓ Je le voi        "I see him"
✓ Vois le          "See him!" (imperative)
✗ *Le vois         (ungrammatical in main clause)
✓ Quant le vois    "When I see him" (OK in subordinate)
```

**Clitic Order**: me-te-se/le-lui-y-en

```
✓ il me le done    "he gives it to me"
✓ je le lui dis    "I say it to him"
```

### Negation

Bipartite negation with *ne* + negative adverb:

```
ne...pas, ne...mie, ne...point, ne...nul, ne...jamais
```

---

## Comparison with Sister Projects

| Feature | Coptic | Old Slavonic | **Medieval French** |
|---------|--------|--------------|---------------------|
| **Status** | ✅ Complete | ✅ Neural done | 🚧 In development |
| **Neural parser** | ✅ Trained | ✅ Trained (86.47% UAS) | ⏳ Training |
| **Prolog rules** | ✅ Integrated | 🚧 Framework only | 🚧 Designing |
| **UAS/LAS** | [Your scores] | 86.47% / 81.48% | Target: ~92% / ~90% |
| **Morphology** | State system | 7 cases, dual | 2 cases, V2 order |
| **Unique features** | Coptic script | Dual number | Diachronic variation |
| **Period** | 200-1200 CE | 9th-15th c. | 842-1400 CE |
| **Language family** | Afro-Asiatic | Indo-European (Slavic) | Indo-European (Romance) |

---

## Credits

**Data:**
- [SRCMF](https://srcmf.org/) - Syntactic Reference Corpus of Medieval French (Sophie Prévost & Achim Stein)
- [PROFITEROLE](https://github.com/UniversalDependencies/UD_Old_French-SRCMF) - ANR-funded Old French corpus project
- Universal Dependencies framework

**Architecture:**
- Neural-symbolic pattern from [Coptic parser](https://github.com/Rogaton/coptic-dependency-parser)
- Consistent with [Old Slavonic parser](https://github.com/Rogaton/oldslavnet-modernized)
- Part of unified ancient language parser library

**Related Work:**
- BERTrade: Contextual embeddings for Old French (Grobol et al., 2022)
- HOPS parser: State-of-the-art Old French parsing (91.30% LAS)
- Achim Stein: Pioneer in Old French computational linguistics

---

## Contributing

Contributions welcome! Areas needing work:

1. **Linguistic expertise** - Old French grammar rules
2. **Model training** - Optimize DiaParser for Old French
3. **Prolog rules** - Expand validation coverage
4. **Diachronic variation** - Handle 9th-15th century changes
5. **Dialectal variants** - Anglo-Norman, Picard, etc.

---

## License

CC BY-NC-SA 4.0 - See LICENSE file

---

## Citation

If you use this parser, please cite:

```bibtex
@software{medieval_french_parser,
  author = {Linden, André},
  title = {Neural-Symbolic Dependency Parser for Medieval French},
  year = {2025},
  url = {https://github.com/Rogaton/medieval-french-parser},
  note = {Hybrid parser combining DiaParser with Prolog validation}
}
```

**SRCMF Corpus:**
```bibtex
@inproceedings{prevost2013syntactic,
  title={Syntactic annotation of a medieval French corpus},
  author={Prévost, Sophie and Stein, Achim},
  booktitle={New Methods in Historical Corpora},
  year={2013}
}
```

---

## Contact

- **GitHub Issues**: Bug reports and feature requests
- **Email**: relanir@bluewin.ch
- **Related Projects**: See [Ancient Language Parser Library](docs/ANCIENT_LANGUAGE_PARSERS.md)

---

**Last updated**: 2025-05-11
**Version**: 0.1.0-alpha
**Status**: Active development
