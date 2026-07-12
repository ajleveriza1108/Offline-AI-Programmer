# Web Development Quality Rules

Before returning web-development work, verify:

- HTML structure is semantic and valid in intent.
- Interactive controls have correct names, roles, states, keyboard behavior, and focus.
- Layout supports narrow screens, long text, zoom, and reduced motion.
- Loading, empty, validation, success, error, and retry states are covered.
- Client and server use the same request and response contracts.
- Server-side validation and authorization are present.
- Queries are parameterized and data constraints protect invariants.
- Browser code contains no secrets.
- XSS, CSRF, CORS, session, file, path, and injection risks were considered.
- Production configuration, health checks, migrations, and rollback are documented when deployment is involved.
- The response does not claim browser, accessibility, security, database, or deployment success without evidence.
