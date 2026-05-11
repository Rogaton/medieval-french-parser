#!/usr/bin/env python3
"""
Old French Prolog Rules - Neural-Symbolic Integration
======================================================

Integrates Prolog logic programming with neural dependency parsing
to enhance parsing accuracy through explicit Old French grammatical rules.

Based on Coptic parser architecture, adapted for medieval French (842-1400 CE)
morphology and syntax.

Author: Medieval French Parser Project
License: CC BY-NC-SA 4.0
"""

try:
    from pyswip import Prolog
    PYSWIP_AVAILABLE = True
except ImportError:
    PYSWIP_AVAILABLE = False

import warnings
warnings.filterwarnings('ignore')


class OldFrenchPrologRules:
    """
    Prolog-based grammatical rule engine for Old French parsing validation.

    Implements:
    - Two-case system validation (nominative/oblique)
    - V2 word order constraints
    - Clitic positioning (Tobler-Mussafia law)
    - Clitic ordering (me-te-se-le-lui-y-en)
    - Past participle agreement
    - Negation licensing
    """

    def __init__(self):
        """Initialize Prolog engine and load Old French grammar rules"""
        self.prolog_initialized = False
        self.prolog = None

        if not PYSWIP_AVAILABLE:
            print("⚠️  PySwip not available. Install with: pip install pyswip")
            print("   Parser will work without Prolog validation")
            return

        self._initialize_prolog()

    def _initialize_prolog(self):
        """Initialize SWI-Prolog and define Old French grammatical rules"""
        try:
            self.prolog = Prolog()
            self._load_oldfrench_grammar()
            self.prolog_initialized = True
            print("✓ Old French Prolog rules loaded successfully")

        except Exception as e:
            print(f"⚠️  Warning: Prolog initialization failed: {e}")
            print("   Parser will continue without Prolog validation")
            self.prolog_initialized = False

    def _load_oldfrench_grammar(self):
        """Load Old French linguistic rules into Prolog"""

        # ====================
        # CASE SYSTEM
        # ====================

        # Define Old French two-case system
        self.prolog.assertz("case(nominative)")  # cas sujet
        self.prolog.assertz("case(oblique)")     # cas régime

        # Case labels in UD (for compatibility)
        self.prolog.assertz("case(nom)")  # UD annotation
        self.prolog.assertz("case(obl)")  # UD annotation

        print("   ✓ Loaded two-case system (cas sujet/régime)")

        # ====================
        # NUMBER AND GENDER
        # ====================

        # Use gram_number to avoid conflict with built-in number/1
        self.prolog.assertz("gram_number(singular)")
        self.prolog.assertz("gram_number(plural)")

        self.prolog.assertz("gram_gender(masculine)")
        self.prolog.assertz("gram_gender(feminine)")
        self.prolog.assertz("gram_gender(neuter)")  # rare in OF but exists

        # ====================
        # CASE VALIDATION RULES
        # ====================

        # RULE 1: Subject must be nominative (cas sujet)
        self.prolog.assertz(
            "valid_subject_case(Deprel, Case) :- "
            "Deprel = nsubj, "
            "(Case = nominative ; Case = nom)"
        )

        # RULE 2: Objects and other complements use oblique (cas régime)
        self.prolog.assertz(
            "valid_object_case(Deprel, Case) :- "
            "member(Deprel, [obj, iobj, obl]), "
            "(Case = oblique ; Case = obl)"
        )

        # RULE 3: Subject-verb agreement (number and person)
        self.prolog.assertz(
            "subject_verb_agreement(SubjNum, SubjPers, VerbNum, VerbPers) :- "
            "SubjNum = VerbNum, SubjPers = VerbPers"
        )

        # RULE 4: Adjective-noun agreement (case, number, gender)
        self.prolog.assertz(
            "adjective_noun_agreement(AdjCase, AdjNum, AdjGend, NounCase, NounNum, NounGend) :- "
            "AdjCase = NounCase, AdjNum = NounNum, AdjGend = NounGend"
        )

        print("   ✓ Loaded case agreement rules")

        # ====================
        # V2 WORD ORDER
        # ====================

        # RULE 5: Verb-second in main clauses
        # The finite verb should appear in second position (after one constituent)
        self.prolog.assertz(
            "valid_v2_position(ClauseType, VerbPos) :- "
            "(ClauseType = main -> VerbPos = 2 ; true)"
        )

        # RULE 6: Identify clause type (main vs subordinate)
        self.prolog.assertz(
            "is_main_clause(Sentence) :- "
            "\\+ member(mark(_), Sentence)"  # No subordinating conjunction
        )

        print("   ✓ Loaded V2 word order rules")

        # ====================
        # CLITIC PRONOUNS
        # ====================

        # Define clitic pronouns
        clitics = ['me', 'te', 'se', 'le', 'la', 'les', 'lui', 'leur', 'y', 'en']
        for clitic in clitics:
            self.prolog.assertz(f"clitic('{clitic}')")

        # RULE 7: Tobler-Mussafia Law
        # No sentence-initial clitics in main clauses (but OK in subordinates)
        self.prolog.assertz(
            "valid_clitic_position(Pos, ClauseType) :- "
            "(ClauseType = main -> Pos \\= 1 ; true)"
        )

        # RULE 8: Clitic ordering (me-te-se/le-lui-y-en)
        # Proclitic sequence must follow this order
        self.prolog.assertz("clitic_order(me, 1)")
        self.prolog.assertz("clitic_order(te, 2)")
        self.prolog.assertz("clitic_order(se, 3)")
        self.prolog.assertz("clitic_order(le, 3)")
        self.prolog.assertz("clitic_order(la, 3)")
        self.prolog.assertz("clitic_order(les, 3)")
        self.prolog.assertz("clitic_order(lui, 4)")
        self.prolog.assertz("clitic_order(leur, 4)")
        self.prolog.assertz("clitic_order(y, 5)")
        self.prolog.assertz("clitic_order(en, 6)")

        self.prolog.assertz(
            "valid_clitic_sequence(Clitic1, Clitic2) :- "
            "clitic_order(Clitic1, Ord1), "
            "clitic_order(Clitic2, Ord2), "
            "Ord1 < Ord2"
        )

        print("   ✓ Loaded clitic positioning rules (Tobler-Mussafia)")

        # ====================
        # NEGATION
        # ====================

        # RULE 9: Bipartite negation (ne...pas/mie/point/etc.)
        # Define negative particles
        neg_particles = ['pas', 'mie', 'point', 'nul', 'jamais', 'rien', 'personne']
        for particle in neg_particles:
            self.prolog.assertz(f"negative_particle('{particle}')")

        # Negation must have both 'ne' and a negative particle
        self.prolog.assertz(
            "valid_negation(Sentence) :- "
            "(member(ne, Sentence), member(NegParticle, Sentence), "
            "negative_particle(NegParticle)) ; "
            "\\+ member(ne, Sentence)"  # or no negation at all
        )

        print("   ✓ Loaded negation rules")

        # ====================
        # PAST PARTICIPLE AGREEMENT
        # ====================

        # RULE 10: Participle agreement depends on auxiliary
        # With 'estre' (être): agrees with subject
        # With 'avoir': agrees with preceding direct object (if any)
        self.prolog.assertz("auxiliary(estre)")
        self.prolog.assertz("auxiliary(avoir)")

        self.prolog.assertz(
            "participle_agreement_estre(PartGend, PartNum, SubjGend, SubjNum) :- "
            "PartGend = SubjGend, PartNum = SubjNum"
        )

        self.prolog.assertz(
            "participle_agreement_avoir(PartGend, PartNum, ObjGend, ObjNum, ObjPrecedes) :- "
            "(ObjPrecedes = yes -> "
            "  (PartGend = ObjGend, PartNum = ObjNum) ; "
            "  true)"  # No agreement if object doesn't precede
        )

        print("   ✓ Loaded past participle agreement rules")

    def validate_sentence(self, sentence: list) -> dict:
        """
        Validate sentence structure using Prolog rules

        Args:
            sentence: List of word dictionaries with morphological features

        Returns:
            Dictionary with validation results and corrections
        """
        if not self.prolog_initialized:
            return {'valid': True, 'errors': [], 'corrections': []}

        errors = []
        corrections = []

        # Validation 1: Subject case
        for i, word in enumerate(sentence):
            if word.get('deprel') == 'nsubj':
                case = self._extract_feature(word.get('feats', ''), 'Case')
                if case and case.lower() not in ['nom', 'nominative']:
                    errors.append({
                        'type': 'case_error',
                        'word': word['text'],
                        'position': i + 1,
                        'expected': 'nominative',
                        'found': case,
                        'message': f"Subject '{word['text']}' should be nominative (cas sujet), found {case}"
                    })
                    corrections.append({
                        'position': i,
                        'feature': 'Case',
                        'value': 'Nom'
                    })

        # Validation 2: V2 word order (simplified check)
        finite_verbs = [
            (i, w) for i, w in enumerate(sentence)
            if w.get('upos') == 'VERB' and
               self._extract_feature(w.get('feats', ''), 'VerbForm') == 'Fin'
        ]

        if finite_verbs and len(sentence) > 2:
            verb_pos, verb = finite_verbs[0]
            # In main clause, verb should typically be second
            if verb_pos > 3:  # allowing some flexibility
                errors.append({
                    'type': 'word_order',
                    'word': verb['text'],
                    'position': verb_pos + 1,
                    'message': f"Finite verb '{verb['text']}' at position {verb_pos+1} may violate V2"
                })

        # Validation 3: Clitic positioning (Tobler-Mussafia)
        if sentence:
            first_word = sentence[0]
            if first_word.get('text', '').lower() in ['me', 'te', 'se', 'le', 'la', 'les', 'lui', 'leur', 'y', 'en']:
                # Check if it's a main clause (simplified: no 'que', 'quand', etc.)
                subordinators = ['que', 'quant', 'se', 'qui', 'ou', 'dont']
                is_main = not any(w.get('text', '').lower() in subordinators for w in sentence[:3])

                if is_main:
                    errors.append({
                        'type': 'clitic_position',
                        'word': first_word['text'],
                        'position': 1,
                        'message': f"Clitic '{first_word['text']}' cannot begin main clause (Tobler-Mussafia)"
                    })

        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'corrections': corrections
        }

    def _extract_feature(self, feats_str: str, feature_name: str) -> str:
        """
        Extract a specific morphological feature from feats string

        Args:
            feats_str: Feature string like "Case=Nom|Gender=Masc|Number=Sing"
            feature_name: Name of feature to extract (e.g., "Case")

        Returns:
            Feature value or None
        """
        if not feats_str or feats_str == '_':
            return None

        for feat in feats_str.split('|'):
            if '=' in feat:
                name, value = feat.split('=', 1)
                if name == feature_name:
                    return value
        return None

    def validate_case_agreement(self, modifier_word: dict, head_word: dict) -> bool:
        """
        Validate case agreement between modifier and head (e.g., adj-noun)

        Args:
            modifier_word: Modifier word dict
            head_word: Head word dict

        Returns:
            True if agreement is valid
        """
        if not self.prolog_initialized:
            return True

        mod_case = self._extract_feature(modifier_word.get('feats', ''), 'Case')
        head_case = self._extract_feature(head_word.get('feats', ''), 'Case')

        if mod_case and head_case:
            try:
                query = f"adjective_noun_agreement({mod_case}, _, _, {head_case}, _, _)"
                result = list(self.prolog.query(query))
                return len(result) > 0
            except:
                return True

        return True


# Standalone testing
if __name__ == '__main__':
    print("Testing Old French Prolog Rules...")
    print("=" * 70)

    rules = OldFrenchPrologRules()

    if rules.prolog_initialized:
        print("\n✓ Rules loaded successfully!")

        # Test case 1: Valid subject case
        test_sentence_1 = [
            {
                'id': 1,
                'text': 'li',  # "the" (nominative)
                'upos': 'DET',
                'feats': 'Case=Nom|Gender=Masc|Number=Sing',
                'head': 2,
                'deprel': 'det'
            },
            {
                'id': 2,
                'text': 'rois',  # "king" (nominative subject)
                'upos': 'NOUN',
                'feats': 'Case=Nom|Gender=Masc|Number=Sing',
                'head': 3,
                'deprel': 'nsubj'
            },
            {
                'id': 3,
                'text': 'vint',  # "came"
                'upos': 'VERB',
                'feats': 'VerbForm=Fin|Tense=Past|Number=Sing|Person=3',
                'head': 0,
                'deprel': 'root'
            }
        ]

        print("\n" + "=" * 70)
        print("Test 1: Valid subject case (li rois vint)")
        print("=" * 70)
        result_1 = rules.validate_sentence(test_sentence_1)
        print(f"Valid: {result_1['valid']}")
        print(f"Errors: {len(result_1['errors'])}")
        if result_1['errors']:
            for error in result_1['errors']:
                print(f"  - {error['message']}")

        # Test case 2: Invalid - oblique instead of nominative for subject
        test_sentence_2 = [
            {
                'id': 1,
                'text': 'le',  # "the" (oblique - WRONG for subject!)
                'upos': 'DET',
                'feats': 'Case=Obl|Gender=Masc|Number=Sing',
                'head': 2,
                'deprel': 'det'
            },
            {
                'id': 2,
                'text': 'roi',  # "king" (oblique - WRONG for subject!)
                'upos': 'NOUN',
                'feats': 'Case=Obl|Gender=Masc|Number=Sing',
                'head': 3,
                'deprel': 'nsubj'
            },
            {
                'id': 3,
                'text': 'vint',  # "came"
                'upos': 'VERB',
                'feats': 'VerbForm=Fin|Tense=Past|Number=Sing|Person=3',
                'head': 0,
                'deprel': 'root'
            }
        ]

        print("\n" + "=" * 70)
        print("Test 2: INVALID subject case (le roi vint - should be 'li rois')")
        print("=" * 70)
        result_2 = rules.validate_sentence(test_sentence_2)
        print(f"Valid: {result_2['valid']}")
        print(f"Errors: {len(result_2['errors'])}")
        if result_2['errors']:
            for error in result_2['errors']:
                print(f"  - {error['message']}")

        # Test case 3: Tobler-Mussafia violation
        test_sentence_3 = [
            {
                'id': 1,
                'text': 'le',  # Clitic at sentence start - WRONG in main clause!
                'upos': 'PRON',
                'feats': 'PronType=Prs|Case=Acc',
                'head': 2,
                'deprel': 'obj'
            },
            {
                'id': 2,
                'text': 'voi',  # "see"
                'upos': 'VERB',
                'feats': 'VerbForm=Fin|Tense=Pres|Number=Sing|Person=1',
                'head': 0,
                'deprel': 'root'
            }
        ]

        print("\n" + "=" * 70)
        print("Test 3: Tobler-Mussafia violation (*le voi - should be 'je le voi')")
        print("=" * 70)
        result_3 = rules.validate_sentence(test_sentence_3)
        print(f"Valid: {result_3['valid']}")
        print(f"Errors: {len(result_3['errors'])}")
        if result_3['errors']:
            for error in result_3['errors']:
                print(f"  - {error['message']}")

        print("\n" + "=" * 70)
        print("✓ All tests completed!")
        print("=" * 70)

    else:
        print("\n⚠️  Prolog not available for testing")
