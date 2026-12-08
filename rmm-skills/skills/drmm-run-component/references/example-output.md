# Example output — Run Component

**Illustrative only.** Written on 23 Nov 2026 before connector access; it is not from a live
run. Device, site and component names are invented. The fences only mark the example; the
real report is rendered Markdown, not a code block. Replace this with a sanitised live run
once a sandbox tenant is available.

Prompt: *"Run Clear Temp Files on the Northwind Legal workstations, Days = 14"*

**Start-up note**: its own chat message, before the first Datto RMM call:

```
Run Component v0.1.0 · last updated 23 Nov 2026 · WRITE · Datto RMM
Developer note: draft release. It runs components on real devices, so check the preview before you confirm.
Starting: finding the component and the devices. Nothing runs until you confirm the preview in chat.
Tip: say "drmm-run-component readme" for the full guide and all parameters.
```

**Preview:**

````markdown
# Preview: Clear Temp Files
**Component:** Clear Temp Files · Maintenance · "Deletes files older than [Days] days from Windows and user temp folders."
**Variables:** Days = 14

**Changes the device: deletes files** ("Deletes" in the description).

| # | Device | Site | Type | Online | Preview |
|---|---|---|---|---|---|
| 1 | NWL-WS01 | Northwind Legal | Desktop | Online | OK |
| 2 | NWL-WS02 | Northwind Legal | Desktop | Online | OK |
| 3 | NWL-WS03 | Northwind Legal | Laptop | Online | OK |
| 4 | NWL-WS07 | Northwind Legal | Laptop | Offline since 19 Nov | OK — would wait in Datto RMM |

Include or skip NWL-WS07 (offline)? **Reply "run on 4 devices" or "run on 3 devices, skip NWL-WS07".**
````

User: *"run on 3 devices, skip NWL-WS07"*

**Report:**

````markdown
# Run Component: Clear Temp Files
**23 Nov 2026, 10:42 PST** · 3 devices · confirmed by the user at 10:39

## 🟡 Result: 2 of 3 succeeded
Clear Temp Files ran on **NWL-WS01** and **NWL-WS02**. **NWL-WS03** failed: access denied on one user profile folder.

---

## By device
| # | Device | Site | Result | Finished | Output |
|---|---|---|---|---|---|
| 1 | NWL-WS01 | Northwind Legal | Succeeded | 10:40 | Removed 1,204 files (2.3 GB) |
| 2 | NWL-WS02 | Northwind Legal | Succeeded | 10:41 | Removed 388 files (410 MB) |
| 3 | NWL-WS03 | Northwind Legal | Failed | 10:41 | Access to the path '…\AppData\Local\Temp' is denied |
| 4 | NWL-WS07 | Northwind Legal | Not sent | | Skipped by the user (offline) |

---

## Output details
**NWL-WS03** — Failed
- stderr: Access to the path 'C:\Users\[redacted]\AppData\Local\Temp' is denied.
- stdout: Removed 97 files (52 MB) before the error.

---

## Coverage
| Area | Status |
|---|---|
| Component | Found by exact name (1 page of components) |
| Targets | 4 devices in site Northwind Legal (workstations filter); 1 skipped |
| Preview | 4 of 4 OK |
| Submit | 3 sent, each once |
| Status checks | 2 rounds; all finished |

Job UIDs: NWL-WS01: 7f3a…, NWL-WS02: 91c0…, NWL-WS03: 0d5e… · Jobs are logged in Datto RMM under the API user, not the person who confirmed · America/Los_Angeles (from the user) · 14 calls (3 submits) · Run Component v0.1.0 (draft)
````
