# FormReady

<div align="center">
  <img src="public/icons/mark.svg" width="80" alt="FormReady logo">
  <h3>Prepare first. Submit with clarity.</h3>
  <p>A private-first, applicant-side preflight desk for forms, scholarships and campus programs.</p>
</div>

[![Node.js 20+](https://img.shields.io/badge/Node.js-20%2B-315f48)](#development)
[![No runtime dependencies](https://img.shields.io/badge/runtime-dependency%20free-315f48)](#architecture)
[![Local-first](https://img.shields.io/badge/privacy-local%20only-315f48)](#privacy)

**[Open FormReady live demo →](https://formready-six.vercel.app/)**

## App preview

![Actual FormReady desktop sample with seven requirement cards and two outstanding actions](docs/preview-desktop.png)

*Actual application screenshot with fictional demonstration data.*

## Who it is for and why it matters

| Audience | Problem | What they can do |
| --- | --- | --- |
| Students applying for internships or ambassador programs | Missing a proof document, portfolio link, or minimum statement length | Paste the requirements, draft answers and filter outstanding items before opening the official form. |
| Scholarship and grant applicants | Multiple constraints spread across an application notice | Track supported limits, required items and manual evidence confirmations in one local checklist. |
| Career mentors or campus application workshops | Reviewing readiness without collecting sensitive answers | Encourage applicants to export a redacted status summary; only the applicant decides what to share. |

**Why use it instead of a blank to-do list?** FormReady connects each supported requirement to the relevant validation rule, highlights conflicts, and reports blockers without exporting draft answers. It is an additional review step, not submission or eligibility verification.

## The problem

Applicants often discover a word limit, missing portfolio link, missing supporting document, or conflicting instruction only after opening a live application form. Ordinary form builders such as [forms.app](https://forms.app/en/features) are designed for the form owner to collect and validate responses. FormReady is for the person **preparing to submit** an existing form: transform the instructions into a self-contained checklist without scraping the original form, granting credentials, or uploading documents.

## What it does

- Converts up to 80 numbered, bulleted, or plain-text requirements into a structured checklist.
- Flags missing required values, basic email and HTTP(S) URL format, supported word/character limits, contradictory length bounds and conflicting required/optional labels.
- Supports self-reported evidence review, blocked items, and optional skipping. It never uploads or examines the underlying documents.
- Shows a live completion summary and a needs-action filter.
- Generates an actual downloadable plain-text status report with all answer values excluded and original labels omitted by default.
- Runs offline after one successful app-shell cache. It has installable PWA metadata and original application icons.

## Quick start

1. Paste one field or instruction per line.
2. Mark optional fields explicitly (`optional` or `not required`). Everything else defaults to required.
3. Click **Create checklist**.
4. Draft values, review evidence, or mark blockers.
5. Check your actual form's requirements before you submit. Download a status report if helpful.

Try the fictional example:

```text
1. Applicant name (required)
2. University email address (required)
3. Portfolio URL (required)
4. Motivation statement (required, min 12 words, max 280 characters)
5. Upload proof of enrollment (required)
6. Confirm program eligibility (required)
7. Additional notes (optional)
```

The sample starts with five completed/skipped items and two requiring action. Expand the statement past 12 words and manually confirm eligibility in the fictional example to reach seven completed/skipped items.

## Mobile experience

<p align="center">
  <img src="docs/preview-mobile.png" width="280" alt="Mobile requirement editor">
  <img src="docs/preview-mobile-status.png" width="280" alt="Mobile preflight progress and checklist">
</p>

The interface uses a warm paper-and-forest palette and an editorial layout so the workspace reads like a practical submission desk, rather than a sales dashboard. Navigation collapses at phone sizes; progress and validation text are stateful, accessible and not color-only.

## Supported requirements

| Input pattern | Behavior |
| --- | --- |
| `required`, `mandatory`, final `*` | Required field |
| `optional`, `not required`, `not mandatory` | Optional unless a contradictory positive required marker is present |
| `min 12 words`, `at least 12 words` | Minimum word count |
| `max 280 characters`, `up to 280 characters` | Maximum character count |
| `email address`, `type: email` | Basic syntactic email check |
| `portfolio URL`, `type: url`, `valid URL` | Plausible HTTP(S) URL; credentials rejected |
| Upload, proof document, consent, eligibility, etc. | Manual confirmation; not automatic verification |

Words are counted by whitespace. Characters are counted as Unicode code points. This may not match a particular provider's counting method. Draft text is limited to 2,000 UTF-16 code units. A minimum that cannot fit in the editor is explicitly routed to manual review of the original form instead of trapping the user in an impossible draft-validation state.

## Architecture

![FormReady architecture: deterministic parsing and user draft feed a local checklist, transparent validation, blocker status and redacted download](docs/architecture.svg)

```mermaid
flowchart LR
  A[Copied instructions] --> B[Deterministic parser]
  B --> C[Client-side checklist]
  D[Draft text and manual status] --> C
  C --> E[Transparent validation]
  E --> F[Progress and blockers]
  E --> G[Redacted text download]
  H[Service worker app shell] --> C
```

| Layer | Implementation |
| --- | --- |
| UI | Semantic HTML, custom CSS, browser DOM APIs |
| Core | Independent ES module, pure parser and validator |
| State | In-memory only; drafts intentionally reset on reload |
| Offline | Service worker with explicit immutable app-shell paths |
| Deployment | Static `dist/`, Vercel configuration included |
| Testing | Native Node test runner; optional Python Playwright end-to-end suite |

## Development

Requirements: Node.js 20 or later.

```sh
npm ci
npm test
npm run build
npm start
```

Open `http://127.0.0.1:4175/`. No API key, backend, account, or database is needed. For a different port set `PORT`.

For a static host, run `npm run build` and serve `dist/` at the domain root over HTTPS. Vercel detects the checked-in `vercel.json` build command and output directory. The server configuration includes a restrictive CSP and disables embedding.

### Browser verification

With Python Playwright installed and a working Chromium binary, start the app and run:

```sh
python tests/browser.py
# Optional: CHROMIUM_PATH=/path/to/chromium python tests/browser.py
```

Browser screenshots in this README were captured from the built app using only the fictional example.

| Verification | Result |
| --- | --- |
| Deterministic unit tests | 16/16 passed |
| Static production build | Passed |
| Fictional sample and edit flow | Passed |
| Actual text file download and default redaction | Passed |
| Conflicting requirements and missing mandatory field | Passed |
| Explicit not-required wording and minimum beyond draft capacity | Passed in unit and browser tests |
| Offline cached-shell reload and new sample | Passed |
| Responsive screen widths 360/375/390/768px | No horizontal overflow |
| Phone menu and guide | Passed in Chromium |
| Physical-device PWA install | Not independently verified |

## Privacy

No network API calls, analytics, or server-side form processing. User requirements and draft values are maintained in browser memory only. The status report excludes answer values by design. Labels can contain private data, so the option to include them is off by default. Do not enter account passwords, government IDs, banking data, medical details, or other sensitive records. The browser itself may retain history or screenshots outside the app's control.

## Limitations

- Not a form-submission service, eligibility checker, universal parser, or document verifier.
- Conditional questions, dates, attachment formats and size limits, jurisdiction-specific rules, and unsupported language patterns require manual review.
- Basic email/URL syntax does not verify ownership, identity, reachability or acceptance.
- Manual proof confirmation is self-reported, not a verified credential.
- The offline cache is only usable after the app shell has loaded successfully. Mobile OS installation has not been tested on physical devices.
- A clean result means only that the supported local checks passed; **always verify the official form**.

## Project

Built by [Tamanash Chakraborty](https://github.com/Tamanash-009). Part of a practical, privacy-conscious developer portfolio.
