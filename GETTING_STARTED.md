# Getting Started with Medieval French Parser

## Quick Summary

You now have a **working neural-symbolic framework** for medieval French dependency parsing!

### What's Complete ✅

1. **Project Structure**
   - `/home/aldn/medieval-french-parser/`
   - Virtual environment with all dependencies
   - UD Old French SRCMF corpus downloaded (14MB train + 1.7MB dev/test)

2. **Prolog Rules Framework** (`oldfrench_prolog_rules.py`)
   - Two-case system validation (nominative/oblique)
   - V2 word order rules
   - Clitic positioning (Tobler-Mussafia law)
   - Clitic ordering (me-te-se-le-lui-y-en)
   - Past participle agreement
   - Negation licensing
   - **Tested and working!**

3. **Dependencies Installed**
   - DiaParser (neural component)
   - PySwip (Prolog integration)
   - All supporting libraries

### What's Next 🚧

1. **Train Neural Parser** (3-4 hours)
   - Use UD Old French SRCMF corpus
   - Target: ~90-92% LAS (based on HOPS benchmarks)

2. **Integrate Pipeline** (1-2 weeks)
   - Connect DiaParser output → Prolog validator
   - Implement error correction
   - Add evaluation metrics

3. **Extend & Refine** (ongoing)
   - More Prolog rules for specific constructions
   - Dialectal variation handling
   - Diachronic changes (9th-15th century)

---

## Current Status

### Test Results

The Prolog validation correctly identifies:

**✓ Valid constructions:**
```
li rois vint  ("the king came")
└─ Nominative subject 'li rois' → Valid
```

**✗ Invalid constructions:**
```
*le roi vint  (should be "li rois vint")
└─ Oblique 'le roi' as subject → Error: should be nominative

*le voi  (should be "je le voi")
└─ Sentence-initial clitic → Error: Tobler-Mussafia violation
```

---

## Next Steps

### Step 1: Train DiaParser Model (Do This Next!)

```bash
cd /home/aldn/medieval-french-parser
source .venv/bin/activate

# Create training script (adapt from Old Slavonic)
cp /home/aldn/oldslavnet-modernized/scripts/train_diaparser.py scripts/
cp /home/aldn/oldslavnet-modernized/scripts/evaluate_parser.py scripts/

# Train on Old French corpus
python scripts/train_diaparser.py \
  --train data/UD_Old_French-SRCMF/fro_profiterole-ud-train.conllu \
  --dev data/UD_Old_French-SRCMF/fro_profiterole-ud-dev.conllu \
  --test data/UD_Old_French-SRCMF/fro_profiterole-ud-test.conllu \
  --output data/models/oldfrench_parser \
  --epochs 100 \
  --batch-size 5000
```

**Expected training time**: ~3-4 hours on CPU

**Expected performance** (based on HOPS benchmarks):
- UAS: 92-93%
- LAS: 90-91%

### Step 2: Create Integration Script

Once training is complete, create `oldfrench_parser.py` that:

1. Loads trained DiaParser model
2. Parses input CoNLL-U
3. Passes output through Prolog validator
4. Reports/corrects errors
5. Outputs validated CoNLL-U

```python
# Pseudocode structure
from diaparser.parsers import Parser
from oldfrench_prolog_rules import OldFrenchPrologRules

class OldFrenchParser:
    def __init__(self, model_path, use_prolog=True):
        self.neural_parser = Parser.load(model_path)
        self.prolog_validator = OldFrenchPrologRules() if use_prolog else None

    def parse(self, input_conllu):
        # 1. Parse with DiaParser
        parsed = self.neural_parser.predict(input_conllu)

        # 2. Validate with Prolog
        if self.prolog_validator:
            validation = self.prolog_validator.validate_sentence(parsed)

            # 3. Apply corrections if needed
            if not validation['valid']:
                parsed = self.apply_corrections(parsed, validation['corrections'])

        return parsed
```

### Step 3: Evaluate Neural-Symbolic Hybrid

Compare three configurations:

1. **Baseline**: Pure DiaParser (no Prolog)
2. **Detection**: DiaParser + Prolog error detection
3. **Correction**: DiaParser + Prolog + automatic correction

Metrics:
- UAS/LAS (standard dependency parsing)
- Grammatical error rate (case, word order, clitics)
- Error reduction percentage

---

## Comparison with Sister Projects

| Project | Neural Parser | Prolog Rules | Status |
|---------|---------------|--------------|--------|
| **Coptic** | ✅ Trained | ✅ Integrated | Production |
| **Old Slavonic** | ✅ Trained (86.47% UAS) | 🚧 Framework ready | v1.0 (neural only) |
| **Medieval French** | ⏳ Ready to train | ✅ Framework ready | v0.1 (setup complete) |

You're in a great position! The Medieval French parser has:
- Clean project structure
- Working Prolog rules (tested!)
- High-quality training data (UD SRCMF)
- Proven architecture (Coptic/Old Slavonic pattern)

---

## Project Files

```
medieval-french-parser/
├── README.md                    ✅ Complete documentation
├── GETTING_STARTED.md          ✅ This file
├── requirements.txt            ✅ All dependencies listed
├── oldfrench_prolog_rules.py   ✅ Prolog validation (tested!)
├── data/
│   └── UD_Old_French-SRCMF/    ✅ Training corpus
│       ├── fro_profiterole-ud-train.conllu  (14MB)
│       ├── fro_profiterole-ud-dev.conllu    (1.7MB)
│       └── fro_profiterole-ud-test.conllu   (1.7MB)
├── scripts/                    ⏳ TODO: Copy from Old Slavonic
│   ├── train_diaparser.py
│   └── evaluate_parser.py
└── .venv/                      ✅ Virtual environment ready
```

---

## Timeline Estimate

| Phase | Duration | Status |
|-------|----------|--------|
| **Setup** | 1 day | ✅ Complete |
| **Prolog rules** | 1 day | ✅ Complete |
| **Neural training** | 3-4 hours | ⏳ Next step |
| **Integration** | 1-2 weeks | 📅 Planned |
| **Evaluation** | 1 week | 📅 Planned |
| **Refinement** | Ongoing | 📅 Planned |

**Total to v1.0 (neural+symbolic)**: ~3-4 weeks part-time

---

## Prolog Rules Reference

### Current Rules

1. **Case System**
   - `valid_subject_case/2`: Subjects must be nominative
   - `valid_object_case/2`: Objects/obliques must be oblique case

2. **Agreement**
   - `subject_verb_agreement/4`: Number and person agreement
   - `adjective_noun_agreement/6`: Case, number, gender agreement

3. **Word Order**
   - `valid_v2_position/2`: Verb-second in main clauses
   - `is_main_clause/1`: Distinguish main vs subordinate

4. **Clitics**
   - `valid_clitic_position/2`: Tobler-Mussafia law (no sentence-initial in main)
   - `valid_clitic_sequence/2`: Ordering (me-te-se-le-lui-y-en)

5. **Negation**
   - `valid_negation/1`: Bipartite negation (ne + particle)

6. **Participles**
   - `participle_agreement_estre/4`: Agreement with subject
   - `participle_agreement_avoir/5`: Agreement with preceding object

### Rules to Add (Future)

- **Relative clauses**: que/qui selection, case assignment
- **Quantifiers**: tout/chascun agreement patterns
- **Demonstratives**: cist/cil distinction and agreement
- **Possessives**: Agreement patterns
- **Infinitival constructions**: Control and raising
- **Subjunctive licensing**: After specific triggers

---

## Resources

### Data Sources

- **UD Old French SRCMF**: https://github.com/UniversalDependencies/UD_Old_French-SRCMF
- **SRCMF Original**: https://srcmf.org/
- **BFM**: https://txm.ish-lyon.cnrs.fr/bfm/

### Related Work

- **HOPS Parser**: State-of-the-art (91.30% LAS) - https://github.com/hopsparser/hopsparser
- **BERTrade**: Contextual embeddings for OF - https://zenodo.org/records/6461220
- **Achim Stein**: Pioneer in OF NLP - University of Stuttgart

### Sister Projects

- **Coptic Parser**: https://github.com/Rogaton/coptic-dependency-parser
- **Old Slavonic Parser**: https://github.com/YOUR-USERNAME/oldslavnet-modernized

---

## Commands Cheat Sheet

```bash
# Activate environment
cd /home/aldn/medieval-french-parser
source .venv/bin/activate

# Test Prolog rules
python oldfrench_prolog_rules.py

# Train neural parser (after copying scripts)
python scripts/train_diaparser.py \
  --train data/UD_Old_French-SRCMF/fro_profiterole-ud-train.conllu \
  --dev data/UD_Old_French-SRCMF/fro_profiterole-ud-dev.conllu \
  --output data/models/oldfrench_parser

# Evaluate model
python scripts/evaluate_parser.py \
  --model data/models/oldfrench_parser/model \
  --test data/UD_Old_French-SRCMF/fro_profiterole-ud-test.conllu

# Install additional dependencies
pip install <package-name>
```

---

## Troubleshooting

### Prolog Errors

If you see "No permission to modify static procedure":
- ✅ Already fixed! Used `gram_number` and `gram_gender` instead of built-in `number/1`

### Memory Issues During Training

- Reduce `--batch-size` (try 2500 or 1000)
- Reduce `--n-lstm-hidden` (try 200 instead of 400)

### PyTorch 2.6 Compatibility

- ✅ Already handled! The Old Slavonic training script has all the fixes
- Just copy `scripts/train_diaparser.py` with the `torch.load` monkey-patch

---

## Next Session Checklist

When you continue work on this project:

1. [ ] Copy training scripts from Old Slavonic project
2. [ ] Start DiaParser training (3-4 hours, can run overnight)
3. [ ] Create `oldfrench_parser.py` integration script
4. [ ] Test on sample Old French sentences
5. [ ] Evaluate and measure improvement from Prolog validation
6. [ ] Document results
7. [ ] Push to GitHub/GitLab
8. [ ] Register with Zenodo

---

**Status**: Setup complete, ready for neural training! 🚀

**Version**: 0.1.0-alpha
**Last updated**: 2025-05-11
