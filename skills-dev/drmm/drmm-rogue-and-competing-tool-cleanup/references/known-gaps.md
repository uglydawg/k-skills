# Rogue and Competing Tool Cleanup — known gaps

Version 0.2.0

- **Installed is not running.** The connector cannot show whether a tool is running or in use. The Skill says so and leaves the call to the user.
- **The rule for leftover versus live shadow IT is the user's.** Open question from the scope, answered conservatively: only a product the user names counts as a leftover.
- **Second confirmation for removals.** The run request asks Run Quick Job for the tool name typed (and the hostname for servers) because a removal can end the MSP's own access. Open question: whether the product team wants this by default, and whether Run Quick Job honours the request.
- **Catalogue matches names only.** 108 products, matched on the installed software name. The public tools give no process list and no network data, so executable names and domains are not used. A renamed or portable copy is not found. Anything else needs `extra_watch`. Add products by editing `scripts/catalogue.json`; the Skill never edits it.
- **Live read on 9 Dec 2026 through the connector:** two sites, 20 device records, 13 software lists read (11 online, 2 offline), 6 records with no software list set apart, 150 Components read with more pages left. The only matches were UltraVNC on three servers (check first). No other RMM was installed, so the mapped uninstallers were not exercised and no removal was run.
- **Last check-in is often stale.** On the 9 Dec read, 10 of 11 online devices had a `lastSeen` over 24 hours old, and a Datto switch showed offline with the newest `lastSeen` on its site.
- **Generic names can match too much.** Very short or common names were left out on purpose, and short names match as whole words. Check any odd match before acting on it.
- **Uninstallers differ per account and product.** The test account has ConnectWise Automate (LabTech) Agent Uninstaller, ScreenConnect (ConnectWise Control) Uninstaller, TeamViewer Uninstaller, Ninja RMM Agent Uninstaller v2 and N-Able (SolarWinds) N-Central Uninstaller in its first 150 Components; none for VNC, AnyDesk, LogMeIn, Splashtop or Naverisk was seen. Other tools get a plain-words suggestion. Matching is by Component name, so a renamed uninstaller is missed.
- **Software list reads can time out** on large devices; the Skill reports the gap and counts the list as not read. A list whose paging stopped early is partial and never counted clean.
- **Not yet run against a live tenant.** The first live run is the acceptance test.
- **Tool names differ by connector version.** The Skill uses the names the connector lists.
- **Tool results over about 50 KB fail in Claude Desktop**, so page sizes are capped and large scopes are read in parts.
- **Runs depend on `drmm-run-quick-job`.** If it is not installed, the run request is shown for the user to paste there; nothing runs from this Skill.
