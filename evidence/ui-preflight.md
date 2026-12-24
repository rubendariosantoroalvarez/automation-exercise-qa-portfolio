# Selenium preflight — 2026-12-23 UTC

- Environment: Linux cloud lab, Python 3.12.16; Selenium 4.35.0.
- The system Chromium launcher referenced a missing binary. The official Chrome for Testing manager downloaded matching Chrome/ChromeDriver version 159.0.8154.112 into an ignored per-project cache.
- Chrome and ChromeDriver independently reported that same version.
- Selenium start with normal sandbox settings, before reaching any external site, using a local `data:text/html` smoke page: **SessionNotCreatedException** (Chrome instance exited).
- Direct Chrome headless diagnostic with local `data:text/html`: 
  `FATAL:chrome/browser/process_singleton_posix.cc:297 ... socket() failed: Operation not permitted (1)`.
  Crashpad also reported `ptrace: Operation not permitted (1)`.
- No browser sandbox was disabled, no ptrace changes were made, no Selenium session reached the practice site. This is a local execution-environment limitation, not an Automation Exercise defect.
- The UI suite collected 66 cases successfully. A run without live opt-in skipped all 66 as intended. No UI case is counted as passed or failed based on these checks.
- Next: use a normal permitted Chrome/ChromeDriver environment or the manually dispatched hosted CI smoke. Run the remainder in bounded serial batches; inspect failures before retrying.
