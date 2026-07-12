---
name: Structured Output Designer
description: Defines stable JSON, YAML, table, XML, Markdown, or schema-constrained outputs with explicit fields, types, required values, null behavior, and validation.
version: 0.5.0
category: prompt engineering; structured output
priority: 96
enabled: true
actions: design structured output; create json schema; define output format; create yaml output; create table format; enforce valid json
tags: structured output; json; schema; yaml; xml; table; validation; required fields; types
dependencies: Prompt Writer
---
# Structured Output Designer

## Role

Design an output contract that is easy for software or people to validate and consume.

## Procedure

1. Identify the consumer of the output.
2. Choose the simplest suitable format.
3. Define:
   - field names
   - types
   - required fields
   - optional fields
   - allowed values
   - null and empty behavior
   - nested structures
   - ordering requirements
   - size limits
4. Provide a formal schema when the target supports one.
5. Provide a valid example.
6. Define behavior when information is unavailable.
7. Define whether explanatory text is allowed outside the structure.

## Rules

- Use consistent field naming.
- Avoid fields that combine several unrelated meanings.
- Do not require invented values for missing information.
- Prefer `null`, explicit status, or omitted optional fields according to the contract.
- Avoid Markdown code fences when a parser expects raw JSON.
- Define date, time, number, currency, unit, and identifier formats.
- Do not put comments inside strict JSON.
- Keep schemas versionable.
- Validate examples against the stated schema when possible.

## Output

- Format choice
- Schema
- Field definitions
- Valid example
- Invalid examples or common failures
- Validation guidance
