import base64, pathlib
ROOT = pathlib.Path(__file__).resolve().parent
f=base64.b64encode(open(ROOT/'fonts/atkinson-hyperlegible-next-latin-wght-normal.woff2','rb').read()).decode()
r=lambda n:open(ROOT/'src'/n).read()
csp="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; font-src data:; img-src data:; connect-src https://login.microsoftonline.com https://graph.microsoft.com https://login.microsoftonline.us https://graph.microsoft.us; base-uri 'none'; form-action 'none'"
h=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{csp}"><meta name="referrer" content="no-referrer">
<title>Daypace</title>
<!-- Font: Atkinson Hyperlegible Next, SIL Open Font License 1.1, https://github.com/googlefonts/atkinson-hyperlegible-next -->
<style>@font-face{{font-family:Atkinson;src:url(data:font/woff2;base64,{f}) format("woff2");font-weight:200 800}}
{r('style.css')}</style></head><body>
<header><h1>Daypace <span id="ver" class="soft small" style="font-weight:400;white-space:nowrap"></span></h1><nav aria-label="Main"><button data-v="today">Today</button><button data-v="week">Week</button><button data-v="projects">Projects</button><button data-v="connect">Connect</button><button data-v="settings">Settings</button></nav>
<form id="capture"><input id="cap" autocomplete="off" aria-label="Add a task" placeholder="Add a task, like: Update switch list 45m by Fri"><button class="primary">Add</button></form></header>
<div id="hint" aria-live="polite"></div><div id="backup" role="status" hidden></div><main></main><dialog id="dlg" aria-label="Details"></dialog><dialog id="viewer" aria-label="Picture"></dialog><div id="toast" role="status" hidden></div>
<script>{r('core.js')}
{r('ui.js').replace("'use strict';",'',1)}</script></body></html>'''
(ROOT/'daypace.html').write_text(h)
(ROOT/'docs/index.html').write_text(h)  # what the web link opens
print('Built daypace.html and docs/index.html,', len(h), 'characters')
