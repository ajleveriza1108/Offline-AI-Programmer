# Debug Error Workflow

Finds the first meaningful failure, identifies root cause, applies a focused fix, and adds regression protection.

## Stages

1. preserve exact command, environment, error text, path, line, and exit code
2. identify the first actionable failure
3. reproduce with the smallest verified case
4. rank and test root-cause hypotheses
5. apply the smallest safe correction
6. add a regression test
7. verify normal and failure behavior

## Required Skills

- Error Log Analyzer
- Debugger
- Browser Debugger
- Test Generator
- Quality Reviewer

## Preferred Personas

- Senior Software Engineer
- Quality Assurance Engineer
