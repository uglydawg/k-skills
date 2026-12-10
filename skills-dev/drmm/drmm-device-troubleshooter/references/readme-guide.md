# Device Troubleshooter — readme guide

Use this only in readme mode. Call no Datto RMM tools; this file is the guide. Print the
first two lines and the last line of the start-up note from `SKILL.md`, then this guide, built
from `SKILL.md`, in the same Markdown style as the reports: a `#` title, one `##` heading per
item below, short bullets, and the Parameters as a table.

1. **What it answers** — the question in Goal, in one line; and that it is the companion to
   Device Quick Look that can act.
2. **How it acts — and what it never does** — the three kinds of step (Diagnose, Fix,
   Suggestion); that this skill never runs anything itself: "run 2" opens **Run Quick Job**
   (`drmm-run-quick-job`), which checks the Component and the device, shows an exact preview,
   waits for the user's yes, runs the account's own quick-job Component on this one device and
   checks the result; that it never runs ad hoc or invented code; and that large-impact
   components (agent removal, isolation, passwords, forced restarts) are not proposed for a
   performance problem and carry a bold warning if the user picks one. Where the host shows
   widgets, the yes is a Run / Don't run button on Run Quick Job's confirmation card.
3. **When to use it, and when not** — from the scope and handoff sections.
4. **Parameters** — every row of the Parameters table. Then show these examples exactly, one
   per line:
   - `drmm-device-troubleshooter "NWL-WS07" "Why is this computer so slow"` — diagnose a slow computer
   - `drmm-device-troubleshooter "NWL-WS07" "The disk is full" html` — the same as a styled page
   - `drmm-device-troubleshooter "PCC-LT02" "Can't print"` — printing problems
   - `drmm-device-troubleshooter "PCC-LT02" "Reset the print spooler"` — you name the cause; it checks the evidence once and goes to the fix step
   - `drmm-device-troubleshooter "APP-SRV03" "A service keeps stopping"` — stopped services
   - `drmm-device-troubleshooter "NWL-WS03" "It keeps dropping off the network"` — agent not checking in
   - `run 2` — after a report, hand step 2 to Run Quick Job (you will see exactly what runs and be asked to confirm)
5. **Output** — the output section headers in order, one line each.
6. **Known limits** — one line each, from `references/known-gaps.md`.

Keep it to what a technician needs to decide how to use the skill.

End with **one yes/no offer that names the device and question it would use**, or ask for them
when the user has not given any. Never end with an either/or question.

End the guide with a `## Developer note` section: author Kaseya Automation Content Team;
stage alpha — output and parameters may change between versions, results should be
checked before acting on them, and feedback is welcome.
