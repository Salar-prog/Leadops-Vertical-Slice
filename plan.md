# LeadOps Vertical Slice Implementation Plan (VS4-VS8)

## Task 1: Overpass Discovery Adapter
- **Brief**: Implement the Overpass API adapter in `worker/app/adapters/overpass.py`. It should query Overpass for businesses by city and category.
- **RED**: Write `worker/tests/test_overpass.py` asserting that `discover_businesses` returns a list of results from a mock Overpass response.
- **Expected**: `pytest worker/tests/test_overpass.py` fails with `ModuleNotFoundError` or `ImportError`.
- **GREEN**: Implement `discover_businesses` in `worker/app/adapters/overpass.py`.
- **Expected**: `pytest worker/tests/test_overpass.py` passes.
- **Commit**: `feat: implement Overpass discovery adapter`

## Task 2: SQLite Job Queue and Worker Loop
- **Brief**: Implement the job queue logic in `backend/app/crud.py` (or similar) and the worker loop in `worker/app/worker.py`.
- **RED**: Write `worker/tests/test_worker_queue.py` that pushes a discovery job and verifies the worker picks it up and marks it as running/succeeded.
- **Expected**: Test fails because queue logic is missing.
- **GREEN**: Implement `enqueue_job`, `poll_job`, and `update_job_status`. Implement the main loop in `worker/app/worker.py`.
- **Expected**: Test passes.
- **Commit**: `feat: implement SQLite job queue and worker loop`

## Task 3: Enrichment and Qualification Logic
- **Brief**: Implement website extraction in `worker/app/enrichment.py` and qualification logic.
- **RED**: Write `worker/tests/test_enrichment.py` asserting that a website is extracted and a business is qualified based on presence of a specific keyword.
- **Expected**: Test fails.
- **GREEN**: Implement enrichment and qualification.
- **Expected**: Test passes.
- **Commit**: `feat: implement enrichment and qualification logic`

## Task 4: Obscura Fallback
- **Brief**: Integrate Obscura as a fallback when standard HTTP extraction fails.
- **RED**: Write test in `worker/tests/test_obscura_fallback.py` simulating HTTP failure and verifying Obscura is called.
- **Expected**: Test fails.
- **GREEN**: Implement Obscura fallback.
- **Expected**: Test passes.
- **Commit**: `feat: implement Obscura fallback`

## Task 5: CRM and 3D Visualization
- **Brief**: Implement CRM endpoints and a minimal Three.js visualizer in the frontend.
- **RED**: Write backend tests for CRM endpoints. Write a smoke test for the frontend visualizer if possible, or just a mock component test.
- **Expected**: Tests fail.
- **GREEN**: Implement CRM and 3D view.
- **Expected**: Tests pass.
- **Commit**: `feat: implement CRM and 3D visualization`

## Task 6: Outreach and SMTP
- **Brief**: Implement email drafting and SMTP sending.
- **RED**: Write tests for email drafting and mock SMTP sending.
- **Expected**: Tests fail.
- **GREEN**: Implement outreach logic.
- **Expected**: Tests pass.
- **Commit**: `feat: implement outreach and SMTP integration`

## Task 7: Hardening and Evaluation
- **Brief**: Final hardening and metrics.
- **RED**: Write performance and security baseline tests.
- **Expected**: Tests show gaps.
- **GREEN**: Apply hardening.
- **Expected**: Tests pass.
- **Commit**: `feat: final hardening and evaluation`
