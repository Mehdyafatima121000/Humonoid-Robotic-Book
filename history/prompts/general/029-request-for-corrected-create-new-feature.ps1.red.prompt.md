---
phr_id: 029
title: Request for Corrected create-new-feature.ps1
stage: red
date_iso: 2025-12-06
surface: agent
model: gemini-1.5-pro
feature: none
branch: 001-physical-ai-book
user: user
command: |
  Provide a corrected version of the          ││    `create-new-feature.ps1
labels:
  - script-fix
  - error-resolution
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files_yaml: |
  - .specify/scripts/powershell/create-new-feature.ps1
tests_yaml: |
  - (no tests run/added)
prompt_text: |
  Provide a corrected version of the          ││    `create-new-feature.ps1
response_text: |
  I've analyzed the `create-new-feature.ps1` script and the error encountered. The script is missing definitions for several parameters that the `/sp.specify` command's outline expects.

  Here is a corrected version of `.specify/scripts/powershell/create-new-feature.ps1` that includes the necessary parameters (`-Number`, `-ShortName`, and a positional `FeatureDescription`):
outcome: Provided a corrected version of create-new-feature.ps1 to resolve a persistent error.
evaluation: |
  The user requested a fix for create-new-feature.ps1.
  The agent identified missing parameters in the script's param block and provided a corrected version.
---