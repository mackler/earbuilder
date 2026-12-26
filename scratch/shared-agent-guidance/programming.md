# Programming principles

Use these defaults across programming projects. Follow the repository’s more specific conventions for implementation and delivery.

## Functional programming

- **Prefer pure functions.** Make domain decisions depend only on explicit inputs. Return the result as a value. Read the clock, sample randomness, access the database, and perform network or filesystem I/O at the application boundary. Pass the resulting values into the pure core.
- **Use immutable data structures.** Construct a new value when data changes. Avoid mutable collections, in-place updates, parameter mutation, variable reassignment and shared mutable state. When an external API requires mutation or a measured cost justifies it, isolate it at the smallest boundary, document the reason, and follow the project's exception policy.
- **Avoid nulls.** Give required parameters and fields non-nullable types. Use an explicit optional type such as `Maybe` or `Option` when absence has domain meaning. Convert external nulls once at the input boundary. Represent a failed operation with an explicit error value.
- **Design the types first.** State the domain types and function signatures before implementing behavior. Use enumerations for closed sets and tagged unions for alternatives with different fields. Handle every case exhaustively. Parse untrusted inputs with constructors that return either a valid value or a typed error. Test those constructors.
- **Prefer total functions.** Account for empty collections, missing values and expected failure paths in the signature. Avoid partial accessors, unchecked extraction, and throwing exceptions for ordinary failures. Prefer composition and stack-safe transformations using the language’s idioms.

## Test-driven development

- List the observable behaviors and regression cases. For a defect, first reproduce it in a test. For new behavior, write the test against the intended interface and run it. Verify that the assertion or relevant type check fails for the intended reason.
- Implement the smallest change that satisfies the test and observe it pass. Then refactor with the behavioral tests unchanged and rerun them. If an existing test already covers a listed case, inspect its inputs and assertions and run it.
- Use property-based tests for invariants over many inputs. Keep concrete examples for regressions and exact boundary values. Exercise changed behavior through a realistic entry point. Where components exchange a format or identifier, test that the producer’s actual output is accepted by the consumer.
- Keep tests repeatable and fast enough for frequent use. Use controlled dependencies for core behavior and real boundaries where the defect depends on integration. Report the checks actually run and any remaining gaps.

## Continuous delivery

- Work in small, coherent increments that can be integrated and verified independently. Keep the mainline releasable. Include the implementation, relevant tests and contract changes in the same increment.
- Run focused checks while developing. Verify the integrated revision with the repository’s required build and test suite before release. Investigate failing checks at their cause and retain regression coverage.
- Make builds and checks reproducible locally and in CI. Where a deployable artifact is produced, promote the tested artifact or revision through the project’s release process. Follow each repository’s rules for commits, branches, pushes and deployment authority.
