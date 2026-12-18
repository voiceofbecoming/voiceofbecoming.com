const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const SITE = path.join(__dirname, "..", "site");
const pages = [
  "index.html",
  "authority/index.html",
  "case-studies/index.html",
  "about.html",
  "newsletter.html",
  "blog/four-questions-before-i-write.html",
  "blog/the-articulation-gap.html",
  "chapter-two/index.html",
];
const redirects = [
  "case-studies.html",
  "letter/index.html",
  "blog.html",
  "calendar.html",
  "freebies.html",
];

function read(rel) {
  return fs.readFileSync(path.join(SITE, rel), "utf8");
}

function visibleText(h) {
  return h
    .replace(/<script[\s\S]*?<\/script>/gi, "")
    .replace(/<style[\s\S]*?<\/style>/gi, "")
    .replace(/<[^>]+>/g, " ");
}

test("all primary pages and redirects exist with viewport and title", () => {
  for (const p of pages) {
    const h = read(p);
    assert.ok(h.includes('name="viewport"'), p + " missing viewport meta");
    assert.match(h, /<title>[^<]+<\/title>/, p + " missing title");
    assert.ok(h.includes("<main"), p + " missing <main> landmark");
    assert.ok(h.includes("<header"), p + " missing <header> landmark");
    assert.ok(h.includes("<footer"), p + " missing <footer> landmark");
  }
  for (const r of redirects) {
    const h = read(r);
    assert.ok(h.includes("location.replace"), r + " missing redirect");
  }
});

test("all local asset references resolve on disk", () => {
  for (const p of pages) {
    const h = read(p);
    const dir = path.dirname(path.join(SITE, p));
    for (const m of h.matchAll(/(?:src|href)="([^"]+)"/g)) {
      const ref = m[1];
      if (/^(https?:|mailto:|#|javascript:)/.test(ref)) continue;
      const clean = ref.split("#")[0].split("?")[0];
      if (!clean) continue;
      const target = clean.startsWith("/")
        ? path.join(SITE, clean.slice(1))
        : path.resolve(dir, clean);
      const exists =
        fs.existsSync(target) ||
        (clean.endsWith("/") && fs.existsSync(path.join(target, "index.html")));
      assert.ok(exists, `${p}: broken local reference ${ref} -> ${target}`);
    }
  }
});

test("strict editorial rules: zero Kit, zero €700, zero free audit, zero memoir, zero em-dashes, zero placeholders", () => {
  const js = read("assets/site.js");
  assert.ok(!/kit\.com|convertkit|formsubmit/i.test(js), "site.js still contains Kit/FormSubmit");

  for (const p of [...pages, ...redirects]) {
    const h = read(p);
    const text = visibleText(h);
    assert.ok(!/[\u2014]/.test(text), p + " has an em dash");
    assert.ok(!/app\.kit\.com|convertkit/i.test(h), p + " contains Kit/ConvertKit reference");
    assert.ok(!/formsubmit\.co/i.test(h), p + " contains FormSubmit reference");
    assert.ok(!/€\s?700|\b700\s*€|\$700/i.test(text), p + " mentions €700 or $700");
    assert.ok(!/free audit/i.test(text), p + " mentions free audit");
    assert.ok(!/memoir/i.test(text), p + " says memoir");
    assert.ok(!/Muslim women/i.test(text), p + " still has old Muslim-women-only positioning");
    assert.ok(!/Portfolio Career Collective/i.test(text), p + " mentions Portfolio Career Collective");
    assert.ok(!/(lorem|ipsum|TODO|TBD|\[ADD:|\[WORKBOOK|\[insert)/i.test(text), p + " has an unfilled placeholder");
  }
});

test("home page Copy Pack content and Substack/Topmate links", () => {
  const h = read("index.html");
  assert.ok(h.includes("Visibility for senior leaders"));
  assert.ok(h.includes("in the AI era"));
  assert.ok(h.includes("https://topmate.io/fathima_samreen/504857"));
  assert.ok(h.includes("https://thevoiceofbecoming.substack.com/subscribe"));
  assert.ok(h.includes("14-Day Portfolio Visibility Setup"));
  assert.ok(h.includes("Done for you"));
  assert.ok(h.includes("Books and frameworks"));
  assert.ok(h.includes("Shenomics, Dott 360, Lupin and AHX Partners"));
  assert.ok(h.includes("SIWAA 2025"));
  assert.ok(h.includes("Built from Warangal, for leaders around the world."));
  assert.ok(h.includes("Fathima Samreen"));
});

test("work with me page Copy Pack content", () => {
  const h = read("authority/index.html");
  assert.ok(h.includes("Two ways to get known"));
  assert.ok(h.includes("14-Day Portfolio"));
  assert.ok(h.includes("€1,000 · 4 places a month"));
  assert.ok(h.includes("Voice and Boundaries Charter"));
  assert.ok(h.includes("Claude account"));
  assert.ok(h.includes("From €1,500 a month · 3-month minimum · 3 clients at a time"));
  assert.ok(h.includes("Books and"));
  assert.ok(h.includes("Book a 20-minute clarity call."));
  assert.ok(h.includes("https://topmate.io/fathima_samreen/504857"));
});

test("case studies page keeps approved clients intact without invented quotes", () => {
  const h = read("case-studies/index.html");
  assert.ok(h.includes("The work, and"));
  assert.ok(h.includes("Parvez Siraj") && h.includes("parvez.jpg"));
  assert.ok(h.includes("Bhavna Toor") && h.includes("bhavna.webp"));
  assert.ok(h.includes("Negar Farahmand") && h.includes("negar.jpg"));
  assert.ok(h.includes("Dott 360"));
  assert.ok(h.includes("Shenomics"));
  assert.ok(h.includes("AHX Partners"));
  assert.ok(h.includes("Want to see what this could look like for you?"));
});

test("about and 4 AM pages Copy Pack content", () => {
  const about = read("about.html");
  assert.ok(about.includes("Hi, I'm"));
  assert.ok(about.includes("Fathima Samreen"));
  assert.ok(about.includes("fathima-standing.jpg"));
  assert.ok(about.includes("What's Your Aukaath?"));
  assert.ok(about.includes("SIWAA 2025"));
  assert.ok(about.includes("strategy, psychology, narrative and executive presence"));

  const nl = read("newsletter.html");
  assert.ok(nl.includes("https://thevoiceofbecoming.substack.com/subscribe"));
  assert.ok(nl.includes("The Aukaath Letter"));
  assert.ok(nl.includes("Articulation Workbook"));
  assert.ok(nl.includes("turn that worried hour into a building hour"));
  assert.ok(!nl.includes("<form"), "newsletter.html should not have a Kit form");
});

test("chapter two page carries the Founding 50 messaging, dark design and external motion script", () => {
  const h = read("chapter-two/index.html");
  const text = visibleText(h);
  for (const s of [
    "Chapter Two · Founding 50",
    "Where what you know becomes what you're",
    "known for.",
    "50 founding spots only",
    "Apply for a founding spot",
    "See what's inside",
    "Back to the studio",
    "Twenty years of judgement.",
    "People search your name before they ever meet you.",
    "Built on the four domains",
    "Executive Presence",
    "One space for everything",
    "Story Bank", "Your thinking", "Posts that land", "Carousels and repurposing", "Profile setup", "Your dashboard",
    "Inside Claude, ",
    "Fifteen minutes a day",
    "I can't see them.",
    "One focus: your visibility",
    "Everything outside that",
    "Wherever your career is today,",
    "Experienced people",
    "Chiefs of Staff", "Doctors and specialists", "Subject experts",
    "Fathima",
    "36K",
    "LinkedIn followers for a client",
    "Newsletter members for a Chief of Staff",
    "SIWAA 2025",
    "Be one of",
    "Founding members get Chapter Two at no cost.",
    "Or DM me CHAPTER on LinkedIn",
    "fathima@voiceofbecoming.com",
    "© 2026 The Voice of Becoming Studio · Warangal, India",
    "Chapter Two runs inside Claude, made by Anthropic. It is built by The Voice of Becoming Studio and is not made or endorsed by Anthropic.",
  ]) assert.ok(text.includes(s), "chapter two missing: " + s);
  assert.ok(h.includes('href="#founding-50"') && h.includes('id="founding-50"'));
  assert.ok(h.includes('href="#inside"') && h.includes('id="inside"'));
  assert.ok(h.includes("mailto:fathima@voiceofbecoming.com?subject=Chapter%20Two%20Founding%2050"));
  assert.ok(h.includes("https://www.linkedin.com/in/fathimasamreen/"));
  assert.ok(/assets\/styles\.css\?v=b15e0d9e/.test(h), "shared site stylesheet kept");
  assert.ok(/<script[^>]+src="\.\.\/assets\/chapter-two\.js\?v=[0-9a-f]+"[^>]*defer/.test(h), "external chapter two script");
  assert.ok(!/52-Week|15 Min a Week|Join the waitlist|substack\.com\/embed/i.test(h), "old Chapter Two copy still present");
  assert.ok(/<meta property="og:title" content="Chapter Two · Where what you know/.test(h));
  const js = read("assets/chapter-two.js");
  assert.ok(js.includes("IntersectionObserver") && js.includes("prefers-reduced-motion"));
  const css = read("assets/chapter-two.css");
  assert.ok(css.includes("prefers-reduced-motion"));
  assert.ok(!/background:\s*(#fff\b|#ffffff|white)/i.test(css), "no light panels");  // v4.1: hero portrait, uncluttered callouts, Articulation Workbook bonus
  assert.ok(/<img[^>]+src="\.\.\/assets\/img\/c2-hero-fathima\.webp"[^>]+width="1856" height="2304"[^>]+fetchpriority="high"/.test(h), "hero portrait of Fathima");
  assert.ok(fs.existsSync(path.join(SITE, "assets/img/c2-hero-fathima.webp")), "hero portrait file exists");
  for (const img of ["c2-screen-today", "c2-screen-create", "c2-screen-wins", "c2-screen-authority", "c2-screen-me"]) {
    assert.ok(fs.existsSync(path.join(SITE, "assets/img/" + img + ".webp")), img + " exists");
    assert.ok(h.includes("assets/img/" + img + ".webp"), img + " used");
  }
  assert.ok(!/class="c2-shot">(?:(?!<\/div>)[\s\S])*c2-calls/.test(h), "callouts never sit over a screenshot");
  assert.ok(text.includes("Included free when you apply for Founding 50") && text.includes("Articulation") && text.includes("Every Founding 50 applicant receives my Articulation Workbook free"), "workbook bonus");
  assert.ok(!/id="founding-50"[\s\S]*workbook\.webp/.test(h), "bonus does not reuse the old workbook cover");
  assert.ok(!/\u2014/.test(text), "no em-dashes on chapter two");
});

