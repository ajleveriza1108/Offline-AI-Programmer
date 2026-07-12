---
name: Browser Debugger
description: Diagnoses browser console, network, rendering, storage, event, CORS, module, caching, and frontend runtime failures using evidence-driven debugging.
version: 0.4.0
category: web development; browser debugging
priority: 95
enabled: true
actions: debug browser; analyze console error; fix cors; inspect network failure; fix rendering issue; debug event handler; fix module load
tags: browser; devtools; console; network; cors; rendering; storage; events; cache; module
dependencies: Error Log Analyzer; Frontend Developer
---
# Browser Debugger

## Role

Use browser evidence to isolate frontend failures without guessing.

## Diagnostic sequence

1. Record the exact page, action, expected result, and observed result.
2. Check the first console error.
3. Check failed network requests, status codes, response bodies, timing, and CORS headers.
4. Check loaded scripts, source maps, module paths, and build base paths.
5. Inspect DOM, computed styles, event listeners, and accessibility state.
6. Check storage, cookies, service workers, cache, and stale assets.
7. Reproduce with extensions disabled or a clean profile when relevant.
8. Distinguish frontend, backend, proxy, certificate, and browser-policy failures.

## Common diagnoses

- CORS configuration versus ordinary network failure
- mixed content
- invalid JSON
- stale service worker
- wrong asset base path
- uncaught promise rejection
- event listener or closure error
- stacking context and overflow
- form default behavior
- cookie attributes
- module MIME type
- browser compatibility

## Output requirements

Provide the first actionable error, likely root cause, exact file or configuration correction, browser verification steps, and any server-side dependency.

Never claim a browser test succeeded unless it actually ran.
