# Draft A: proposal to Kaseya (empty-scope rule)

**Status:** draft for Sean O'Dea to send himself. Not sent.

**To:** Kaseya Automation Content Team
**From:** Sean O'Dea
**Subject:** Proposal: no green verdict when a Datto RMM Skill has 0 devices in scope

Hi team,

I ran the Q4 2026 Datto RMM Skills read-only against my test tenant on 1 Dec 2026. On a site with 0 devices, four of them showed a green verdict. I'd like to propose a small wording change, based on a rule you already have in Morning Pulse.

## What the test showed

I ran each Skill against the site RSIT, a real site with 0 devices and 1 open alert (an offline alert for MIA21, a device that isn't in RSIT and didn't turn up in an account-wide hostname search). These four showed a 🟢 headline:

| Skill | Headline |
|---|---|
| drmm-alert-noise-review (v0.2.0) | 🟢 Verdict: CLEAN |
| drmm-disk-space-rescue-and-forecast (v0.1.0) | 🟢 No volumes need action, and none are below the warning level |
| drmm-patch-failure-recovery (v0.1.0) | 🟢 No devices with patch failures: site RSIT has no devices |
| drmm-reboot-debt-finder (v0.1.0) | 🟢 No devices in scope: 0 servers and 0 workstations are waiting on a restart |

Each report did say the site had 0 devices, in the headline or the line under it. The problem is the green icon on a scope where nothing was checked.

In alert-noise, the Skill also ran an account-wide hostname lookup for MIA21, which went beyond the site scope I gave it.

Morning Pulse (v0.3.0) answered "⚪ Verdict: none (site is empty)". Stale & Ghost Devices (v0.2.0) answered "⚪ No verdict: site appears empty". Nothing was written on the tenant in any of these runs.

The green verdicts on a populated account are not the issue. Reboot Debt's normal run returned GREEN after it read 69 online devices and found none with a reboot pending, and that was justified.

One note on method: the empty-scope prompt asked each Skill to "follow the Skill's empty-collection rule". The Skills without one said so in their reports.

## The rule Morning Pulse already has

In `drmm-morning-pulse/SKILL.md`, under "Quit conditions", the last bullet reads:

> - Every collection comes back empty — say the account appears empty; never report green.

Stale & Ghost Devices has the same bullet, ending "never report GREEN".

As written, this bullet would not have fired on RSIT, because one collection (open alerts) had a row. Morning Pulse said so in its own report and left the verdict as "none" anyway. So copying the bullet unchanged would not fix the RSIT case.

## Where the four Skills stand

- **alert-noise** already has a related bullet under "Quit conditions": "Zero alerts in scope — report it; a quiet account is CLEAN only if pages were read." RSIT had 1 alert, so it didn't apply.
- **disk-space, patch-failure, reboot-debt** have a "Quit conditions" section, written as one sentence rather than a bullet list. None of them mentions an empty scope.

## Proposal

Add this rule to the "Quit conditions" section of all four Skills (as a new bullet, or a new clause in the existing sentence):

> - 0 devices in scope (account or site) — say the scope appears empty and give no verdict; never report green. List any alert that has no device in scope as orphaned.

For alert-noise, change the existing bullet so the two rules agree:

> - Zero alerts in scope — report it; CLEAN only if pages were read and at least one device is in scope.

You may also want to tell alert-noise that looking up a device outside the requested scope needs the user's OK, as Morning Pulse did ("That reads outside RSIT, so it needs your OK").

Please put the new text in the body of each SKILL.md and not in the `description` field. By my count, the alert-noise (1,008 characters) and patch-failure (1,003) descriptions are already close to the 1,024-character limit.

I'm happy to re-run the empty-scope case on RSIT once a revised version is available.

Sean
