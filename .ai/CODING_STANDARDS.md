# KAILA Coding Standards

## Standard Goals
KAILA code should be reliable, readable, testable, and easy to extend. The codebase must support long-term evolution without introducing hidden coupling or fragile behavior.

## General Standards
1. Prefer clarity over cleverness.
2. Use self-documenting names.
3. Avoid duplicated logic.
4. Avoid magic numbers and hard-coded constants.
5. Keep modules focused on one responsibility.
6. Use configuration instead of scattered literals where practical.
7. Write production-ready implementations only.
8. Do not use placeholder code, pseudo-code, or TODO markers unless explicitly requested.

## Python Standards
### Language and Style
- Follow PEP 8.
- Use type hints consistently.
- Favor async for I/O-bound paths.
- Use Pydantic for validated data models and request/response contracts.

### Architecture
- Organize code by domain, not by generic controller/service/model buckets.
- Keep business logic in the backend domain and application layers.
- Use dependency injection to keep components testable and replaceable.

### Error Handling
- Fail explicitly and clearly.
- Use structured exceptions for domain and infrastructure boundaries.
- Do not silently swallow errors.

### Logging
- Log through a consistent application logging approach.
- Include contextual data for traceability.
- Avoid logging secrets or sensitive user content unless strictly necessary and intentionally designed.

## TypeScript and React Standards
### Frontend Style
- Use strict TypeScript.
- Prefer functional components and hooks.
- Build reusable components rather than one-off UI fragments.
- Keep UI state predictable and localized.

### UI Quality
- Use Tailwind for styling consistency.
- Keep components composable and readable.
- Avoid excessive abstraction that makes the UI harder to follow.

### Code Quality
- Use ESLint and Prettier consistently.
- Prefer explicit types where inference is unclear.
- Keep frontend logic focused on presentation and interaction rather than domain decisions.

## AI and Prompt Standards
1. Treat LLMs as reasoning tools, not as the home of application logic.
2. Keep prompts focused, narrow, and intentional.
3. Ensure AI behavior is traceable where possible.
4. Separate orchestration, memory, and execution concerns.
5. Prefer deterministic code paths for business rules and validations.

## Security Standards
- Never hardcode passwords, tokens, secrets, or keys.
- Load secrets from environment variables or approved secret management mechanisms.
- Treat user data as private by default.
- Minimize exposure of sensitive information in logs, traces, and error reports.

## Testing Standards
Every meaningful feature should include:

- Unit tests for domain logic and pure behavior.
- Integration tests for component boundaries and workflows.
- Manual verification for user-facing flows, especially voice and automation paths.

Tests should be stable, repeatable, and meaningful. If a feature cannot be tested well, the design should be reconsidered.

## Documentation Standards
Each module should include the documentation needed to understand and safely maintain it. At minimum, documentation should cover:

- Purpose.
- Architecture.
- Configuration.
- Example usage.
- Test strategy.

## Git and Workflow Standards
- Use `main` for production-ready code.
- Use `develop` for active integration work.
- Use `feature/*` branches for isolated feature development.
- Do not commit directly to `main`.

## Review Mindset
Before merging, code should be evaluated for:

- Correctness.
- Security.
- Maintainability.
- Test coverage.
- Architectural consistency.

## Quality Bar
If code is difficult to explain, difficult to test, or difficult to extend, it is not yet aligned with KAILA standards.

