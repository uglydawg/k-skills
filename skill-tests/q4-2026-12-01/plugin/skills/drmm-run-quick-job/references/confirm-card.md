# Confirmation card (buttons)

When the host can show an inline widget with `sendPrompt` (Claude Desktop with the visualizer
on), the "Run [step] on [device]? (yes / no)" question can be shown as a card with two buttons.
The click sends a message as if the user typed it; it is the user's yes or no, nothing more.
When no widget tool is available, ask the question in text exactly as before.

## Rules

1. **The card replaces the question, not the preview.** Write the full preview in the message as
   usual (step, component and UID, device, variables, what it does, what it changes, disruption,
   reversibility, activity-log note). The card repeats the essentials and adds the buttons.
2. **Bound text, never a bare "yes".** Each button sends text that names the step, the device and
   the preview's `request_id`:
   - Run: `Yes, run [step] on [hostname] (preview [request_id])`
   - Don't run: `No, do not run [step] on [hostname] (preview [request_id])`
3. **Check the click against the latest preview.** Act on a "Yes, run…" message only when the
   step, hostname and `request_id` match the most recent preview and that preview has not been
   run. Anything else — an older card, another device, changed variables, a job already run — is
   treated as stale: say so, preview again, and run nothing.
4. **Typed answers still count.** The user may type "yes" or "no" instead of clicking; the same
   match against the latest preview applies.
5. **Never click for the user.** Nothing is preselected, nothing auto-sends, and Claude never
   sends the button text itself.
6. **Servers and disruptive steps:** the button is not enough. For a disruptive step on a server
   (rule 7), the card shows no Run button; instead it asks the user to type the hostname in chat.
7. **Large-impact components** (rule 10) show the bold warning on the card above the buttons.
8. Both buttons lock after one click, so a double click cannot send twice.

## Card template

Fill the `[...]` fields; keep the structure and the script. Follow the host's widget design rules
(CSS variables, no fixed colours).

```html
<h2 class="sr-only">Confirmation card asking whether to run [step] on [hostname].</h2>
<div style="border:0.5px solid var(--border); border-radius:12px; padding:1rem 1.25rem; margin:0.5rem 0">
  <div style="display:flex; align-items:center; gap:8px; margin-bottom:12px">
    <i class="ti ti-player-play" style="font-size:18px; color:var(--text-accent)" aria-hidden="true"></i>
    <span style="font-size:16px; font-weight:500">Run [step] on [hostname]?</span>
  </div>
  <div style="display:grid; grid-template-columns:120px 1fr; gap:6px 12px; font-size:14px; line-height:1.5">
    <span style="color:var(--text-secondary)">Component</span><span>[component name] <span style="font-family:var(--font-mono); font-size:12px; color:var(--text-muted)">[short UID]</span></span>
    <span style="color:var(--text-secondary)">Device</span><span>[hostname] · [site] · [online] · [logged-on user]</span>
    <span style="color:var(--text-secondary)">Variables</span><span>[name = value, … or none]</span>
    <span style="color:var(--text-secondary)">Changes</span><span>[what changes] · disruption [none | what]</span>
    <span style="color:var(--text-secondary)">Preview</span><span style="font-family:var(--font-mono); font-size:12px">[request_id]</span>
  </div>
  <div style="font-size:13px; color:var(--text-secondary); margin-top:12px">Runs as a job on a customer device and appears in the activity log.</div>
  <div style="display:flex; gap:8px; margin-top:16px; justify-content:flex-end">
    <button type="button" id="dtNo" style="padding:8px 16px">Don't run</button>
    <button type="button" id="dtYes" style="padding:8px 16px; background:var(--bg-accent); color:var(--text-accent); border:0.5px solid var(--border-accent)"><i class="ti ti-check" aria-hidden="true"></i> Run on [hostname]</button>
  </div>
  <div id="dtDone" style="font-size:13px; color:var(--text-muted); margin-top:10px; text-align:right"></div>
</div>
<script>
const y=document.getElementById('dtYes'),n=document.getElementById('dtNo'),d=document.getElementById('dtDone');
function lock(t){y.disabled=true;n.disabled=true;y.style.opacity=.5;n.style.opacity=.5;d.textContent=t;}
y.addEventListener('click',()=>{lock('Sent: run');sendPrompt('Yes, run [step] on [hostname] (preview [request_id])');});
n.addEventListener('click',()=>{lock('Sent: don\'t run');sendPrompt('No, do not run [step] on [hostname] (preview [request_id])');});
</script>
```

For a large-impact component, add above the buttons:
`<div style="font-size:14px; font-weight:500; color:var(--text-danger); margin-top:12px">[impact warning]</div>`

For a disruptive step on a server, drop both buttons and show instead:
`<div style="font-size:14px; margin-top:12px">Type <span style="font-family:var(--font-mono)">[hostname]</span> in chat to run this step, or "no" to skip it.</div>`
