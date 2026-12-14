"""Build artifacts/skills-checklist-<date>.html from jira/, the Skill folders and the LIVE dict below.
Run: python3 _tools/checklist.py   (update LIVE after each live run in skill-tests/)
"""
import re, html, os, datetime
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TODAY = datetime.date.today()
DAY = f"{TODAY.day} {TODAY:%b %Y}"
init = open('jira/01-initiative-RMM-31254.md').read()
rows = [dict(id=m[1], name=m[2].strip(), prod=m[3].strip(), kind=m[4], needs=(m[5] or '').strip(), status=m[6])
        for m in re.finditer(r'^\| (Q[14][AB]?-[A-Z]{2}-\d) \| ([^|]+) \| ([^|]+) \| (Find|Fix) \|(?: ([^|]+) \|)? (Confirmed|Proposed) \|', init, re.M)]
assert len(rows) == 50, len(rows)
folders = {f: p for p in ['drmm', 'autotask', 'itglue', 'trifecta'] for f in os.listdir(p)}

CSV = open('jira/50-Skills-Tasks.csv').read()
def find_folder(r):
    m = re.search(rf'Task,"?{re.escape(r["id"])} .*?Skill folder:\* [a-z0-9-]+/([a-z0-9-]+)', CSV, re.S)
    assert m, r["id"]; return m[1]

def ver(f): return re.search(r'version: "([^"]+)"', open(f'{folders[f]}/{f}/SKILL.md').read())[1]

LIVE = {
    'drmm-morning-pulse': ('Partial', '1 Dec; empty-scope retests 2–3 Dec'),
    'drmm-stale-and-ghost-devices': ('Partial', '1 Dec; retests 2–3 Dec'),
    'drmm-alert-noise-review': ('Partial', '1 Dec; retests 2–3 Dec'),
    'drmm-disk-space-rescue-and-forecast': ('Partial', '1 Dec; 8 Dec'),
    'drmm-patch-failure-recovery': ('Fail on this tenant', '8 Dec'),
    'drmm-reboot-debt-finder': ('Pass on reads', '8 Dec; restart path not tested'),
    'drmm-device-troubleshooter': ('Pass', '1 Dec'),
    'drmm-run-quick-job': ('Pass', '1 Dec; 8 Dec job submitted'),
    'autotask-ticket-triage-and-routing': ('Ran, 4 cases', '4 Dec'),
    'autotask-stale-and-waiting-ticket-sweep': ('Ran, 4 cases', '4 Dec'),
    'autotask-repeat-contact-and-duplicate-ticket-finder': ('Ran, 4 cases', '4 Dec'),
    'drmm-agent-coverage-and-health': ('Partial', '9 Dec'),
    'drmm-edr-and-defender-health': ('Partial', '9 Dec'),
    'drmm-job-and-automation-run-review': ('Partial', '9 Dec'),
    'drmm-rogue-and-competing-tool-cleanup': ('Partial', '9 Dec'),
    'drmm-shadow-ai-inventory': ('Pass', '9 Dec'),
    'drmm-windows-10-exit-planner': ('Partial', '9 Dec'),
    'drmm-account-change-and-activity-audit': ('Partial', '10 Dec; 24 h account, 125 rows, 1 device; v0.2.0'),
    'drmm-alert-to-psa-delivery-health': ('Partial', '10 Dec; 219 open + 100 resolved alerts, 21 sites'),
    'drmm-site-to-autotask-mapping-check': ('Partial', '10 Dec; 21 sites, 10 get_site'),
    'drmm-backup-coverage-and-failure-review': ('Partial', '10 Dec; 1 site of 36 devices, All Server O/S of 84'),
}
AUTOTASK_DEC = {  # run by an assistant on a demo tenant, figures checked against the raw rows; fixed after that run
    'autotask-customer-reply-drafting': '332 tickets; no customer waiting there', 'autotask-resolution-note-writer': '1 ticket',
    'autotask-billing-checks': '16 time entries', 'autotask-sla-forensics': '3,043 tickets',
    'autotask-contract-usage-and-renewal-watch': '63 contracts; no known block hours', 'autotask-project-margin-check': '49 projects',
    'autotask-timesheet-gap-check': '2 people', 'autotask-recurring-service-margin-check': '208 service lines',
    'autotask-technician-workload-balance': '332 tickets, 631 tasks; tickets have no owner'}
LIVE |= {f: ('Ran, then fixed', '14 Dec; ' + what) for f, what in AUTOTASK_DEC.items()}
NOSCRIPT = {'drmm-morning-pulse', 'drmm-stale-and-ghost-devices', 'drmm-alert-noise-review', 'drmm-device-troubleshooter', 'drmm-run-quick-job'}
ADD = ['drmm-agent-coverage-and-health', 'drmm-edr-and-defender-health', 'drmm-job-and-automation-run-review',
       'drmm-rogue-and-competing-tool-cleanup', 'drmm-shadow-ai-inventory', 'drmm-windows-10-exit-planner',
       'drmm-alert-to-psa-delivery-health', 'drmm-site-to-autotask-mapping-check', 'drmm-backup-coverage-and-failure-review',
       'autotask-timesheet-gap-check', 'autotask-recurring-service-margin-check', 'autotask-technician-workload-balance']
NAMES = dict(zip(ADD, ['Agent Coverage and Health', 'EDR and Defender Health', 'Job and Automation Run Review', 'Rogue and Competing Tool Cleanup', 'Shadow AI Inventory', 'Windows 10 Exit Planner',
                       'Alert-to-PSA Delivery Health', 'Site-to-Autotask Mapping Check', 'Backup Coverage and Failure Review',
                       'Timesheet Gap Check', 'Recurring Service Margin Check', 'Technician Workload Balance']))
ADD_FIX = set(ADD[:2] + ADD[3:4])
Q4_NAMES = {find_folder(r) for r in rows if r['id'].startswith('Q4')} | set(ADD)
UNIT = {f for f in folders if f in Q4_NAMES} - NOSCRIPT | set(AUTOTASK_DEC)  # Q4 scripts all have tests; of Q1 only the six Autotask Skills do

def cb(on, label=''): return f'<label><input type="checkbox"{" checked" if on else ""}> {label}</label>'

def tr(id_, name, prod, kind, f, status, needs=''):
    lv = LIVE.get(f)
    unit = 'n/a (no script)' if f in NOSCRIPT else ('yes' if f in UNIT else 'no')
    live = f'{lv[0]}<br><small>{lv[1]}</small>' if lv else 'not run'
    return (f'<tr><td>{id_}</td><td><strong>{html.escape(name)}</strong><br><code>{f}</code></td><td>{prod}</td><td>{kind}</td><td>{status}</td>'
            f'<td>{cb(True, ver(f))}</td><td>{cb(unit != "no", unit)}</td><td>{cb(bool(lv), live)}</td><td>{html.escape(needs)}</td></tr>')

sec = {'Q4': [], 'Q1A': [], 'Q1B': []}
used = set()
for r in rows:
    f = find_folder(r); used.add(f)
    sec['Q4' if r['id'].startswith('Q4') else r['id'][:3]].append(tr(r['id'], r['name'], r['prod'], r['kind'], f, r['status'], r['needs']))
for f in ADD:
    sec['Q4'].append(tr('Q4 addition', NAMES[f], {'drmm': 'Datto RMM', 'autotask': 'Autotask'}[folders[f]],
                        'Fix' if f in ADD_FIX else 'Find', f, 'Not in Epic'))
assert len(used) == 50 and not (set(folders) - used - set(ADD)), set(folders) - used - set(ADD)
live_n = sum(f in LIVE for f in folders)

head = '<tr><th>ID</th><th>Skill</th><th>Product</th><th>Type</th><th>Jira</th><th>Drafted</th><th>Unit tests</th><th>Live tested</th><th>Needs (Q1)</th></tr>'
def table(title, epic, rs):
    return f'<section><h2>{title}</h2><p class="meta">{epic} · {len(rs)} Skills</p><table><thead>{head}</thead><tbody>{"".join(rs)}</tbody></table></section>'

todo = [
    'Jira Task for <strong>Q4-DR-6 Account Change and Activity Audit</strong> (slot 50 backfill, 9 Dec) under RMM-31255',
]
next_ = [
    'Live test the IT Glue Q4 Skills: Documentation Coverage League, Configuration Hygiene',
    'Live test Trifecta Close-out Sweep',
    'Full live run of Account Change and Activity Audit (several pages, remote-session action names)',
    'Fix Patch Failure Recovery (failed on this tenant, 8 Dec)',
    'Full live run by an assistant of the 9 Autotask Skills checked on 13 Dec (6 Q1 drafts, 3 additions)',
    'Live test the other 29 Q1 drafts (none run yet)',
    'Trifecta drafts: replace Autotask tool names the connector does not have',
    'Unit tests for the rules files of the other 29 Q1 drafts',
    f'Add the {len(ADD)} Q4 additions to Jira, or record that they stay outside Epic RMM-31255',
    'skillgen: drop "Not yet run against a live tenant" from live-tested Skills',
]
li = lambda xs: ''.join(f'<li>{cb(False, x)}</li>' for x in xs)

doc = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>50 Skills checklist, {DAY}</title>
<style>
body{{font:15px/1.5 -apple-system,"Segoe UI",Roboto,sans-serif;color:#1d2330;max-width:1200px;margin:2.5rem auto;padding:0 1.5rem;background:#fff}}
h1{{font-size:1.7rem;margin:0 0 .3rem}} h2{{font-size:1.2rem;margin:2.2rem 0 .2rem;border-bottom:2px solid #e4e7ee;padding-bottom:.3rem}}
.meta{{color:#5b6475;margin:.2rem 0 .8rem;font-size:.9rem}}
.todo{{background:#fff7e6;border-left:4px solid #e8a23a;padding:.9rem 1.1rem;margin:1.2rem 0}}
.todo h2{{border:0;margin:.4rem 0}} .todo ul{{margin:.3rem 0;padding-left:0}} .todo li{{list-style:none;margin:.3rem 0}}
.stats{{display:flex;flex-wrap:wrap;gap:2rem;margin:1rem 0}} .stats div{{font-size:.85rem;color:#5b6475}} .stats b{{display:block;font-size:1.5rem;color:#1d2330}}
table{{width:100%;border-collapse:collapse;font-size:.85rem}} th,td{{text-align:left;padding:.45rem .5rem;border-bottom:1px solid #eceef3;vertical-align:top}}
th{{background:#f6f7fa;font-weight:600}} code{{font-size:.78rem;color:#5b6475}} small{{color:#5b6475}} input{{accent-color:#2f6fdb}}
@media print{{body{{margin:0;max-width:none;font-size:10px}} .todo,tr{{break-inside:avoid}} th{{background:#eee}}}}
</style></head><body>
<h1>50 Skills: what is left</h1>
<p class="meta">Initiative RMM-31254, Jira space "DRMM - all Teams" · from <code>skills-dev/</code> and <code>skill-tests/</code>, {DAY}</p>
<div class="stats"><div><b>50 of 50</b>Skills drafted</div><div><b>{len(ADD)}</b>Q4 additions outside the Epic</div><div><b>{live_n} of {len(folders)}</b>drafts live tested</div></div>
<div class="todo"><h2>Still to create in Jira</h2><ul>{li(todo)}</ul><h2>Still to do on existing drafts</h2><ul>{li(next_)}</ul></div>
{table("Q4 2026", f"Epic RMM-31255 (15) plus {len(ADD)} additions", sec["Q4"])}
{table("Q1 2027 Phase 1", "Epic RMM-31351", sec["Q1A"])}
{table("Q1 2027 Phase 2", "Epic RMM-31352", sec["Q1B"])}
</body></html>'''
open(f'artifacts/skills-checklist-{TODAY:%Y-%m-%d}.html', 'w').write(doc)
print(len(sec['Q4']), len(sec['Q1A']), len(sec['Q1B']), live_n, len(folders))
