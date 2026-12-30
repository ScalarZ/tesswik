#!/usr/bin/env python3
"""Build /blog/ and sitemap.xml from blog-src/N-slug.html. Run: python3 blog-src/build.py

Each source file has title/desc/short/date lines (optional: updated), then ---, then the article HTML.
"""
import json, re
from html import escape
from pathlib import Path

SRC = Path(__file__).parent
ROOT = SRC.parent
SITE = "https://tesswik.vercel.app"
MONTHS = "جانفي فيفري مارس أفريل ماي جوان جويلية أوت سبتمبر أكتوبر نوفمبر ديسمبر".split()

CSS = """@font-face{font-family:Alexandria;src:url(/alexandria-arabic.woff2) format("woff2");font-weight:400 700;font-display:swap;unicode-range:U+0600-06FF,U+0750-077F,U+0870-08FF,U+FB50-FDFF,U+FE70-FEFC,U+200C-200E}
@font-face{font-family:Alexandria;src:url(/alexandria-latin.woff2) format("woff2");font-weight:400 700;font-display:swap;unicode-range:U+0000-00FF,U+2000-200B,U+2010-206F}
:root{--ink:#07231b;--deep:#04201a;--em:#0b7a58;--jade:#35d8a4;--mist:#eef6f2;--soft:#4d665d}
*{box-sizing:border-box;margin:0}
body{background:#fff;color:var(--ink);font:400 1.0938rem/1.95 Alexandria,"Geeza Pro",Tahoma,sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit}:focus-visible{outline:3px solid var(--jade);outline-offset:3px}
.wrap{width:min(100% - 2.5rem,76rem);margin-inline:auto}
h1,h2{font-weight:500;line-height:1.4;text-wrap:balance}
h1{font-size:clamp(2rem,4.2vw,3.6rem);max-width:17em}
.panel{margin:.6rem;border-radius:1.9rem;overflow:hidden;color:#fff;background:radial-gradient(38rem 26rem at 8% 100%,#ffb98a4d,transparent 65%),radial-gradient(60rem 38rem at 10% 90%,#0b7a58,#04201a 75%)}
.top{display:flex;justify-content:space-between;align-items:center;gap:1rem;padding-block:1.4rem}
.logo{font-size:1.4rem;font-weight:600;text-decoration:none}
nav{display:flex;gap:1.6rem;font-size:.98rem}nav a{text-decoration:none}nav a:hover{text-decoration:underline;text-underline-offset:.4em}
.head{padding-block:clamp(2rem,6vw,5rem) clamp(2.5rem,6vw,5rem)}
.head p{color:#dff3ea;margin-top:1.2rem;font-size:1.1rem;max-width:36em}
main{padding-block:clamp(2.5rem,6vw,5rem)}
article{max-width:44rem;margin-inline:auto}
article h2{font-size:clamp(1.45rem,2.6vw,2rem);margin-top:3rem}
article p,article ul,article ol,article .tw,article blockquote{margin-top:1.1rem}
article>p:first-child{font-size:1.2rem;margin-top:0}
article ul,article ol{padding-inline-start:1.5rem;display:grid;gap:.55rem}
article li::marker{color:var(--em);font-weight:600}
article b{font-weight:600}
article a,.cta a{color:var(--em);font-weight:500;text-underline-offset:.35em}
.note,blockquote{background:var(--mist);border-radius:1.2rem;padding:1.1rem 1.4rem}
blockquote p:first-child{margin-top:0}
.tw{overflow-x:auto;border-radius:1.2rem;background:var(--mist)}
table{border-collapse:collapse;width:100%;font-size:1rem;line-height:1.75}
th,td{text-align:start;padding:.85rem 1.1rem;vertical-align:top}
th{font-weight:600}tbody tr{border-top:1px solid #d5e5dd}
.src{font-size:.95rem;overflow-wrap:anywhere}
.cta{max-width:44rem;margin:4rem auto 0;background:var(--mist);border-radius:1.6rem;padding:clamp(1.4rem,3vw,2.2rem)}
.cta h2,.more h2{font-size:1.5rem}.cta p{margin-top:.6rem}
.more{max-width:44rem;margin:3.5rem auto 0}
.list{list-style:none;padding:0;margin-top:1rem}
.list li{border-top:1px solid #d5e5dd}
.list a{display:block;text-decoration:none;padding-block:1.2rem}
.list strong{display:block;font-weight:500;font-size:1.2rem;line-height:1.6}
.list a:hover strong{color:var(--em);text-decoration:underline;text-underline-offset:.35em}
.list span{color:var(--soft)}
.index{max-width:56rem;margin-inline:auto}.index .list{margin-top:0}.index .list li:first-child{border:0}
.index .list a{padding-block:1.8rem}.index .list strong{font-size:clamp(1.3rem,2.6vw,1.9rem)}
footer{display:flex;flex-wrap:wrap;justify-content:space-between;gap:.5rem 1.5rem;padding:1.2rem 1.6rem 1.8rem;font-size:.95rem;color:var(--soft);border-top:1px solid #d5e5dd}
@media(max-width:480px){nav{gap:1.1rem;font-size:.92rem}th,td{padding:.75rem .8rem}table{font-size:.94rem}}"""


def day(value):
    y, m, d = map(int, value.split("-"))
    return f'<time datetime="{value}">{d} {MONTHS[m - 1]} {y}</time>'


def bidi(html):
    """Keep numbers readable in RTL text: "150 000" and "18-05" otherwise show with their parts swapped."""
    def fix(text):
        text = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u00a0", text)
        return re.sub(r"\d+-\d+", r'<span dir="ltr">\g<0></span>', text)
    return "".join(x if x.startswith("<") else fix(x) for x in re.split(r"(<[^>]+>)", html))


def load(path):
    head, body = path.read_text(encoding="utf-8").split("\n---\n", 1)
    post = dict(line.split(": ", 1) for line in head.splitlines())
    post["slug"] = re.sub(r"^\d+-", "", path.stem)
    post["url"] = f"{SITE}/blog/{post['slug']}/"
    post["body"] = bidi(body.strip())
    return post


def page(title, desc, url, kind, graph, heading, intro, main):
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    t, d = escape(title), escape(desc)
    return f"""<!DOCTYPE html>
<html lang="ar-DZ" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#04201a">
<meta property="og:type" content="{kind}">
<meta property="og:locale" content="ar_DZ">
<meta property="og:site_name" content="Tesswik">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{data}</script>
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/alexandria-arabic.woff2" as="font" type="font/woff2" crossorigin>
<style>
{CSS}
</style>
</head>
<body>
<header class="panel"><div class="wrap">
<div class="top"><a class="logo" href="/" dir="ltr">Tesswik</a><nav aria-label="الموقع"><a href="/blog/">المدونة</a><a href="/profit-calculator/">حاسبة الأرباح</a></nav></div>
<div class="head"><h1>{escape(heading)}</h1><p>{intro}</p></div>
</div></header>
<main class="wrap">
{main}
</main>
<footer><a href="/">Tesswik، تيسويق</a><a href="/about/">عن Tesswik</a><span>متاجر إلكترونية للجزائر، 2026</span></footer>
</body>
</html>
"""


def crumbs(*items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(items, 1)]}


def links(posts):
    return '<ul class="list">' + "".join(
        f'<li><a href="/blog/{p["slug"]}/"><strong>{escape(p["title"])}</strong><span>{bidi(escape(p["short"]))}</span></a></li>'
        for p in posts) + "</ul>"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


posts = [load(p) for p in sorted(SRC.glob("*.html"), key=lambda p: int(p.name.split("-")[0]))]
org = {"@type": "Organization", "@id": f"{SITE}/#org", "name": "Tesswik", "alternateName": "تيسويق", "url": f"{SITE}/",
       "sameAs": ["https://github.com/ScalarZ/tesswik"]}

for i, p in enumerate(posts):
    modified = p.get("updated", p["date"])
    article = {"@type": "BlogPosting", "headline": p["title"], "description": p["desc"], "inLanguage": "ar-DZ",
               "datePublished": p["date"], "dateModified": modified, "author": org, "publisher": org,
               "image": f"{SITE}/og.png", "mainEntityOfPage": p["url"]}
    trail = crumbs(("Tesswik", f"{SITE}/"), ("المدونة", f"{SITE}/blog/"), (p["title"], p["url"]))
    intro = f"نشره فريق Tesswik في {day(p['date'])}" + (f"، وحُدّث في {day(modified)}" if modified != p["date"] else "")
    related = [posts[(i + k) % len(posts)] for k in range(1, min(4, len(posts)))]
    main = f"""<article>
{p['body']}
</article>
<aside class="cta"><h2>كم تربح فعلًا من كل طلب؟</h2><p>أدخل السعر والإعلانات ونسبة الإرجاع في <a href="/profit-calculator/">حاسبة الأرباح المجانية</a>. لا تحتاج إلى حساب.</p></aside>
<section class="more"><h2>اقرأ أيضًا</h2>{links(related)}</section>"""
    write(ROOT / "blog" / p["slug"] / "index.html",
          page(f"{p['title']} | Tesswik", p["desc"], p["url"], "article", [article, trail], p["title"], intro, main))

blog_url = f"{SITE}/blog/"
blog_desc = "أدلة عملية بالعربية عن البيع عبر الإنترنت في الجزائر: إنشاء المتجر، والسجل التجاري، والدفع عند الاستلام، وشركات التوصيل، وتقليل المرتجعات."
write(ROOT / "blog" / "index.html", page(
    "مدونة Tesswik: التجارة الإلكترونية في الجزائر", blog_desc, blog_url, "website",
    [{"@type": "Blog", "name": "مدونة Tesswik", "url": blog_url, "description": blog_desc, "inLanguage": "ar-DZ", "publisher": org},
     crumbs(("Tesswik", f"{SITE}/"), ("المدونة", blog_url))],
    "دليلك إلى التجارة الإلكترونية في الجزائر", "مقالات عملية لمن يبيع عبر الإنترنت أو يريد أن يبدأ، مع مصادر يمكنك الرجوع إليها.",
    f'<div class="index">{links(posts)}</div>'))

about_url = f"{SITE}/about/"
about_desc = "Tesswik (تيسويق) منصة جزائرية قيد التطوير لإنشاء المتاجر الإلكترونية. تعرّف على ما ستقدمه، وما المتاح الآن، وكيف نكتب مقالاتنا."
write(ROOT / "about" / "index.html", page(
    "ما هي منصة Tesswik (تيسويق)؟", about_desc, about_url, "website",
    [{"@type": "AboutPage", "url": about_url, "name": "ما هي منصة Tesswik (تيسويق)؟", "inLanguage": ["ar-DZ", "fr", "en"], "mainEntity": org},
     crumbs(("Tesswik", f"{SITE}/"), ("عن Tesswik", about_url))],
    "ما هي منصة Tesswik؟", "منصة لإنشاء المتاجر الإلكترونية في الجزائر، قيد التطوير.",
    f'<article>{bidi((SRC / "about.htm").read_text(encoding="utf-8"))}</article>'))

name_url = f"{SITE}/tasswik/"
name_title = "Tasswik أم Tesswik؟ اعرف المنصة التي تبحث عنها"
name_desc = "تبحث عن Tasswik لإنشاء متجر إلكتروني في الجزائر؟ تعرّف على الفرق بين Tesswik (تيسويق) ومنصة Tasswik الحكومية وتطبيق Taswik Plus."
write(ROOT / "tasswik" / "index.html", page(
    name_title, name_desc, name_url, "website",
    [{"@type": "WebPage", "url": name_url, "name": name_title, "description": name_desc, "inLanguage": ["ar-DZ", "fr"], "publisher": org},
     crumbs(("Tesswik", f"{SITE}/"), ("Tasswik أم Tesswik؟", name_url))],
    "Tasswik أم Tesswik؟", "أسماء متشابهة لمنصات مختلفة في الجزائر.",
    f'<article>{bidi((SRC / "tasswik.htm").read_text(encoding="utf-8"))}</article>'))

latest = max(p.get("updated", p["date"]) for p in posts)
urls = [(f"{SITE}/", "2026-12-30"), (f"{SITE}/profit-calculator/", "2026-12-29"), (about_url, "2026-12-30"), (name_url, "2026-12-30"), (blog_url, latest)]
urls += [(p["url"], p.get("updated", p["date"])) for p in posts]
write(ROOT / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n")
print(f"built {len(posts)} articles")
for p in posts:
    words = len(re.sub(r"<[^>]+>", " ", p["body"]).split())
    print(f"{p['slug']}: {words} words, title {len(p['title']) + 10}, desc {len(p['desc'])}")

write(ROOT / "llms.txt", f"""# Tesswik (تيسويق)

> Tesswik is an Algerian online store builder, currently in development. It is designed to let merchants create a store in Arabic without coding, with cash on delivery and delivery prices for each wilaya (province). You cannot create a store on it yet.

The site is in Arabic. The about page also has short French and English descriptions.

## Main pages

- [Home]({SITE}/): what Tesswik will offer
- [About Tesswik]({about_url}): key facts in Arabic, French and English
- [Tasswik or Tesswik?]({name_url}): how Tesswik differs from the Algerian government platform Tasswik and the Taswik Plus app, which are unrelated
- [Profit calculator]({SITE}/profit-calculator/): free cash on delivery profit calculator for Algerian sellers
- [Blog]({blog_url}): guides to selling online in Algeria

## Articles

""" + "".join(f"- [{p['title']}]({p['url']}): {p['desc']}\n" for p in posts))
