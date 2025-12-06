---
id: 004
title: Ambiguous cd command
stage: general
date: 2025-12-05
surface: agent
model: gemini-1.5-flash
feature: none
branch: 001-physical-ai-book
user: user
command: cd
labels: ["cli", "clarification"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
tests:
---

## Prompt

cd

## Response snapshot

It looks like you've just typed `cd`. Did you intend to change to a specific directory, or would you like to know your current working directory?

## Outcome

- ✅ Impact: Identified and communicated an ambiguous command.
- 🧪 Tests: N/A
- 📁 Files: `history/prompts/general/004-ambiguous-cd-command.general.prompt.md`
- 🔁 Next prompts: Awaiting user's clarification.
- 🧠 Reflection: Proactively seeking clarification for ambiguous commands.

## Evaluation notes (flywheel)

- Failure modes observed: N/A
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
