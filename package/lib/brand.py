FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:ital,wght@0,400;0,600;1,400&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet">'
TOK = """
:root{--bg:#08090A;--sf:#0F1114;--bd:#1C1F24;--tx:#E8EAED;--mu:#8A9099;--bl:#6FA8FF;--bf:#4C8DFF;--am:#F5A524;--bt:#08090A}
:root[data-mode=light]{--bg:#fff;--sf:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0;--bf:#2F6FEB;--am:#A85F00;--bt:#fff}
"""
BASE = """
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif}
h1,h2.t{font-family:'IBM Plex Serif',Georgia,serif;font-weight:500}
h1{font-size:30px;margin:6px 0 4px;line-height:1.15}h2{font-size:21px;font-weight:600;margin:34px 0 8px;padding-top:10px;border-top:1px solid var(--bd)}h3{font-size:15px;font-weight:600;margin:20px 0 4px}
a{color:var(--bl);text-decoration:none}a:hover{text-decoration:underline}
.tag{display:inline-block;font:500 11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--bl)}
.tag.am{color:var(--am)}
.mono{font-family:'IBM Plex Mono',ui-monospace,monospace}
.wm{font:700 18px 'Instrument Sans',system-ui,sans-serif;letter-spacing:-.025em}
.rule{width:44px;height:1.5px;background:var(--bf);margin:10px 0 18px}
table{border-collapse:collapse;width:100%;margin:8px 0 14px;font-size:13px}
th{font:500 11px 'IBM Plex Mono',monospace;text-transform:uppercase;letter-spacing:.05em;color:var(--mu);text-align:left;border-bottom:1px solid var(--mu);padding:5px 8px}
td{padding:5px 8px;border-bottom:1px solid var(--bd);vertical-align:top}td:not(:first-child){font-variant-numeric:tabular-nums}
.tblwrap{overflow-x:auto}.tblwrap .tag{margin-top:6px}
figure{margin:18px 0}figure img{max-width:100%;border:1px solid var(--bd);border-radius:12px;background:#fff;cursor:zoom-in}
figcaption{font-size:12.5px;color:var(--mu);margin-top:6px}figcaption .tag{margin-right:6px}figcaption .src{display:block;font:11px 'IBM Plex Mono',monospace;margin-top:2px}
.eq{display:flex;align-items:center;justify-content:space-between;margin:10px 0 10px 24px;font-size:16px}.eqn{font:12px 'IBM Plex Mono',monospace;color:var(--mu);margin-left:20px}
.m{font-size:1.05em}.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;margin:0 3px}.fr .nu{border-bottom:1px solid currentColor;padding:0 4px}.fr .de{padding:0 4px}
.ov{border-top:1px solid currentColor;padding:0 2px}.up{font-style:normal}sup,sub{font-size:.72em;line-height:0}
.open,.note,.status{border-left:2px solid var(--am);padding:6px 12px;margin:12px 0;background:var(--sf);border-radius:0 8px 8px 0}.note{border-color:var(--bf)}.status{border-color:#D8492F}
.figmiss{border:1px dashed var(--am);padding:14px;color:var(--am);font:12px 'IBM Plex Mono',monospace;margin:12px 0}
.pill{display:inline-block;border:1px solid var(--bd);border-radius:99px;padding:1px 9px;font:500 11px 'IBM Plex Mono',monospace;color:var(--mu)}
.pill.ok{color:#139C84;border-color:#139C84}.pill.bad{color:#D8492F;border-color:#D8492F}.pill.warn{color:var(--am);border-color:var(--am)}
code{font-family:'IBM Plex Mono',monospace;font-size:12px}
@media (prefers-reduced-motion:no-preference){.reveal{opacity:0;transform:translateY(12px);transition:opacity .6s,transform .6s}.reveal.in{opacity:1;transform:none}}
"""
