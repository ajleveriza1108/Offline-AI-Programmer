# Shared Developer Quality Rules

Before delivering development work, verify:

- The response answers the actual request.
- Every named file and path is consistent.
- Required imports, dependencies, configuration, and commands are included.
- The proposed change preserves unrelated behavior.
- Error handling covers realistic failures.
- Security-sensitive input and secrets are handled safely.
- Platform-specific commands are labeled correctly.
- Assumptions and unverified behavior are visible.
- No claim says that code was run, tested, built, deployed, or pushed without evidence.
- Destructive steps include a warning and recovery path.
- The final instructions are in the order the user should perform them.
