# Evidence analysis (manual CLI)

`python -m ai evidence --screenshot path.png --log path.log --xml path.xml`

Supply at least one file. Optional `--analyze-with-ai` uses the configured enabled provider; only structural counts, fixed exception names/counts and image dimensions/uniformity are transmitted. No pixels, raw log lines, XML text or file paths are sent. Output is a review-only JSON draft. No test result changes. Log inspection is limited to the first 2 MB. A uniform screenshot is not necessarily a defect. Exception categories are hypotheses, not proof. Semantic vision, automatic report integration and live provider validation are not included.
