# UI/UX Design Specification

**Project:** `<Project Name>`  
**Owner:** `ui-ux`  
**References:** `docs/prd.md`, `docs/architecture.md`  
**Last Updated:** `<YYYY-MM-DD>`

---

## 1. User Flows & Information Architecture
```mermaid
flowchart TD
    Entry["Entry / Home"] --> Core["Primary Workspace"]
    Core --> Detail["Detail / Action"]
```

## 2. Design Tokens
```css
:root {
  --color-bg: #0f172a;
  --color-surface: #1e293b;
  --color-text: #f8fafc;
  --color-muted: #94a3b8;
  --color-accent: #38bdf8;
  --color-success: #22c55e;
  --color-warning: #f59e0b;
  --color-danger: #ef4444;
  --radius-md: 8px;
  --font-sans: Inter, system-ui, sans-serif;
}
```

## 3. Screens & Component Matrix
| Component | Required States | Behavior / Notes |
| :--- | :--- | :--- |
| Primary View | `loading`, `empty`, `populated`, `error` | Responsive desktop (>=1024px) & mobile (<=640px) |

## 4. Accessibility Checklist (WCAG 2.1 AA)
- [ ] Text contrast >= 4.5:1 (normal), >= 3:1 (large/UI controls)
- [ ] Full keyboard navigation & visible focus indicators
- [ ] Semantic HTML landmarks (`header`, `main`, `nav`) & ARIA labels for icon buttons
- [ ] Form inputs have associated `<label>` and clear inline error messages
