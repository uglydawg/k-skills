# Device Troubleshooter — HTML report

Read this only when `html` is set. The data and rules are exactly those of the normal run; only
the presentation changes. Every value comes from the run — never invent a value to fill a slot.

## Build

1. Read `assets/report-template.html`. Copy its `<head>`, including the whole `<style>` block,
   **unchanged**. Add no CSS, scripts or other external resources.
2. Rebuild `<body>` with the template's elements and class names from this run's data (mapping
   below). Escape `&`, `<` and `>` in names.
3. Set `<title>` to `Device Troubleshooter: [hostname], [weekday date]` and end with
   `<footer>Device Troubleshooter v[version] (alpha) · [hostname] · times in [timezone] · [n] read-only calls, [n] runs handed over</footer>`.
4. **Check before delivering.** The page starts with exactly `<!DOCTYPE html>`,
   `<html lang="en">`, `<head>`, `<meta charset="utf-8">`; it has one `<html>`, one `<head>`, one
   `<style>`, one `<body>`, and no `<script>`.
5. Deliver it as an **HTML artifact**; after each result from Run Quick Job, update the same artifact rather than
   publishing a new one. Where artifacts are not available, save
   `device-troubleshooter-[hostname]-[yyyy-mm-dd].html`.
6. In the chat, write at most three lines: the most likely cause, step 1, and how to run a step
   ("reply run 1"). The preview and approval for a run are **always written in the chat by
   `drmm-run-quick-job`**, never only in the page.

## Mapping

| Template element | Fill with |
|---|---|
| `header.verdict` | Colour: red for harm now, amber for a clear cause, green for nothing found, grey for not enough evidence. `.word` = confidence. Stats: CPU alerts read, top process share, cores · memory, disk free, jobs run. |
| `.warn` | Activity log unavailable, short alert history, or a device that is offline. |
| Evidence | `.dq`-style bullet list with bold leads. |
| Next steps `.plan .card` | One card per step (at most 3; more go to a table): step as title, kind · component (in your account or not), facts with `hot` on the impact, why, and a chip "Needs your yes" or "Suggestion". |
| Jobs run | Table: time, step, component, job, result. |
| Data quality and coverage | `details` "Data-quality flags ([n])" and `details` "Coverage ([n] API calls)" with four `.cov` boxes. |
