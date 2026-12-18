# The Voice of Becoming Studio Website (v31)

Static editorial website for Fathima Samreen (The Voice of Becoming Studio, `voiceofbecoming.com`).

## Pages
- `site/index.html` - Home (Hero, The problem, What I build, Proof, Ways to work together, Testimonials, 4 AM sign-up, Final call)
- `site/authority/index.html` - Work with me (14-Day Portfolio Visibility Setup, Done for you, Books and frameworks, How it starts)
- `site/case-studies/index.html` (+ `site/case-studies.html` redirect) - Case studies (Parvez Siraj / Lupin, Bhavna Toor / Shenomics, Negar Farahmand / AHX Partners, Founder / Dott 360)
- `site/about.html` - About Fathima Samreen
- `site/newsletter.html` (+ `site/letter/index.html` redirect) - 4 AM weekly letter (Substack)
- `site/chapter-two/index.html` (source: `content/chapter-two.html`) - Chapter Two · Founding 50 (private workspace inside Claude). v31: hero-to-scope sections follow the approved reference layout (orbital ring hero, 50-dot counter, hairline 4-domain frame, 3x2 module cards, ruled 4-step row, boxed scope, role pills); Who built it + Founding 50 + footer kept from v30. Page motion lives in `site/assets/chapter-two.js` and `site/assets/chapter-two.css` (external files, no inline page script needed).

## Build
```bash
# Preview build
SITE_URL=https://vob-site.sites.tab.bot python3 build.py

# Production build (GitHub Pages / voiceofbecoming.com)
SITE_URL=https://voiceofbecoming.com python3 build.py
```

## Test
```bash
node --test test/site.test.js
```
