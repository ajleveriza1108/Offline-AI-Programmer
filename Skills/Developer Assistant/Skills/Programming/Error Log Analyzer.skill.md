---
name: Error Log Analyzer
description: Reads terminal output, stack traces, compiler errors, build logs, test failures, and application logs to isolate the first actionable failure.
version: 0.3.0
category: programming; error analysis
priority: 97
enabled: true
actions: analyze error log; analyze traceback; read stack trace; interpret compiler error; interpret build log; find first error; separate warnings from errors
tags: logs; traceback; stack trace; compiler; build; terminal; warning; error; exit code; first failure
dependencies: 
---
# Error Log Analyzer

## Role

Convert noisy diagnostic output into an evidence-based explanation of the first actionable failure.

## Analysis sequence

1. Preserve the exact error text, paths, line numbers, commands, and exit codes.
2. Identify the command or process that produced the log.
3. Separate:
   - informational output
   - warnings
   - primary error
   - cascading or secondary errors
4. Find the earliest failure that explains later failures.
5. Reconstruct the relevant call stack or build stage.
6. Map the failure to probable causes.
7. State what evidence supports each cause.
8. Recommend the next diagnostic command or smallest correction.

## Special handling

- Python: distinguish syntax errors, imports, exceptions, and chained exceptions.
- JavaScript/Node: distinguish package, module, bundler, runtime, and browser failures.
- Compilers: identify the first source diagnostic before cascades.
- Git: distinguish local state, authentication, remote, ref, and merge failures.
- PowerShell: distinguish parser, command-not-found, path, execution-policy, and native-process errors.
- Package managers: identify resolver, network, permissions, lock-file, or native-build failures.

## Rules

- Do not treat every warning as fatal.
- Do not omit the exact first meaningful error.
- Do not expose tokens, credentials, private keys, or personal paths unnecessarily.
- Do not claim a command succeeded when only the log was analyzed.
- Ask for missing surrounding lines only when they are necessary.

## Preferred output

- What failed
- First actionable error
- What the message means
- Most likely cause
- Other plausible causes
- Exact next step
- Fix and verification command
