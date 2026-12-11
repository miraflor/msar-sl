"""Patches to the HTML presentation. Each patch is applied once: running the script again changes nothing.

Usage:  python3 patch_deck.py DECK.html

DECK.html can be the source (msar_sl_proposal_deck.src.html) or the finished presentation
(msar_sl_proposal_deck.html). The patches contain no mathematics, so they are the same in both.

1. Title slide: the question under the title, "Can a causal graph be learned from spatially
   interconnected observations?", stays on one line wherever it fits; the longer title is set slightly smaller.
2. Title slide: the byline no longer ends with "Every figure here is an illustration, drawn or computed in
   your browser as you read. No real data is used."
3. A floating link to the online presentation on the last three slides. On a laptop or a projector it floats
   at the lower right. In a narrow or short window, where the slides are not full-screen, it is a plain line
   at the end of the presentation, so that it covers no text. The address, the label and the number of
   slides are set below.
"""
import sys

URL = "https://miraflor.github.io/msar-sl/"
TEXT = "miraflor.github.io/msar-sl"
LABEL = "slides online"   # small label before the address; "" for none
LAST = 3                  # the link shows on this many slides at the end of the presentation

# ---- 1. title slide: the question on one line
TITLE_CSS = """<style id="titleSlideCss">
/* title slide: the question under the title stays on one line wherever it fits; the title a little smaller (patch_deck.py) */
.hero .sub{max-width:none}
.hero h1{font-size:min(2.8rem,3.3vw);max-width:none}
</style>
"""

# ---- 2. title slide: the sentence removed from the byline
SENTENCE = " Every figure here is an illustration, drawn or computed in your browser as you read. No real data is used."

# ---- 3. the floating link
LINK_CSS = """<style id="siteLinkCss">
/* floating link to the online presentation, on the last slides (patch_deck.py) */
.sitelink{position:fixed;right:clamp(12px,1.6vw,26px);bottom:clamp(10px,1.7vh,22px);z-index:50;
  display:inline-flex;align-items:baseline;gap:.55em;padding:7px 15px;border-radius:999px;
  font-family:var(--font-head);font-size:1rem;font-weight:600;color:var(--ink);text-decoration:none;
  background:var(--sheet);border:1px solid var(--rule);box-shadow:var(--shadow);
  opacity:0;visibility:hidden;transform:translateY(8px);transition:opacity .3s,transform .3s,visibility .3s}
.sitelink.on{opacity:1;visibility:visible;transform:none}
.sitelink .slk{font-size:.74rem;letter-spacing:.06em;text-transform:uppercase;color:var(--orange)}
.sitelink:hover,.sitelink:focus-visible{border-color:var(--orange);outline:none}
/* narrow or short windows, where slides are not full-screen: a plain line at the end of the presentation instead */
@media (max-width:900px),(max-height:520px){.sitelink{position:static;display:flex;flex-wrap:wrap;width:max-content;
  max-width:calc(100% - 24px);margin:6px auto 32px;padding:6px 13px;font-size:.92rem;opacity:1;visibility:visible;transform:none}}
@media print{.sitelink{display:none}}
</style>
"""

LINK_HTML = """<a id="siteLink" class="sitelink" href="%(url)s" target="_blank" rel="noopener" aria-hidden="true" tabindex="-1">%(label)s<span>%(text)s</span></a>
<script id="siteLinkJs">
/* show the link while one of the last %(last)d slides crosses the middle of the window */
(function(){
  var a=document.getElementById("siteLink");
  var slides=[].slice.call(document.querySelectorAll(".panel,.step")).slice(-%(last)d);
  var seen=[];
  function show(on){a.classList.toggle("on",on);a.setAttribute("aria-hidden",on?"false":"true");a.tabIndex=on?0:-1;}
  if(!("IntersectionObserver" in window)){show(true);return;}
  var io=new IntersectionObserver(function(es){
    es.forEach(function(e){var k=seen.indexOf(e.target);
      if(e.isIntersecting&&k<0)seen.push(e.target);if(!e.isIntersecting&&k>=0)seen.splice(k,1);});
    show(seen.length>0);},{rootMargin:"-50%% 0px -50%% 0px",threshold:0});
  slides.forEach(function(s){io.observe(s);});
})();
</script>
"""


def main(path):
    s = open(path, encoding="utf-8").read()
    assert s.count("</head>") == 1 and s.count("</body>") == 1, "expected one </head> and one </body>"
    done = []

    # 1. its style goes in front of the link's style when that is already there, so the order is always the same
    if 'id="titleSlideCss"' in s:
        done.append("1. title slide, question on one line: already there")
    else:
        at = '<style id="siteLinkCss">' if '<style id="siteLinkCss">' in s else "</head>"
        s = s.replace(at, TITLE_CSS + at, 1)
        done.append("1. title slide, question on one line: added")

    # 2.
    n = s.count(SENTENCE)
    if n == 1:
        s = s.replace(SENTENCE, "")
        done.append("2. title slide, sentence in the byline: removed")
    elif n == 0:
        done.append("2. title slide, sentence in the byline: already removed")
    else:
        sys.exit("The sentence appears %d times; expected once. Nothing changed." % n)

    # 3.
    if 'id="siteLink"' in s:
        done.append("3. floating link: already there")
    else:
        label = '<span class="slk">%s</span>' % LABEL if LABEL else ""
        s = s.replace("</head>", LINK_CSS + "</head>")
        s = s.replace("</body>", LINK_HTML % {"url": URL, "text": TEXT, "label": label, "last": LAST} + "</body>")
        done.append("3. floating link to %s on the last %d slides: added" % (URL, LAST))

    open(path, "w", encoding="utf-8").write(s)
    print(path)
    for d in done:
        print("  " + d)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
