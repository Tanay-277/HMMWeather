# Scoped security and attribution review — 2026-12-16

## Remediation follow-up

The category-index error below is now fixed: the training alphabet covers the
largest encoded symbol and reserves a smoothed unknown symbol. Bins/vocabulary
are fitted only to the training partition. Confidence now uses geometric mean
observation likelihood, displayed transition probabilities are no longer clipped,
and evaluation is explicitly labeled raw agreement rather than forecast accuracy.
The original suite and four model/security regression tests pass. Original code
now has an MIT license; external data/dependencies keep their own terms. The
remaining text records the earlier audit rather than current unresolved status.

Scope: repository source and reachable Git objects, checked-in browser diagnostics,
Streamlit settings, data-ingestion files, external data attribution, and existing
model tests. This is not a penetration test of a deployed service.

## Findings and fixes

1. **High: disabled browser request protections.** The checked-in
   `.streamlit/config.toml` disabled CORS and XSRF protection. Both are now enabled;
   detailed client errors are disabled. Deploy the updated configuration to apply it.
2. **High: shared ingestion filenames.** `app.py` and
   `src/application_service.py` used shared upload/archive CSV paths, allowing
   concurrent requests to overwrite each other's input. Default web paths now use
   request-specific temporary directories with cleanup, including failure paths.
   Explicit caller-supplied service output paths remain available for local exports.
3. **Medium: external text in map HTML.** Location labels supplied by geocoding
   were interpolated into Folium popups/tooltips. These labels are now HTML escaped.
4. **Low: committed browser diagnostics.** A Lighthouse report and compressed
   browser trace were removed from the current tree and `session/` is ignored.
   They were checked for provider-key, GitHub-token, bearer-token, private-key,
   local-path and email patterns with no matches. They remain recoverable in Git
   history; history was not rewritten in this shared repository.
5. **Credential checks.** A pattern scan of 76 reachable historical text blobs
   found no matching OpenRouter/OpenAI-style keys, GitHub token prefixes, or PEM
   private-key headers. The two diagnostics were also scanned after decompression
   where applicable. Pattern scans do not establish the absence of every secret.
   `.env` files and Streamlit secrets are excluded from future commits.

## Validation

- `python -m unittest tests.test_security_regressions -v`: two tests passed,
  covering unique temporary paths and cleanup on success/failure.
- `python -m py_compile app.py src/application_service.py`: passed.
- `git diff --check`: passed.
- Existing `python tests/test_suite.py`: data pipeline checks passed; the model
  prediction test failed with `IndexError: index 37 is out of bounds for axis 1
  with size 37`. The model sets its emission alphabet from distinct training
  observations, while later observations can contain another encoded category.
  This pre-existing model issue was recorded, not hidden or fixed by changing tests.

## Limits and deployment follow-up

The request-file and configuration checks do not validate all UI paths or a live
deployment. Existing hosted instances require a redeploy. Unsupervised state
labels, display probability adjustments, heuristic confidence and preprocessing
before the split limit interpretation of evaluation results. Do not advertise
forecast accuracy or production readiness on this evidence.

External data/library credits are in [CREDITS.md](../CREDITS.md); Open-Meteo data
attribution is also shown in the app and included in Open-Meteo-derived text reports.
The copyright holders still need to choose a code license; no license was imposed
on this jointly authored repository during this review.
