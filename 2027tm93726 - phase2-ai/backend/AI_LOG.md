# AI Usage Log (Phase 2)
> Keep this contemporaneous. Do not backfill after coding.

## Entry 1
Date: 2025-11-09
Tool: Copilot
Task: Generate Pydantic schemas with validators for LoanCreate.
Prompt:
```
Create Pydantic models for LoanCreate with qty>0, due_date>=start_date; include helpful error messages.
```
Output used: Accepted as-is; added custom message for 90-day cap elsewhere.
Reason: Saves boilerplate time; easy to review.

## Entry 2
Tool: Claude
Task: Jest/Pytest tests for availability overlap edge cases.
Prompt:
```
Write unit tests for an overlap function that blocks bookings when dateranges intersect inclusively.
```
Output used: Kept 5 tests, fixed boundary case for same-day return.
Reason: AI missed inclusive bounds; corrected after failing test.

## Entry 3
Tool: Cursor
Task: React admin table with actions; add query invalidation after mutate.
Prompt:
```
Scaffold a React table with Approve/Reject/Issue/Return buttons; use TanStack Query invalidation.
```
Output used: Kept handler patterns; replaced table lib with plain HTML to reduce deps.
