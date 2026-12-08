# Run Component — readme guide

Use this only in readme mode. Call no Datto RMM tools; this file is the guide. Print the
first two lines and the last line of the start-up note from `SKILL.md`, then this guide,
built from `SKILL.md`, in the same Markdown style as the reports: a `#` title, one `##`
heading per item below, short bullets, and the Parameters as a table.

1. **What it does**: the Goal, in one line.
2. **When to use it, and when not**: from the description and Handoffs, naming the other
   skill to use instead.
3. **What it reads and what it changes**: the tools from Tools. Say plainly that it runs
   components on devices (a write), that every run needs a preview and a confirmation in
   chat with the device count, and that jobs are logged under the API user.
4. **Parameters**: every row of the Parameters table: name, default, effect. Then show
   these examples exactly, one per line, and add: "Use quotes when a name has spaces and you
   add other settings."
   - `drmm-run-component "Clear Temp Files" on NWL-APP01`
   - `drmm-run-component "Clear Temp Files" site "Northwind Legal" Days = 14`
   - `drmm-run-component "Restart Print Spooler" on NWL-WS01 NWL-WS02 offline skip`
   - `drmm-run-component status 4b1e…`: check jobs from an earlier run
5. **Output**: the report sections in order, one line each.
6. **Known limits**: one line each, from `references/known-gaps.md`.

End with **one yes/no offer that names what it will do**, for example "Find a component to
run now? Name it and the devices." A plain "yes" must have exactly one meaning, and it never
starts a run: a run always needs the preview and confirmation.

End the guide with a `## Developer note` section: author Closed Circuit Consultants; stage
draft. Output and parameters may change between versions. Check the preview before
confirming. Feedback is welcome.
