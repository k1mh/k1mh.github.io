# Eau Kulen — Local Website Concept

Independent academic website concept prepared for Cheam Kimhong. Not affiliated with or operated by Eau Kulen or Kulara Water. No real commerce, account registration, message delivery, or analytics collection.

## Start locally (Windows/macOS/Linux)

1. Extract the ZIP and open the `eau-kulen-local` folder in VS Code.
2. Install Node.js 18+ if it is not already installed (https://nodejs.org/).
3. Open the integrated terminal in this folder and run:

```bash
npm run dev
```

4. Open http://localhost:3000 in a browser. Keep the terminal open. Press Ctrl+C to stop the server.

No npm install, external font service, credentials or paid builder needed. The website is prebuilt and the server binds to 127.0.0.1 only. To use a different port: `PORT=3001 npm run dev` (macOS/Linux) or `$env:PORT=3001; npm run dev` (PowerShell). Default canonical configuration uses localhost:3000; for other origins, rebuild with SITE_URL as described below.

## Structure

- `src/build.mjs`: page templates, product data, article copy, source-driven content, page metadata and schema. Edit here, then run `npm run build`.
- `public/`: all 16 generated static HTML pages (seven main pages, five bottle detail pages, four journal articles), CSS, JS, sitemap, robots and product JSON.
- `public/assets/`: optimized local images and supplied logo; no remote asset dependency.
- `public/style.css`: layout, responsive breakpoints, color, typography and animations.
- `public/app.js`: navigation, scroll animation, product search/filter, local cart, checkout demonstration and form validation.
- `server.mjs`: lightweight Node HTTP server.
- `tests/`: HTTP and optional Playwright browser checks, recorded results.

## Brand and content

Creative basis: supplied Eau Kulen Brand Analysis by Cheam Kimhong, specifically The Innocent archetype, Cambodian identity, young active consumers/families/outdoor enthusiasts, and Pure Water. Pure Moments. Proposed independent concept copy is not presented as official company advertising. Original logo and five supplied product photographs are reused, resized and optimized without relabeling. Hero uses the original 500 mL photograph as an independent layer against generated forest imagery and live HTML text. Other campaign scenes are generated illustrations; some are crops from the approved storyboard and are low resolution. The landscape images are not documentary photographs of actual water sources. The lifestyle images can contain imperfect generated packaging; they are not used as product references. The supplied greener-future campaign is presented as reference artwork, not independently verified environmental results. External links are optional and require an internet connection.

Official references consulted for factual content:
- https://eaukulen.com/ — brand identity and producer.
- https://eaukulen.com/products/ — bottle formats and two water-source regions.
- https://eaukulen.com/contact/ — published contact details.

## SEO/GEO and privacy

Static crawlable HTML structure, distinct titles and descriptions, a single H1 per page, accessible headings and image alt text, internal linking, canonical URLs, Open Graph metadata, XML sitemap, JSON-LD Brand/WebSite/WebPage/Product/Article/BreadcrumbList where relevant, and visible FAQs. Natural language content is intended to support future discoverability; no ranking or AI citation is guaranteed. Keyword search volumes and SEO performance have not been measured. The local concept defaults to `noindex,nofollow` and `Disallow: /` because it is private. The local server is not a production hosting service.

If authorized to publish a public concept, set `SITE_URL` to its own domain and `PUBLIC_SITE=1` before `npm run build`. Example on macOS/Linux: `SITE_URL=https://your-domain.example PUBLIC_SITE=1 npm run build`. PowerShell: `$env:SITE_URL='https://your-domain.example'; $env:PUBLIC_SITE='1'; npm run build`. Obtain rights/permissions and verify content, pricing, stock, product details, and integrations before publishing. Do not use the official company's domain as your canonical URL. To restore private defaults, clear the two environment variables and rebuild.

## Demo shop and contact

Prices are fictional UI examples. The cart stores quantities locally using browser Local Storage. Checkout reviews and clears the demo cart, with no orders or payment processed. The contact form validates inputs and shows a local confirmation without saving or transmitting them. The published phone/email links are real official contact channels, not the demo form. No customer data is collected by this project.

## Testing

`python tests/http_test.py` uses the standard library to check the Node server, pages, internal links/assets, metadata and private directives. `tests/browser_test.py` is an optional end-to-end Playwright script; install Python Playwright and its Chromium browser first (`pip install playwright`, `python -m playwright install chromium`). You can set `CHROMIUM_PATH` to an existing Chromium binary. Browser navigation was blocked by the authoring environment, so the HTTP tests and offline in-memory Chromium render/DOM tests were used instead. The offline DOM test mocks product fetch and local storage. See `tests/results.txt` for the actual checks. Browser navigation, cross-page storage persistence, and independent Lighthouse performance/accessibility audits have not been fully verified. No live deployment has been performed.

## Implementation decisions

The initially suggested Next.js/Tailwind/GSAP stack was replaced with native HTML/CSS/JS and Node because the package registry was unreachable. This keeps the deliverable runnable offline without installing dependencies. Georgia/Arial are local fallback fonts instead of the proposed Cormorant Garamond/Manrope; no third-party font binaries are bundled. The design is inspired by, not copied from, FIJI Water. Original image plans have been adapted to available assets; additional full-resolution original lifestyle/nature photographs and independent source-location photography would improve a public release.

## V2 — Product lineup and transparent logo

Home and Products now use the five existing product packshots as a selectable lineup. Click a bottle to highlight it and update its details and product link; arrow keys, Home, End and Space are supported. On narrow screens the lineup scrolls horizontally. With JavaScript disabled, each bottle remains an ordinary product link. The Shop retains its original cards and cart. The supplied transparent 250 × 106 PNG replaces the old logo everywhere, including the favicon. Other campaign imagery has been intentionally left unchanged for a separate review.

V2 HTTP checks passed for all 16 pages. The offline Chromium selector test (`python tests/lineup_test.py`, with Playwright and Chromium installed) did not complete in the authoring environment; interactive rendering still needs verification. Set `CHROMIUM_PATH` to your browser executable if required.

## V5 final local edition
- Light mist footer, original transparent logo with no white backing.
- New standalone hydration artwork, retained full-size flowing-water illustration for mineral-water education, and original recycling graphic using the supplied bottle photograph. Lifestyle images and product selector unchanged.
- All campaign imagery is illustrative; official bottle packshots remain unchanged. No payment or contact submission backend.
- To avoid old cached assets, stop the previous server, extract this archive into a new folder, and restart from that folder.
