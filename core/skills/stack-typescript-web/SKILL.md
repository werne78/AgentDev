---
name: stack-typescript-web
description: >-
  Provides TypeScript and web application engineering conventions (strict TypeScript,
  Vitest/Playwright testing, ESLint, modular component structure, and design-token styling).
  Use when designing, implementing, or testing TypeScript, Node.js, React, Next.js, or Vite projects.
---

# Stack Skill: TypeScript & Web

## Invariants
- Enable `"strict": true` in `tsconfig.json`; avoid `any` (use `unknown` + runtime validation such as Zod at I/O boundaries).
- Keep UI components separated from business logic and API clients (`src/components/`, `src/services/`, `src/domain/`).
- Implement CSS variables / Tailwind tokens directly from `docs/design-spec.md`.
- Prefer deterministic unit tests with `vitest` (or `node:test`) and critical user-journey E2E tests with `playwright`.

## Verification Commands
- Typecheck: `npx tsc --noEmit`
- Lint: `npm run lint` (if defined in `package.json`)
- Tests: `npm test`
- Build: `npm run build`
- Dependency audit: `npm audit --audit-level=high`
