#!/usr/bin/env python3
"""Inject the shared SuccessLabs membership CTA in final static HTML build output.

Idempotent, stdlib-only, and non-destructive: preserves source files, existing CTAs,
scripts, layout, and external links. Executed after assembling the Pages artifact.
"""
from pathlib import Path
import argparse
import re
import sys

DIAMOND = "https://hub.successlabsacademy.com/web/checkout/6acddf11e7fb7ec634b9b08a"
GOLD = "https://hub.successlabsacademy.com/web/checkout/6acdde57b1df6a998599d4c1"
SILVER = "https://hub.successlabsacademy.com/web/checkout/6acddceafab478f3ec7968de"
MARKER = "sla-membership-cta-v2"
STYLES = """<style id="sla-membership-cta-styles">
.sla-membership-cta{box-sizing:border-box;position:relative;margin:28px auto 20px;max-width:1200px;padding:18px 22px;background:linear-gradient(115deg,#e8ffd4 0%,#d7f7c6 42%,#f4ffed 100%);color:#173d20;border:1px solid #acd992;border-radius:18px;box-shadow:0 10px 28px rgba(37,91,36,.09);font:500 14px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif;clear:both}
.sla-membership-cta *{box-sizing:border-box}
.sla-membership-cta .sla-membership-eyebrow{font-size:11px;letter-spacing:.12em;text-transform:uppercase;font-weight:800;color:#3f772e}
.sla-membership-cta h2{color:#173d20;font-size:clamp(19px,2.6vw,27px);font-weight:800;line-height:1.3;margin:5px 0 6px}
.sla-membership-cta p{margin:0 0 14px;color:#365340;font-size:14px}
.sla-membership-options{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.sla-membership-options a{display:flex;min-height:52px;align-items:center;justify-content:space-between;gap:10px;padding:12px 14px;border:1px solid #96cb7d;border-radius:11px;background:#fff;color:#194b28!important;font-size:13px;font-weight:750;text-decoration:none!important;line-height:1.3;transition:transform .18s ease,box-shadow .18s ease}
.sla-membership-options a:hover{transform:translateY(-2px);box-shadow:0 5px 12px rgba(29,86,30,.14);background:#f8fff4}
.sla-membership-options a:focus-visible{outline:3px solid #17652d;outline-offset:3px}
.sla-membership-options a[data-tier="diamond"]{background:#205c2a;color:#fff!important;border-color:#205c2a}
.sla-membership-options a[data-tier="diamond"]:hover{background:#164b21}
.sla-membership-options a span:last-child{flex:none;font-size:18px}
@media(max-width:680px){.sla-membership-cta{margin:16px 12px;padding:16px}.sla-membership-options{grid-template-columns:1fr}.sla-membership-options a{min-height:48px}}
@media(prefers-reduced-motion:reduce){.sla-membership-options a{transition:none}.sla-membership-options a:hover{transform:none}}
</style>"""
COMPONENT = f"""<!-- {MARKER}:begin -->
{STYLES}
<section class="sla-membership-cta" aria-labelledby="sla-membership-cta-title">
  <div class="sla-membership-eyebrow">SuccessLabs Academy · Your next learning milestone</div>
  <h2 id="sla-membership-cta-title">Turn Learning into Career Mastery</h2>
  <p>Explore a membership or certification pathway that matches your ambition. Architecting Experiences for a Better World.</p>
  <nav class="sla-membership-options" aria-label="SuccessLabs membership and certification pathways">
    <a data-tier="diamond" href="{DIAMOND}" target="_blank" rel="noopener noreferrer"><span>Join Diamond Certification</span><span aria-hidden="true">↗</span></a>
    <a data-tier="gold" href="{GOLD}" target="_blank" rel="noopener noreferrer"><span>Join Gold Certification</span><span aria-hidden="true">↗</span></a>
    <a data-tier="silver" href="{SILVER}" target="_blank" rel="noopener noreferrer"><span>Join Silver Membership</span><span aria-hidden="true">↗</span></a>
  </nav>
</section>
<!-- {MARKER}:end -->"""

# Fixed bars use a measured safe area; existing body layout is otherwise retained.
STICKY = """<style>
.sla-cta-bar{position:fixed!important;left:0!important;right:0!important;z-index:2147483000;box-sizing:border-box;background:linear-gradient(110deg,#e8ffd4,#d7f7c6,#f4ffed);color:#173d20;padding:6px 12px;border:1px solid #acd992;font:600 13px/1.3 system-ui,sans-serif;display:flex;align-items:center;gap:8px;justify-content:center}
.sla-cta-top{top:0}.sla-cta-bottom{bottom:0}.sla-cta-bar .sla-membership-options{flex:1;max-width:1100px}.sla-cta-bar .sla-membership-options a{min-height:34px;padding:6px 10px;font-size:12px}
.sla-cta-brand{font-weight:800;white-space:nowrap}
html{scroll-padding-top:var(--sla-top,48px);scroll-padding-bottom:var(--sla-bottom,48px)}
@media(max-width:680px){.sla-cta-bar{display:block;padding:4px 6px}.sla-cta-brand{display:none}.sla-cta-bar .sla-membership-options{grid-template-columns:repeat(3,minmax(0,1fr));gap:4px}.sla-cta-bar .sla-membership-options a{font-size:10px;padding:5px;min-height:36px}.sla-cta-bar .sla-membership-options a span:last-child{display:none}}
@media print{.sla-cta-bar{display:none!important}}
</style>"""
links = COMPONENT[COMPONENT.index('<nav class="sla-membership-options"'):COMPONENT.index('</nav>')+6]
COMPONENT = f"""<!-- {MARKER}:begin -->
{STYLES}{STICKY}
<div class="sla-cta-bar sla-cta-top" role="region" aria-label="Certification header"><span class="sla-cta-brand">SuccessLabs Academy</span>{links}</div>
<div class="sla-cta-bar sla-cta-bottom" role="region" aria-label="Certification footer"><span class="sla-cta-brand">Turn Learning into Career Mastery</span>{links}</div>
<script>
(()=>{{const b=document.body,t=document.querySelector('.sla-cta-top'),f=document.querySelector('.sla-cta-bottom');const s=getComputedStyle(b),pt=parseFloat(s.paddingTop)||0,pb=parseFloat(s.paddingBottom)||0;function fit(){{const a=t.offsetHeight,z=f.offsetHeight;b.style.paddingTop=(pt+a)+'px';b.style.paddingBottom=(pb+z)+'px';document.documentElement.style.setProperty('--sla-top',a+'px');document.documentElement.style.setProperty('--sla-bottom',z+'px')}}fit();if(window.ResizeObserver){{const o=new ResizeObserver(fit);o.observe(t);o.observe(f)}}else window.addEventListener('resize',fit)}})();
</script>
<!-- {MARKER}:end -->"""

RE_BODY = re.compile(r"</body\s*>", re.I)
RE_HTML = re.compile(r"<html(?:\s|>)", re.I)
RE_MARKER = re.compile(r"<!--\s*sla-membership-cta-v[12]:begin\s*-->.*?<!--\s*sla-membership-cta-v[12]:end\s*-->(?:\r?\n)?", re.S | re.I)

RE_OPTOUT = re.compile(r"<meta\s+name=[\"']sla-cta[\"']\s+content=[\"']off[\"']", re.I)

def inject(source):
    # Pages that declare <meta name="sla-cta" content="off"> are left untouched.
    if RE_OPTOUT.search(source):
        return source, False
    # Remove the component AND its injected trailing newline to preserve idempotency.
    source = RE_MARKER.sub("", source)
    if not RE_HTML.search(source) or not RE_BODY.search(source):
        return source, False
    output = RE_BODY.sub(lambda m: COMPONENT+"\n"+m.group(0), source, count=1)
    return output, True

WEBINAR_MARKER = "sla-fi-webinar-invite"
FINANCE_ROUTE = re.compile(
    r"^(?:fi(?:0[1-9]|1[0-2])?|fi12-bootcamps|03-fi-finance-capability-academy-finance-wednesday)$",
    re.I,
)
WEBINAR = """<!-- sla-fi-webinar-invite:begin -->
<style>
#sla-fi-webinar-invite[hidden],#sla-fi-webinar-invite [hidden]{display:none!important}
#sla-fi-webinar-invite{box-sizing:border-box;position:fixed;inset:auto max(12px,env(safe-area-inset-right)) calc(var(--sla-bottom,0px) + max(14px,env(safe-area-inset-bottom))) auto;z-index:2147482999;width:min(340px,calc(100vw - 24px));margin:0;padding:8px 12px 14px;border:1px solid #a7ce93;border-radius:16px;background:linear-gradient(128deg,#f5fdec,#e2f4d4 58%,#cee8c0);color:#193c25;box-shadow:0 10px 32px #21422c26;font:500 14px/1.45 system-ui,sans-serif;text-align:left}
#sla-fi-webinar-invite p{margin:0 0 10px;color:#193c25;font:inherit}
#sla-fi-webinar-invite strong{display:block;margin-bottom:3px}
#sla-fi-webinar-invite a{display:inline-block;padding:7px 13px;border-radius:9px;background:#225632;color:#fff!important;text-decoration:none;font-weight:750}
#sla-fi-webinar-invite[data-side="left"]{right:auto;left:max(12px,env(safe-area-inset-left))}
#sla-fi-webinar-invite[data-collapsed="true"]{width:auto;padding:6px 8px}
#sla-fi-webinar-invite .sla-fi-webinar-controls{display:flex;justify-content:flex-end;gap:4px}
#sla-fi-webinar-invite button{display:inline-flex;align-items:center;min-height:32px;padding:4px 8px;border:0;border-radius:8px;background:transparent;color:#193c25;font:700 12px/1.2 system-ui,sans-serif;cursor:pointer}
#sla-fi-webinar-invite[data-collapsed="true"] .sla-fi-webinar-controls{justify-content:flex-start}
#sla-fi-webinar-invite button:hover{background:#ffffff9c}
#sla-fi-webinar-invite :is(a,button):focus-visible{outline:2px solid #225632;outline-offset:3px}
@media print{#sla-fi-webinar-invite{display:none!important}}
</style>
<aside id="sla-fi-webinar-invite" aria-label="Finance webinar invitation" hidden>
  <div class="sla-fi-webinar-controls">
    <button type="button" data-action="side">Move left</button>
    <button type="button" data-action="toggle" aria-controls="sla-fi-webinar-content" aria-expanded="true">Minimize</button>
  </div>
  <div id="sla-fi-webinar-content">
    <p><strong>Free live Finance webinar</strong>Architecting the Future of Finance in the AI Era</p>
    <a href="https://finance.successlabsacademy.com/">Join Webinar</a>
  </div>
</aside>
<script>
(() => {
  const invite = document.getElementById("sla-fi-webinar-invite");
  const content = document.getElementById("sla-fi-webinar-content");
  const side = invite.querySelector('[data-action="side"]');
  const toggle = invite.querySelector('[data-action="toggle"]');
  const key = "sla-fi-webinar-position";
  let position = "right";
  try { if (localStorage.getItem(key) === "left") position = "left"; } catch {}
  function place() {
    invite.dataset.side = position;
    side.textContent = position === "right" ? "Move left" : "Move right";
  }
  function expand(open) {
    content.hidden = !open;
    invite.dataset.collapsed = String(!open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.textContent = open ? "Minimize" : "Join Webinar";
  }
  place();
  side.addEventListener("click", () => {
    position = position === "right" ? "left" : "right";
    place();
    try { localStorage.setItem(key, position); } catch {}
  });
  toggle.addEventListener("click", () => { expand(content.hidden); });
  invite.addEventListener("keydown", event => {
    if (event.key === "Escape" && !content.hidden) {
      event.stopPropagation();
      expand(false);
      toggle.focus();
    }
  });
  setTimeout(() => { invite.hidden = false; }, 3000);
})();
</script>
<!-- sla-fi-webinar-invite:end -->"""
RE_WEBINAR = re.compile(r"<!-- sla-fi-webinar-invite:begin -->.*?<!-- sla-fi-webinar-invite:end -->(?:\r?\n)?", re.S)
RE_HTML_END = re.compile(r"</html\s*>", re.I)


def inject_finance_webinar(source, relative_path):
    source = RE_WEBINAR.sub("", source)
    parts = relative_path.parts
    root = parts[1] if len(parts) > 1 and parts[0].lower() == "docs" else parts[0]
    if not FINANCE_ROUTE.fullmatch(root) or not RE_HTML.search(source):
        return source
    closing = RE_BODY.search(source) or RE_HTML_END.search(source)
    offset = closing.start() if closing else len(source)
    return source[:offset] + WEBINAR + "\n" + source[offset:]


AI_SRC = "https://nbnayak88.github.io/learning-township/assets/success-ai.js"
AI_BLOCK = f'<!-- sla-success-ai:begin --><script src="{AI_SRC}" defer></script><!-- sla-success-ai:end -->'
RE_AI = re.compile(r"<!-- sla-success-ai:begin -->.*?<!-- sla-success-ai:end -->(?:\r?\n)?", re.S)


def inject_success_ai(source):
    """One shared Success AI assistant: a single script include, defined in assets/success-ai.js.

    The widget reads each page's own title and description, so one file serves every page.
    A page opts out with <meta name="sla-ai" content="off"> (handled inside the script).
    """
    source = RE_AI.sub("", source)
    if not RE_HTML.search(source):
        return source
    closing = RE_BODY.search(source) or RE_HTML_END.search(source)
    offset = closing.start() if closing else len(source)
    return source[:offset] + AI_BLOCK + "\n" + source[offset:]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("site", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    if not args.site.is_dir():
        sys.exit(f"Missing site directory: {args.site}")
    files = sorted(args.site.rglob("*.html"))
    changed = 0
    eligible = 0
    for path in files:
        original = path.read_text(encoding="utf-8")
        output, is_eligible = inject(original)
        output = inject_finance_webinar(output, path.relative_to(args.site))
        output = inject_success_ai(output)
        eligible += int(is_eligible)
        if original != output:
            changed += 1
            if not args.check:
                path.write_text(output, encoding="utf-8")
        if is_eligible and (output.count(f"<!-- {MARKER}:begin -->") != 1 or any(url not in output for url in (DIAMOND,GOLD,SILVER))):
            sys.exit(f"Invalid CTA in {path}")
    if args.check and changed:
        sys.exit(f"CTA not normalized in {changed} files")
    if not files or not eligible:
        sys.exit("No eligible HTML pages found")
    print(f"SuccessLabs CTA: {eligible} eligible HTML pages; {changed} {'noncompliant' if args.check else 'updated'}; {len(files)-eligible} skipped (non-document fragments)")

if __name__ == "__main__":
    main()
