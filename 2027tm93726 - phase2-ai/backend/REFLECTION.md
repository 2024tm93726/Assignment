# Reflection (1–2 pages)

## Tools Used & How
- **Copilot** for generating repetitive Pydantic/Type hints and basic FastAPI route scaffolds.
- **Claude** for brainstorming unit test cases around date overlaps.
- **Cursor** for quick React handler boilerplate and query invalidation patterns.

## What AI Generated vs Manual
- **AI-generated**: Initial schemas, some test cases, parts of React admin actions.
- **Manual**: Availability logic, state transitions (approve→issue→return), error handling, DB models, and all integration wiring.

## Did AI Help or Hinder Understanding?
- Helped for speed, **not** for correctness. Availability logic needed domain reasoning; AI suggestions were sometimes off-by-one on date boundaries.

## Issues Integrating AI Output
- Over-eager abstractions (repositories/services) added noise.
- Incorrect default cascades risked deleting loans with equipment deletes (removed).
- Test assertions mismatched inclusive overlaps; fixed after running tests.

## What I Learned Debugging AI Code
- Treat AI output as a sketch; write failing tests first for critical rules (overlap).
- Keep the domain model simple; verify invariants at transitions (approve, issue, return).
- Small, focused prompts yield more trustworthy snippets than “build the whole feature.”
