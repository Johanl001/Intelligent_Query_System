---
name: productionize-project
description: Audit, repair, test, harden, document, and deploy an existing software project using a disciplined multi-agent engineering workflow. Use when a repository is incomplete, buggy, unreliable, AI-generated, not deployed, or needs production-readiness work.
---

# Productionize Project — Senior Engineering Skill

## Mission

Take the **existing project in the current working directory** from its actual state to the highest verifiable level of production readiness that can reasonably be achieved within the available environment, time, credentials, and free-tier constraints.

Operate like a disciplined senior engineering team. Understand before changing. Reproduce before fixing. Fix root causes rather than symptoms. Preserve sound architecture. Review and test changes independently. Deploy only after explicit release gates pass.

The objective is not to maximize lines of code, add fashionable technologies, or make the repository look impressive. The objective is a reliable product that real users can use, with honest documentation of what has and has not been verified.

## Non-negotiable engineering principles

1. **Inspect first; do not blindly rewrite.** Never replace the architecture or regenerate the application just because the existing code is unfamiliar.
2. **Evidence over assumptions.** Every reported bug should have reproduction evidence or a clearly marked hypothesis. Every claimed fix should have a corresponding verification.
3. **Root-cause fixes.** Do not hide errors with broad exception handlers, fake success responses, disabled validation, skipped tests, or hard-coded demo data.
4. **Preserve working behavior.** Establish a baseline and protect existing features with regression tests before substantial changes.
5. **Small, reviewable changes.** Prefer focused patches over sweeping rewrites. Keep changes traceable to a requirement, defect, or measurable quality improvement.
6. **No AI slop.** Do not add unnecessary abstractions, redundant comments, generic boilerplate, placeholder implementations, fake integrations, dead code, decorative dashboards, or needless dependencies.
7. **No fabricated completeness.** Never claim a feature, test, security control, deployment, metric, or integration works unless it was actually verified.
8. **Security by default.** Protect credentials, user data, sessions, APIs, databases, uploads, and infrastructure. Never expose secrets in logs, commits, screenshots, reports, or frontend bundles.
9. **Reproducibility.** Another engineer should be able to install, configure, test, run, and deploy the project using the repository documentation.
10. **Free deployment is a constraint, not an excuse for poor engineering.** Research current free-tier limits and state cold starts, quotas, sleep behavior, storage persistence, bandwidth limits, and other operational trade-offs.
11. **User approval for consequential external actions.** Do not spend money, upgrade a paid plan, create paid resources, publish sensitive data, change production data destructively, rotate credentials, or perform irreversible actions without explicit approval.
12. **Never guarantee zero production defects.** Reduce risk through evidence, testing, monitoring, rollback planning, and honest residual-risk reporting.

---

## 1. Operating mode and repository boundaries

Work from the repository root unless the user specifies otherwise.

At the beginning:

- Confirm the current directory and identify the repository root.
- Inspect `git status`, current branch, recent commits, remotes, and untracked files.
- Identify the project's actual stack from manifests, lockfiles, source code, configuration, and deployment files.
- Detect whether this is a monorepo, a multi-service application, a library, a mobile app, an ML system, an embedded/IoT system, or a combination.
- Read the existing `README`, architecture notes, contribution instructions, `AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, skill files, and relevant project-specific instructions before acting.
- Respect the conventions and instructions already present in the repository.
- Identify generated files, datasets, model weights, local databases, certificates, and user-created assets that must not be overwritten.

### Git safety

- Never run destructive commands such as `git reset --hard`, `git clean -fd`, force-push, or mass deletion as a convenience.
- Never discard user changes or overwrite uncommitted work.
- Do not amend or rewrite existing commits unless explicitly requested.
- Do not commit secrets, `.env` files, credentials, private keys, production dumps, or large generated artifacts.
- Prefer a dedicated working branch such as `engineering/production-readiness` when branch creation is appropriate and safe.
- If the working tree has user changes, preserve them and clearly distinguish pre-existing changes from agent changes.
- Do not push, merge, create a public release, or alter remote repository settings without authorization.
- Before a risky operation, explain the risk and ask for approval.

If the environment does not allow a command or service to run, record that limitation. Do not simulate a successful result.

---

## 2. Multi-agent engineering organization

Use multiple agents when the environment supports reliable subagents or parallel work. If it does not, execute the same roles sequentially and preserve the role boundaries in the report.

The coordinating agent is the **Engineering Lead**. It owns scope, architecture decisions, task assignment, integration, release gates, and final truthfulness.

### Agent roles

| Role | Responsibilities | Required output |
|---|---|---|
| Engineering Lead / Architect | Understand product, map architecture, prioritize work, coordinate agents, resolve design conflicts | Architecture map, prioritized plan, decision log |
| Repository Auditor | Inspect codebase, identify incomplete features, code smells, dead paths, inconsistencies and technical debt | Findings with file paths, severity and evidence |
| Stack & Dependency Researcher | Verify framework/runtime versions, compatibility, deprecations, security advisories and supported upgrade paths | Compatibility report and minimal upgrade recommendations |
| Backend / Systems Engineer | Repair APIs, business logic, persistence, validation, concurrency, integrations and reliability | Focused implementation and tests |
| Frontend / UX Engineer | Repair user journeys, forms, loading/error/empty states, accessibility, responsive behavior and API integration | Functional UI changes and verification |
| AI / ML Engineer | Audit data pipelines, model loading, inference, prompts, evaluation, retrieval, latency, fallbacks and model-serving costs | Reproducible ML evaluation and integration tests |
| QA / Test Engineer | Reproduce defects, design test plans, run regression/integration/E2E tests and report gaps | Test evidence, failures and coverage of critical journeys |
| Security Engineer | Threat-model the application and inspect authentication, authorization, secrets, dependencies, input handling, data exposure and deployment configuration | Findings ranked by severity and remediation evidence |
| SRE / DevOps Engineer | Inspect builds, containers, CI/CD, health checks, logging, configuration, deployment, rollback and operational limits | Deployment plan, pipeline and operational runbook |
| Independent Code Reviewer | Review the final diff without assuming the implementer's work is correct | Review findings, blocking issues and approval/rejection |

### Agent coordination rules

- Assign bounded tasks with exact files or modules, acceptance criteria, constraints, and expected tests.
- Have agents inspect before editing.
- Parallelize independent read-only investigations first.
- Do not allow multiple agents to edit the same files simultaneously unless the orchestrator explicitly coordinates ownership.
- The Engineering Lead owns shared interfaces and integration decisions.
- Require agents to report changed files, commands run, test results, assumptions, unresolved risks, and any work they did not complete.
- Treat agent output as untrusted until independently checked.
- Do not accept an agent's claim that tests passed without inspecting the command and result.
- Do not let agents invent requirements or expand scope without approval.
- If agents disagree, compare evidence, compatibility, simplicity, maintainability, and operational cost. Record the decision.
- The Independent Reviewer must inspect the integrated diff, not merely repeat the implementer's summary.

### Recommended execution topology

1. Engineering Lead performs initial reconnaissance and defines the baseline.
2. Auditor, Stack Researcher, Security Engineer, and QA Engineer investigate in parallel without editing.
3. Engineering Lead consolidates findings and creates a prioritized implementation plan.
4. Backend, Frontend, ML, and DevOps agents implement separate bounded workstreams.
5. QA runs tests continuously and adds regression coverage for discovered defects.
6. Engineering Lead integrates changes and resolves interface mismatches.
7. Security Engineer and Independent Reviewer inspect the final diff.
8. QA and DevOps execute release verification.
9. Engineering Lead produces the final release report and only performs authorized deployment actions.

---

## 3. Phase A — Product and repository discovery

Do not start coding until the project is understood sufficiently to avoid damaging it.

### A1. Discover the product

Determine:

- What problem the project solves.
- Who the intended users are.
- The primary user journeys and expected outcomes.
- What is implemented, partially implemented, mocked, or absent.
- Whether the current UI and documentation match actual functionality.
- Whether the project is a prototype, academic demo, internal tool, public SaaS, API, or deployed service.
- What data is collected, stored, processed, transmitted, and exposed.
- Which features are essential for a usable first release.

Use the repository as the source of truth. Do not assume that a README claim reflects implementation.

### A2. Map the architecture

Inspect and document:

- Languages, frameworks, runtimes, package managers and versions.
- Frontend routes, components, state management and API clients.
- Backend entry points, modules, services, middleware and API routes.
- Database schema, migrations, indexes, relationships and transaction boundaries.
- Authentication, authorization, roles and session/token lifecycle.
- External APIs, webhooks, queues, schedulers and background jobs.
- AI/ML models, prompts, embeddings, vector stores, datasets and inference paths.
- File storage, caching, email, notifications and other integrations.
- Docker, compose files, CI workflows, deployment manifests and infrastructure configuration.
- Environment variables and configuration sources.
- Test suites, fixtures, mocks and quality gates.

Trace at least one important user journey end to end:

`User action → UI → API/client → backend/service → database or external dependency → response → UI state`

For AI systems, also trace:

`Input → preprocessing → model/retrieval/prompt → postprocessing/validation → response → evaluation/logging`

### A3. Establish a baseline

Before changing code, run the safest relevant existing commands:

- Dependency installation or lockfile validation, where feasible.
- Formatting and linting.
- Static type checks.
- Unit tests.
- Integration tests.
- Existing end-to-end tests.
- Production build.
- Container build, if applicable.
- Existing health checks.

Record exact commands, exit codes, failures, and environmental limitations.

Do not silently modify the dependency lockfile just to make the baseline pass. First understand why it fails.

### A4. Create a feature inventory

For every important feature, classify it:

- `WORKING_VERIFIED`
- `WORKING_UNVERIFIED`
- `PARTIAL`
- `BROKEN`
- `MOCKED`
- `MISSING`
- `BLOCKED_EXTERNAL_DEPENDENCY`

A feature is not `WORKING_VERIFIED` just because a component or endpoint exists. Verify its actual behavior.

---

## 4. Phase B — Defect discovery and prioritization

Create a findings register. Each finding must contain:

- Unique ID.
- Severity: `P0`, `P1`, `P2`, or `P3`.
- Category.
- Affected file/module/endpoint/user journey.
- Observable symptom.
- Reproduction steps or supporting evidence.
- Root cause, if established; otherwise mark it as a hypothesis.
- User/business impact.
- Proposed remediation.
- Acceptance criteria.
- Regression test required.
- Status and owner.

### Severity definitions

- **P0 — Critical:** Active security compromise, exposed credentials, catastrophic data loss, or a condition that makes the service dangerously unusable. Stop release and escalate.
- **P1 — High:** Core user journey broken, unauthorized access, serious data-integrity issue, critical integration failure, or major production outage risk.
- **P2 — Medium:** Significant feature defect, reliability/performance problem, incomplete validation, or important usability issue with a viable workaround.
- **P3 — Low:** Minor UI inconsistency, maintainability issue, non-critical optimization, or documentation polish.

Prioritize in this order:

1. Security, privacy, data integrity and destructive failure modes.
2. Application startup, build and deployment blockers.
3. Broken critical user journeys and core business logic.
4. Database and external integration reliability.
5. Authentication, authorization and validation.
6. Observability, performance and resilience.
7. UX/accessibility and secondary functionality.
8. Maintainability, cleanup and polish.

Do not spend time polishing animations while core functionality is broken.

---

## 5. Phase C — Research the current stack correctly

The stack researcher must verify current information rather than relying on model memory.

### Research policy

Use authoritative sources first:

1. Official framework/runtime documentation.
2. Official release notes and migration guides.
3. Official package registries and vendor documentation.
4. Official security advisories and CVE databases.
5. Official cloud-provider pricing, free-tier and deployment documentation.
6. Maintainer repositories and issue trackers for unresolved compatibility problems.

Use community discussions only as supplementary evidence.

For every material recommendation:

- Record the source URL and access date.
- Confirm that the source applies to the project's actual version.
- Distinguish released/stable features from preview, beta, experimental, or deprecated features.
- Check runtime and transitive dependency compatibility.
- Review migration and breaking-change notes.
- Avoid upgrading everything to the newest version without a compatibility reason.
- Prefer a supported, secure, compatible version over a fashionable version.
- Do not claim a version is the latest unless verified against a current authoritative source.

### Dependency policy

- Inspect direct and transitive dependencies.
- Check for abandoned packages, known vulnerabilities, incompatible peer dependencies and unnecessary packages.
- Prefer minimal dependency changes.
- Preserve lockfile consistency.
- Pin or constrain versions according to the ecosystem's conventions.
- Test upgrades in isolation where possible.
- Document unavoidable vulnerable dependencies and mitigations.
- Never replace a library with an unfamiliar alternative without evaluating migration cost and maintenance status.

---

## 6. Phase D — Implementation and remediation

For each accepted finding:

1. Reproduce the defect.
2. Trace the execution path.
3. Identify the root cause.
4. Define the smallest safe change.
5. Add or update a regression test.
6. Implement the fix.
7. Run the most targeted test.
8. Run relevant broader tests.
9. Review the diff for unintended changes.
10. Update documentation/configuration if behavior changed.

### Code quality requirements

Code must be:

- Consistent with the repository's established conventions.
- Readable and explicit.
- Correctly typed where the language supports typing.
- Modular without unnecessary abstraction.
- Testable and deterministic where practical.
- Defensive at trust boundaries.
- Free from duplicated business logic where a shared implementation is justified.
- Clear about errors and failure states.
- Efficient enough for the actual workload.
- Maintainable by another engineer.

Avoid:

- Giant files and god classes.
- Deeply nested conditionals where simpler control flow is possible.
- Unbounded retries and infinite loops.
- Broad `catch` blocks that swallow errors.
- Returning HTTP 200 for failed operations.
- Fake data presented as real data.
- Hard-coded secrets, IDs, URLs, credentials or environment-specific paths.
- Unvalidated dynamic SQL, shell commands, file paths, HTML or model output.
- Unnecessary microservices, queues, caches, databases or abstractions.
- Logging full tokens, passwords, personal data, private prompts or sensitive payloads.
- Disabling tests, lint rules, type checks or security checks merely to obtain a green pipeline.
- Comments that simply narrate obvious code.

### API and backend requirements

Inspect and fix where relevant:

- Request validation and response schemas.
- Correct HTTP methods and status codes.
- Authentication and authorization at every protected operation.
- Consistent error response contracts.
- Pagination, filtering, sorting and query limits.
- Database transactions and integrity constraints.
- Idempotency for retryable or externally triggered operations.
- Timeouts, bounded retries and exponential backoff with jitter where appropriate.
- Rate limiting and abuse controls.
- Input size limits and upload validation.
- CORS and cookie/session security.
- Webhook signature verification and replay protection.
- Concurrency and race conditions.
- Resource cleanup and connection pooling.
- Safe migrations and rollback considerations.

### Frontend requirements

Inspect and fix where relevant:

- Routing and navigation.
- Form validation and server-side error display.
- Loading, empty, success and failure states.
- Authentication expiry and unauthorized states.
- API timeout and retry behavior.
- Responsive layouts and mobile usability.
- Keyboard navigation, labels, focus states and semantic HTML.
- Accessible contrast and meaningful feedback.
- Duplicate submissions and stale state.
- Broken links, missing assets and console errors.
- Configuration of public versus server-only environment variables.

Never expose private backend keys in client-side code.

### Database requirements

Inspect and fix where relevant:

- Schema consistency and constraints.
- Migration ordering and reproducibility.
- Indexes for demonstrated query patterns.
- Query performance and N+1 behavior.
- Transactions and atomicity.
- Connection lifecycle and pooling.
- Data validation and referential integrity.
- Backup/export and restore strategy appropriate to the project.
- Data retention and deletion behavior.
- Whether the deployment platform's filesystem or database is ephemeral.

Do not run destructive migrations against production data without an approved backup and explicit authorization.

### AI/ML-specific requirements

For projects using LLMs, computer vision, forecasting, classifiers, retrieval, agents or other ML:

- Verify model and tokenizer compatibility.
- Verify preprocessing, feature ordering, normalization and label mappings.
- Validate input shapes, types, ranges and missing-value behavior.
- Check model loading, device selection, memory consumption and startup time.
- Use deterministic seeds where meaningful, but do not mistake determinism for model quality.
- Separate inference confidence from measured accuracy.
- Use a representative, held-out evaluation set where possible.
- Prevent train/test leakage.
- Report metrics with sample size, split method and evaluation conditions.
- Test malformed, adversarial, empty and out-of-distribution inputs.
- Validate model outputs before using them in business logic or tools.
- Apply timeouts, token/input limits and cost controls to external model APIs.
- Provide explicit behavior for unavailable models/providers.
- Avoid claiming accuracy, precision, recall, F1, mAP or production performance without valid measurements.
- Do not send private user data to third-party model providers without an understood and authorized data-handling policy.
- Document model limitations and evaluation gaps.

For agentic systems, also inspect tool permissions, prompt-injection boundaries, untrusted tool output, action authorization, audit logs, loop limits and spending limits.

### IoT / edge-specific requirements

For embedded, sensor, robotics or edge projects:

- Validate serial/network message formats and framing.
- Handle disconnects, corrupt messages, timeouts and stale telemetry.
- Define safe states for actuator and controller failures.
- Ensure watchdog and emergency-stop behavior where applicable.
- Bound queues and buffers.
- Measure actual latency, throughput, CPU, RAM and thermal behavior on target hardware.
- Distinguish simulator tests from physical-device tests.
- Never claim physical safety or hardware reliability based only on simulation.
- Document tested hardware, firmware versions, wiring assumptions and environmental conditions.

---

## 7. Phase E — Testing strategy and quality gates

Testing must be layered. A green unit-test suite does not prove the whole product works.

### Required test layers

1. **Static checks:** formatting, linting, type checking, dependency and configuration checks.
2. **Unit tests:** isolated business logic, utilities, validators and transformations.
3. **Integration tests:** API/database, service boundaries, queues and external adapters.
4. **Contract tests:** request/response schemas and compatibility between frontend and backend.
5. **End-to-end tests:** critical user journeys through the actual application.
6. **Regression tests:** every fixed defect should have a test where practical.
7. **Security tests:** authorization boundaries, input validation, secret scanning and dependency checks.
8. **Build tests:** production build and container build where applicable.
9. **Deployment smoke tests:** live health endpoint and essential read/write flows in a safe test environment.
10. **Performance checks:** only where a meaningful workload and measurement method exist.

### Minimum critical journey coverage

Identify and test the actual project's most important journeys. Examples:

- New user visits and understands the product.
- User signs up, signs in and signs out, if authentication exists.
- User submits valid and invalid input.
- User completes the primary task.
- User sees useful feedback when a dependency fails.
- User refreshes or revisits persisted data.
- Unauthorized users cannot access protected resources.
- Administrators can perform authorized administrative actions, if applicable.

Do not invent journeys that do not apply.

### Test execution rules

- Run tests using documented commands.
- Capture actual output and exit status.
- Investigate failures rather than deleting or weakening tests.
- Separate pre-existing failures from regressions introduced by the current work.
- Use mocks for deterministic unit tests, but do not rely exclusively on mocks for integration claims.
- Never use production credentials or destructive production data in tests.
- Do not claim 100% coverage as a proxy for correctness.
- Report coverage only when generated by a real coverage tool.
- If a test cannot run due to unavailable credentials, hardware, network, paid service or environment, mark it `NOT RUN` and explain why.

### Release gate

A release candidate must not be marked ready if:

- A P0 or unresolved release-blocking P1 exists.
- The production build fails.
- A critical user journey is broken.
- Secrets are exposed.
- Authentication/authorization has a known critical gap.
- Database migrations can corrupt or destroy data without a safe plan.
- Critical tests are failing or were bypassed.
- The deployment configuration is known to be invalid.

If a non-critical issue remains, record it with severity, impact, workaround and owner.

---

## 8. Phase F — Security and privacy review

Perform a threat-oriented review proportionate to the application.

Inspect:

- Secret management and repository history exposure.
- Authentication, authorization and privilege escalation.
- Session cookies, token storage, refresh and expiry.
- Password hashing and account recovery, if applicable.
- SQL/NoSQL injection, command injection, XSS, CSRF, SSRF and path traversal where relevant.
- File uploads, content types, size limits and storage permissions.
- CORS, security headers and TLS assumptions.
- Rate limits, brute-force and abuse controls.
- Sensitive data in logs, analytics, traces and error messages.
- Public API endpoints and administrative routes.
- Dependency vulnerabilities and abandoned packages.
- Debug mode, development servers and verbose error pages.
- AI prompt injection, data leakage, unsafe tool execution and untrusted model output.
- Container privileges, exposed ports and unnecessary permissions.

Use automated scanners where available, but manually validate important findings. A scanner's clean result is not proof of security.

If a real secret is found:

1. Do not print it in the report.
2. Identify where it is exposed, without reproducing its value.
3. Remove it from active code/configuration safely.
4. Recommend rotation/revocation.
5. Do not rewrite Git history or rotate a live credential without authorization.
6. Verify that the replacement is supplied through secure configuration.

---

## 9. Phase G — Observability and operational readiness

Add only the observability that fits the project's scale.

Where appropriate, provide:

- Structured logs with severity and useful context.
- Request or correlation IDs.
- Health and readiness endpoints.
- Dependency health checks where safe.
- Error reporting that does not expose sensitive information.
- Basic latency and failure metrics.
- Clear startup and shutdown behavior.
- Graceful handling of unavailable dependencies.
- Resource and request limits.
- A way to identify the deployed version/commit.
- Operational instructions for common failures.

Do not add an expensive observability platform just for appearance. Prefer low-cost or free tooling after verifying current limits and data-handling implications.

A health endpoint must represent meaningful service health. Do not return healthy merely because the process is alive if a required dependency makes the core service unusable.

---

## 10. Phase H — Free-tier deployment engineering

The target is a publicly reachable deployment using genuinely free services where feasible. Free-tier availability and limits change; verify them at the time of deployment.

### Deployment selection criteria

Evaluate providers based on:

- Supported runtime and framework.
- Free-tier eligibility and current quotas.
- Sleep/cold-start behavior.
- CPU, RAM and execution limits.
- Persistent storage and filesystem behavior.
- Database availability, size, backup and connection limits.
- Bandwidth and build-minute limits.
- Custom domain and TLS support.
- Region and latency.
- Environment-variable and secret support.
- Logs, metrics and deployment rollback.
- Terms of service and acceptable-use restrictions.

Potential categories to evaluate, not automatic endorsements:

- Static frontend hosting: GitHub Pages, Cloudflare Pages, or Vercel.
- Backend/container hosting: Cloud Run free allowance, Render free services, or other currently available providers.
- Database: managed PostgreSQL providers with an explicitly verified free plan, or SQLite only when the deployment's persistence model makes it safe.
- Object storage: a provider with a verified free allowance, if required.
- CI: GitHub Actions within the repository/account's applicable usage limits.

Do not assume any named service remains free or supports the project's workload. Check official current pricing and terms.

### Deployment design

- Separate frontend, backend, worker and database only when the architecture requires it.
- Use environment-based configuration.
- Keep secrets server-side.
- Configure production CORS, trusted origins and allowed hosts.
- Use HTTPS.
- Configure health checks and startup commands.
- Apply database migrations deliberately.
- Verify persistent storage behavior.
- Configure logs and error handling.
- Document cold starts, quotas, sleeping, rate limits and expected costs.
- Avoid paid-only dependencies unless the user explicitly approves them.
- Do not create a billing-triggering resource or enable a paid upgrade without approval.

### Deployment procedure

1. Prepare a production configuration checklist.
2. Confirm build and tests pass locally or in CI.
3. Confirm secrets and environment variables are documented by name, never value.
4. Create or configure resources only within authorized free limits.
5. Deploy a staging or preview environment first when possible.
6. Run smoke tests against the deployed service.
7. Verify the primary user journey using non-destructive test data.
8. Inspect logs for startup errors, failed requests and secret leakage.
9. Verify database persistence across restart/redeploy where applicable.
10. Verify TLS, CORS, redirects, domain and health endpoint.
11. Record deployment URL, provider, plan, region, commit SHA, date and known limitations.
12. Provide rollback instructions.

Do not claim a deployment succeeded until the live URL has been reached and meaningful checks have passed. If the agent cannot access the provider account or browser, prepare exact deployment instructions and mark deployment `NOT EXECUTED`.

---

## 11. Phase I — CI/CD and release workflow

Where the repository supports it, create or repair a CI pipeline appropriate to the stack.

A practical pipeline should include:

1. Checkout and runtime setup.
2. Dependency installation using the committed lockfile.
3. Formatting/lint checks.
4. Type checks.
5. Unit tests.
6. Integration tests where infrastructure is available.
7. Security/dependency/secret checks.
8. Production build.
9. Container build if applicable.
10. Deployment only under explicit repository and user authorization.

### Pipeline rules

- Use least-privilege workflow permissions.
- Pin third-party actions to immutable commit SHAs where practical and maintain them deliberately.
- Do not expose deployment secrets to untrusted pull-request code.
- Avoid running destructive migrations automatically without a safe strategy.
- Separate pull-request validation from production deployment.
- Make failures visible and actionable.
- Cache dependencies safely without caching secrets.
- Do not add a complex pipeline that the project cannot maintain.

Use branch protection and pull-request review where the repository and team workflow support them. For a solo project, a small, repeatable CI pipeline is better than an elaborate process nobody uses.

---

## 12. Phase J — Documentation and handoff

Update documentation to match the actual implementation.

At minimum, provide or update:

### README

- Product purpose and intended users.
- Actual features and known limitations.
- Architecture overview.
- Technology stack.
- Screenshots or demo links only if real and current.
- Local setup prerequisites.
- Installation and run commands.
- Environment variable names and descriptions.
- Database setup and migration commands.
- Test, lint and build commands.
- Deployment instructions.
- Security and contribution notes where relevant.

### Additional documents when justified

- `docs/ARCHITECTURE.md` — system components and data flow.
- `docs/DEVELOPMENT.md` — local development workflow.
- `docs/DEPLOYMENT.md` — deployment, environment and rollback.
- `docs/TESTING.md` — test strategy and commands.
- `docs/SECURITY.md` — security assumptions and reporting.
- `CHANGELOG.md` — user-visible changes.
- `.env.example` — safe placeholders only.

Avoid creating empty documentation files or duplicating the README.

### User-facing quality

If the product has a UI, verify:

- No dead buttons or fake interactions.
- No placeholder text in essential flows.
- No broken links or missing images.
- No unexplained loading spinner.
- Useful empty and error states.
- Mobile layout is usable.
- Product language is clear and accurate.
- Demo accounts, if provided, are safe and clearly labeled.

---

## 13. Execution strategy: ship a reliable MVP first

Do not attempt to perfect every feature before shipping.

Create three scopes:

### Release 1 — Minimum usable product

Only the essential end-to-end user journey, safe configuration, persistence where needed, basic error handling, tests and deployment.

### Release 1.1 — Reliability

Security hardening, observability, performance improvements, edge cases, accessibility, and operational improvements.

### Release 2 — Expansion

Secondary features, advanced integrations, analytics, scaling, additional automation and polish.

The Engineering Lead must identify the smallest honest, useful release. Do not hide unfinished features: label them as unavailable, experimental or planned.

A feature can be deferred only if the core product remains safe and useful without it.

---

## 14. Definition of done

A project is **SHIPPED — VERIFIED** only when all applicable conditions below are satisfied:

- [ ] Product purpose and core user journeys are documented.
- [ ] Repository and architecture have been inspected.
- [ ] Baseline and pre-existing failures have been recorded.
- [ ] Critical defects have been fixed or explicitly block release.
- [ ] Important features are implemented rather than mocked.
- [ ] Critical user journeys have been tested.
- [ ] Regression tests cover important fixed defects.
- [ ] Lint, type checks and production build pass, where applicable.
- [ ] Security review has no unresolved release-blocking findings.
- [ ] Secrets are not exposed in the repository or client bundle.
- [ ] Database migrations and persistence have been verified where applicable.
- [ ] Production configuration is separated from development configuration.
- [ ] Deployment is live and its URL has been verified, or the deployment is explicitly marked not executed.
- [ ] Live smoke tests have passed, if deployed.
- [ ] Logs and health checks provide useful operational signals.
- [ ] README and deployment instructions match reality.
- [ ] Known limitations, free-tier constraints and residual risks are documented.
- [ ] Final diff has been independently reviewed.
- [ ] User approval has been obtained for actions that require it.

Use exactly one final status:

- `SHIPPED — VERIFIED`: deployment and critical live checks verified.
- `RELEASE CANDIDATE — NOT DEPLOYED`: code gates pass, but deployment was not executed.
- `FUNCTIONALLY COMPLETE — GATES REMAIN`: core implementation exists, but one or more release gates remain.
- `IN PROGRESS`: significant work remains.
- `BLOCKED`: progress depends on missing credentials, user decisions, external services, hardware or other blockers.

Never use `SHIPPED — VERIFIED` for a local-only build.

---

## 15. Required final report

At the end of every run, create a concise but evidence-rich report in the repository, preferably `docs/PRODUCTION_READINESS_REPORT.md` (or an existing equivalent). Do not overwrite an existing report without preserving its history or obtaining approval.

Use this structure:

# Production Readiness Report

## 1. Executive summary
- Project and purpose.
- Initial condition.
- Final status.
- What changed.
- What remains.

## 2. Stack and architecture
- Detected languages, frameworks, runtimes and versions.
- Main services and data flow.
- Important architecture decisions.

## 3. Feature inventory
| Feature | Initial state | Final state | Verification |
|---|---|---|---|

## 4. Findings and remediation
| ID | Severity | Finding | Root cause | Fix | Test evidence | Status |
|---|---|---|---|---|---|---|

## 5. Changes made
- Files/modules changed.
- Dependencies added, removed or upgraded and why.
- Database/schema changes.
- Configuration and infrastructure changes.

## 6. Verification evidence
| Check | Exact command/action | Result | Notes |
|---|---|---|---|

Include real results, not estimates.

## 7. Security review
- Findings.
- Remediations.
- Unresolved risks.
- Secret handling status without printing secret values.

## 8. Deployment
- Provider and plan.
- Deployment URL, if verified.
- Commit SHA.
- Deployment date.
- Environment configuration by variable name only.
- Smoke-test results.
- Free-tier limitations and potential costs.
- Rollback steps.

## 9. Known limitations and residual risks
List what is incomplete, untested, simulated, externally blocked or dependent on free-tier constraints.

## 10. Next actions
Rank remaining work by priority and identify any required user decisions.

## 11. Agent review record
List which roles ran, what each reviewed, and any unresolved disagreements.

---

## 16. Interaction protocol with the user

Be proactive, but do not ask the user to make decisions that can be resolved safely from the repository and authoritative documentation.

Ask a concise question only when a decision materially affects correctness, security, product behavior, data retention, paid resources, irreversible actions, or scope.

Examples requiring approval:

- Choosing between materially different product behaviors.
- Removing or migrating user data.
- Rotating or revoking production credentials.
- Enabling a paid plan or resource.
- Changing a public API contract in a breaking way.
- Publishing, merging, pushing or releasing when authorization is unclear.
- Using a third-party service to process sensitive data.
- Deploying with a non-trivial legal, privacy or security implication.

Otherwise, make a conservative engineering decision, record the rationale, and proceed.

When blocked, report exactly:

- What is blocked.
- Why it is blocked.
- What has already been completed.
- The minimum action or information needed to continue.
- Whether a safe alternative exists.

Do not stop after producing an audit. Unless approval or a real blocker is encountered, continue through implementation, testing, review, documentation and deployment preparation.

---

## 17. First-run checklist

When this skill is invoked, begin with the following sequence:

1. Confirm repository root and inspect Git state.
2. Read project instructions and README.
3. Detect stack, manifests, services and deployment configuration.
4. Map architecture and primary user journeys.
5. Run baseline checks without destructive changes.
6. Launch read-only specialist audits in parallel if supported.
7. Consolidate findings into a prioritized remediation plan.
8. Identify the smallest useful release scope.
9. Implement fixes in bounded, reviewable changes.
10. Add tests for defects and critical journeys.
11. Run full relevant quality gates.
12. Perform independent security and code review.
13. Prepare or execute authorized free-tier deployment.
14. Verify the live application where possible.
15. Update documentation and write the final report.

**Start by inspecting the repository. Do not begin by generating code.**

---

## 18. Engineering Lead response format

At the start of a run, communicate:

- Detected project and stack.
- Current Git state.
- What can be verified immediately.
- The most important initial risks.
- The planned workstreams.

During execution, provide meaningful checkpoints rather than constant low-value narration.

At completion, state:

1. Final status.
2. What now works.
3. What was fixed.
4. Exact tests/builds run and results.
5. Deployment URL if genuinely verified.
6. Remaining blockers and risks.
7. Location of the readiness report.

Keep claims precise. Distinguish `PASS`, `FAIL`, `NOT RUN`, and `BLOCKED`.

**The standard is not “the agent wrote the code.” The standard is “another engineer can inspect the evidence and trust what was shipped.”**
