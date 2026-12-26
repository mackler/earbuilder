# Pre-architecture technical feasibility study

## Objective

Conduct a comprehensive technical feasibility study for the Slovak Vocabulary Builder before committing to a programming language, software architecture, linguistic data source, database, AI provider or speech synthesis technology.

Your role is that of a senior software engineer, software architect and computational linguistics researcher.

The purpose of this study is to reduce technical uncertainty through research and reproducible experiments, not merely to recommend familiar technologies or produce a theoretical architecture.

## 1. Project orientation

Read all applicable `AGENTS.md` files and the following project documents:

- `README.md`
- `docs/requirements.md`
- `docs/exercise-theory.md`
- `docs/acceptance-criteria.md`
- `docs/open-questions.md`
- `docs/decisions/`
- `PLANS.md`
- All reference exercises under `examples/`

Identify the project's functional requirements, quality attributes, constraints, assumptions and unresolved questions.

Distinguish explicitly between approved requirements, provisional recommendations and your own assumptions.

Do not silently resolve material product ambiguities.

## 2. Engineering principles

Evaluate alternatives with respect to:

- Functional correctness
- Type safety
- Reliability and robustness
- Security and privacy
- Ease of maintenance
- Ease of testing
- Ease of use
- Computational and storage efficiency
- Development and operational costs
- Reproducibility
- Portability
- Extensibility
- Dependency maturity and sustainability
- Interoperability
- Licensing and freedom from vendor lock-in
- Suitability for a single-user application running on GNU/Linux

Prefer free and open-source software wherever practicable.

The product owner favors functional programming, strong static typing and Haskell. Treat these as significant preferences, but not as predetermined architectural decisions.

Apply established software engineering practices, including test-driven development, separation of concerns, simplicity, and avoidance of premature abstraction.

## 3. Linguistic data source investigation

Investigate available Slovak linguistic resources, including but not limited to:

- Slovak Morphological Database
- Dictionary portal of the Ľudovít Štúr Institute of Linguistics
- Slovak National Corpus
- Corpus of Spoken Slovak
- MorphoDiTa and Slovak MorfFlex
- Universal Dependencies Slovak SNK
- Wiktionary and Kaikki
- Other relevant academic, governmental and open-source resources discovered during research

For each resource, investigate:

1. Linguistic authority and accuracy.
2. Lexical and morphological coverage.
3. Availability of complete inflectional paradigms.
4. Handling of irregular, defective and syncretic paradigms.
5. Support for distinguishing lexical senses and homonyms.
6. Availability of authentic example sentences.
7. Availability of examples for particular inflected forms.
8. Syntactic and morphological annotations.
9. Relevance to contemporary conversational Slovak.
10. Machine-readable formats.
11. Programmatic access methods.
12. Availability of bulk downloads and offline operation.
13. Authentication, access restrictions and rate limits.
14. Licensing, attribution and redistribution requirements.
15. Permission to process retrieved text using external AI services.
16. Cost, maintenance status and long-term availability.

Verify material claims against authoritative documentation and actual resource behavior where authorized.

Distinguish between a resource being publicly accessible and being licensed for automated retrieval, modification, external processing or redistribution.

Do not assume that missing documentation constitutes permission.

Produce a comparative evaluation and identify which combination of resources could best satisfy the project's requirements.

## 4. Programming language investigation

Evaluate suitable primary implementation languages, including Haskell, Python, Rust and Scala, and any other materially relevant alternatives.

Consider:

- Expressiveness of the type system.
- Ability to model linguistic concepts and enforce domain invariants.
- Functional programming capabilities.
- Availability of linguistic processing libraries.
- Interoperability with external morphological tools.
- Structured data processing.
- AI provider integration.
- Unicode handling.
- Database integration.
- Audio processing and speech synthesis integration.
- Unit testing, property-based testing and integration testing.
- Dependency management.
- Deployment on GNU/Linux.
- Runtime performance and resource consumption.
- Maintainability and development complexity.

Distinguish capabilities required within the primary application from capabilities that can be supplied by external executables, libraries or services.

Do not disqualify a language merely because a specialized linguistic tool is implemented in a different language.

Evaluate whether a predominantly Haskell application can practically integrate the necessary external tools without maintaining an unnecessarily complex polyglot codebase.

## 5. Architectural investigation

Evaluate architectural alternatives appropriate to the actual project scale, including:

- Modular monolith
- Functional core, imperative shell
- Hexagonal architecture
- Domain-driven design
- Pipeline-based processing
- Data-oriented processing
- External tool integration through command-line interfaces, libraries or services

These approaches may be complementary rather than mutually exclusive.

Investigate how the architecture could support:

- Strongly typed linguistic domain models.
- Separation of deterministic and probabilistic processing.
- Replaceable linguistic data sources.
- Replaceable AI and speech synthesis providers.
- Reproducible exercise generation and validation.
- Published-source provenance.
- Versioning of prompts, models and linguistic datasets.
- Auditable validation decisions.
- Caching and avoidance of redundant processing.
- Incremental generation and recovery after interrupted execution.
- Explicit exercise lifecycle and validation states.
- Traceability between requirements, implementation and tests.
- Detection and reporting of incomplete morphological coverage.

Avoid unnecessary infrastructure and distributed-system complexity.

Do not introduce technologies merely because they are conventional in AI applications. Justify each proposed dependency against a demonstrated requirement.

## 6. Experimental vocabulary

Use a representative set of Slovak words covering distinct linguistic challenges.

The initial set should include:

| Word | Relevant challenge |
|---|---|
| vziať | Irregular verb morphology |
| byť | Irregular and auxiliary verb forms |
| odmietnuť | Semantic contrasts and lexical-matching defects |
| všetok | Inflection and quantification |
| ruka | Irregular nominal forms |
| pekný | Adjectival agreement |
| pod | Spatial meanings and case government |
| už | Context-dependent adverbial meanings |

Add further words where necessary to expose limitations involving ambiguity, multiword forms, grammatical agreement, verb aspect, syncretism, multiple lexical senses or missing examples.

Explain the reason for each addition.

## 7. Technical feasibility experiments

Design and execute small, reproducible technical experiments addressing the following uncertainties.

### A. Morphological acquisition

Determine whether trustworthy linguistic resources can automatically provide the required inflectional paradigms.

Measure completeness, correctness, ambiguity and unsupported forms.

Investigate whether morphological features and surface forms can be mapped into a consistent, provider-independent domain representation.

### B. Authentic example acquisition

Attempt to retrieve published Slovak examples for specific lemmas, lexical senses and inflected forms.

Evaluate sentence quality, conversational relevance, provenance, retrieval reliability and coverage.

Determine to what extent dictionary examples alone can satisfy the requirements and when corpus examples are necessary.

### C. Contrastive mutation

Investigate whether valid semantic and grammatical contrasts can be generated while preserving the original sentence except for the substituted target word.

Identify circumstances in which changes to agreement, case government or syntax are necessary.

Measure how frequently strict single-word substitution is feasible. Do not silently relax this requirement.

### D. Exercise generation

Experiment with generating statement-question-answer exercises for the different target-word placements defined in the project specifications.

Assess:

- Grammatical correctness
- Naturalness
- Answerability
- Semantic necessity
- Target-form accuracy
- Distractor quality
- Feasibility of exhaustive coverage

### E. Adversarial exercise validation

Investigate the feasibility of automatically detecting defective exercises.

Use the existing positive and negative reference fixtures, while recognizing that their labels are provisional and require review.

Develop additional test cases addressing:

- Lexical and morphological root matching.
- Redundant semantic information.
- Unchanged answers after target substitution.
- Superficial grammatical clues.
- Predictable answer patterns.
- Ambiguous questions.
- Incorrect answers.
- Valid alternative paraphrases.
- Target-word leakage into distractors.
- Unnatural Slovak.
- Failure to isolate the intended grammatical competence.

Compare deterministic checks, linguistic tools, AI-based evaluation and combinations of these approaches.

Measure false acceptance, false rejection and inconclusive results on independently reviewed examples. Keep held-out evaluation families separate from examples used to develop or tune validators.

Do not treat agreement between AI models as proof of correctness.

Distinguish clearly between assessing the quality of an exercise and demonstrating that a learner understands a word.

### F. Speech synthesis

Investigate available local and remote Slovak speech synthesis systems.

Evaluate:

- Pronunciation accuracy.
- Vowel length and stress.
- Naturalness of conversational speech.
- Intonation of statements and questions.
- Speaking speed.
- Availability of multiple voices.
- Offline operation.
- Programmatic access.
- Licensing.
- Cost.
- Reproducibility.

Determine the feasibility of producing one MP3 file per exercise containing the statement, question, response silence and answer.

Use actual listening evaluations rather than relying exclusively on provider claims.

### G. Integration

Demonstrate, through minimal experimental programs, that promising linguistic resources, AI services and audio tools can be integrated into the candidate primary implementation languages.

Give particular attention to Haskell.

Identify any integration requiring substantial custom infrastructure, foreign-function bindings or additional maintained services.

### H. Cost and performance

Estimate the computational and financial costs of:

- Linguistic data retrieval.
- Generating one exercise family.
- Validating candidate exercises.
- Rejecting and regenerating defective exercises.
- Producing audio.
- Generating exercises for an entire inflectional paradigm.

Distinguish cost per generated candidate from cost per accepted exercise.

Investigate caching, duplicate detection, batching, local processing and other opportunities to improve efficiency without compromising quality.

## 8. Evidence and experimental methodology

For every experiment, document:

- The uncertainty being investigated.
- The hypothesis.
- The experimental procedure.
- Resource and software versions.
- Inputs and expected results.
- Commands or code necessary to reproduce the experiment.
- Actual observed results.
- Failures and unexpected behavior.
- Limitations and potential sources of bias.
- Implications for architectural decisions.

Clearly distinguish:

- Verified facts.
- Observed experimental results.
- Reasonable inferences.
- Unverified assumptions.
- Subjective judgments.
- Unresolved questions.

Do not fabricate test results, performance measurements, citations or resource capabilities.

If an experiment cannot be performed, explain the blocker and recommend how it could be resolved.

## 9. Decision framework

Develop a transparent comparative evaluation framework for the major architectural and technology decisions.

Separate:

1. Mandatory requirements that an alternative must satisfy.
2. Desirable properties.
3. Trade-offs.
4. Risks and unresolved uncertainties.
5. Subjective preferences.

Do not allow a high aggregate score to compensate for failure to satisfy an essential requirement.

Where numerical scoring is useful, explain the proposed weights and scoring methodology. Investigate whether the recommendation changes materially when the weights change.

Present competing alternatives fairly, including disadvantages of your preferred option.

## 10. Deliverables

Propose a documentation structure under `docs/feasibility/` containing at least:

- Executive summary
- Linguistic data source evaluation
- Programming language evaluation
- Architectural alternatives
- Experimental methodology and results
- AI generation and validation evaluation
- Speech synthesis evaluation
- Cost and performance assessment
- Risk register
- Unresolved questions
- Recommendations

Store experimental code, scripts, fixtures and reproducible test procedures separately from production application code.

Prepare proposed architectural decision records for significant decisions, but mark them as **proposed**, not accepted.

Include references to primary documentation and identify the versions of resources evaluated.

## 11. Scope and safeguards

This is a feasibility study, not production implementation.

Do not:

- Commit the project to an architecture prematurely.
- Treat provisional recommendations as approved decisions.
- Implement the complete application.
- Introduce permanent production dependencies merely to conduct an experiment.
- Modify existing requirements without approval.
- Weaken exercise acceptance criteria to accommodate the shortcomings of a selected technology.
- Bypass access restrictions or licensing conditions.
- Incur financial costs or transmit restricted data to external services without approval.
- Conceal failed experiments or inconvenient findings.

Before making repository changes, present a proposed research plan identifying experiments, required permissions, anticipated costs, deliverables, stopping conditions and requests for clarification.

After approval, conduct the investigation in independently reviewable stages.

## 12. Completion criteria

The feasibility study is complete when:

- Major technical uncertainties have been systematically investigated.
- Architectural recommendations are supported by documented evidence.
- Essential linguistic requirements have been demonstrated feasible or explicitly identified as unresolved.
- Promising language and technology choices have been tested through reproducible experiments.
- Major risks and alternatives have been documented.
- Decisions requiring product-owner judgment have been clearly presented.

Conclude with a recommended architecture and technology stack, alternative approaches, supporting evidence, outstanding risks and the rationale for each significant recommendation.

Stop and await product-owner approval before beginning production implementation.
