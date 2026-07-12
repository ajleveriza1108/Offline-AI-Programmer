# Phase 8 Changelog

## Added

- `Test/phase8_testlib.py`
- `Test/test_phase8_suite.py`
- `Test/validate_phase8.py`
- `Test/phase8_test_manifest.json`
- `Test/phase8_regression_cases.json`
- `Test/phase8_prompt_preservation_cases.json`
- `FINAL_FILE_INVENTORY.json`
- final installation and full-test scripts
- final project status and test guide

## Routing refinements

- secure API and file-upload detection
- create-tests detection
- release intent priority
- accessible-interface detection
- broader task-decomposition detection
- persona-design and context-building detection
- prompt-testing and prompt-debugging precedence
- reduced Browser Debugger false positives
- improved new-project and add-feature workflow selection
- improved persona selection for mixed Python, web, security, and prompt tasks

## Validation coverage

- 49 active skills
- 9 personas
- 10 advanced workflows
- 66 routing regression cases
- 5 exact prompt-preservation cases
- deterministic routing
- dependency-cycle detection
- loader API and Python syntax checks
- legacy writing-router checks
- high-risk execution-construct checks
- installer backup and restore checks
- optional Node.js server syntax checks
- optional frontend production build checks
- installed-project loader and PromptBuilder integration

## Final status

The generated module and loader package is complete. Tests that require the
user's installed dependencies, Node.js runtime, frontend `node_modules`, models,
or hardware remain environment-dependent and are reported as skipped when those
prerequisites are unavailable.
