# ADR-001 · Local typed core and external tools

Status **proposed**. Owner: product owner. Date: 2026-12-25. Relates to R-01–10 and Q-20/21.

Prefer a Haskell modular monolith, pure domain logic and local process adapters for a future approved slice. The probe exercised Slovak decoding, process errors, local audio and an HTTP replay. Python has lower NLP integration friction. Rust offers native resource control and Scala offers strong JVM integration. Local SQLite checkpoints can simplify retries if the workflow outgrows flat manifests. A transaction does not cover remote calls or audio files. Revisit after measuring a reviewed family end to end. [Evidence](../feasibility/engineering.md)
