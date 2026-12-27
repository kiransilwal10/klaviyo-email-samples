# Hand-coded Klaviyo emails

Three emails written by hand for Klaviyo: a welcome, a subscription refill reminder, and a B2B wholesale launch. All copy is live text, the layout is built from shared modules, and every dynamic value has a fallback.

**Live preview: https://kiransilwal10.github.io/klaviyo-email-samples/**

The preview lets you render each email against different sample profiles, including ones with most of their data missing.

The brand, Fernhollow, is made up. I picked a subscription hair wellness company so the emails would have realistic problems to solve: quiz answers on the profile, recurring orders in event data, a product catalog, and a wholesale audience alongside the consumer one.

| Email | Type | What it shows |
|---|---|---|
| [Welcome, email 1](src/emails/welcome-01.html) | Flow | Copy that changes with a profile property, a catalog lookup with a fallback block, a greeting that still reads right with no first name |
| [Refill reminder](src/emails/refill-reminder.html) | Flow | A loop over line items from event data, date and currency formatting, a conditional add-on, milestone copy from a numeric property |
| [Wholesale launch](src/emails/pro-serum-launch.html) | Campaign, B2B | Pricing by tier in an accessible data table, a restock list that loops catalog lookups, account rep details with a fallback |

<table>
  <tr>
    <td width="46%"><img src="docs/screenshots/welcome-01--01-full-profile--desktop.png" alt="Welcome email on desktop, with a first name and a product match"></td>
    <td width="27%"><img src="docs/screenshots/refill-reminder--04-bare-event--mobile.png" alt="Refill reminder on a phone, rendered from an event with almost no data"></td>
    <td width="27%"><img src="docs/screenshots/pro-serum-launch--01-salon-preferred--dark.png" alt="Wholesale launch email on a phone in dark mode"></td>
  </tr>
  <tr>
    <td>Welcome, full profile</td>
    <td>Refill reminder, nearly empty event</td>
    <td>Wholesale launch, dark mode</td>
  </tr>
</table>

## Why the focus on missing data

At WhoSailing I wrote SMS and email templates against public property records, where a first name was often missing. I got into the habit of writing the no-data version of a sentence first and treating the personalized one as the upgrade. These emails are built the same way.

A few of the patterns.

The sentence closes early instead of saying "Hi there":

```django
Good to have you here{% if first_name %}, {{ first_name|title }}{% endif %}.
```

A product is only looked up when there's an ID, because a catalog lookup that finds nothing makes Klaviyo skip the whole send:

```django
{% if person|lookup:'Recommended Product ID' %}
  {% catalog person|lookup:'Recommended Product ID' %} ... {% endcatalog %}
{% else %}
  ... prompt to take the quiz ...
{% endif %}
```

The fallback noun changes with the branch it's in, so it always fits the sentence:

```django
{% if person|lookup:'Account Type' == 'Salon' %}
  ... {{ person|lookup:'Practice Name'|default:'your salon' }} can send them home with ...
{% elif person|lookup:'Account Type' == 'Dermatology' %}
  ... {{ person|lookup:'Practice Name'|default:'your practice' }} can stock ...
{% endif %}
```

Each email has a set of JSON fixtures in [`fixtures/`](fixtures) covering the normal case and the bad ones: no name, a name in all caps, an empty line item list, an event with no date or address, a product ID that's no longer in the catalog. Every fixture says what copy should and shouldn't appear, and the tests hold the templates to it. [`docs/data-contract.md`](docs/data-contract.md) lists every tag each email reads and what happens when it's empty.

## How it's put together

```
src/modules/    header, footer, button, product card, help strip, document open and close
src/emails/     one file per email: its own sections plus includes for the shared modules
dist/           compiled HTML, one file per email, ready to paste into Klaviyo
fixtures/       sample profiles and events
preview/        each email rendered against each fixture
tools/          build, local render, screenshots
tests/          pytest
```

Klaviyo templates can't include other files, so [`tools/build.py`](tools/build.py) does it. It's about 150 lines of Python with three jobs:

1. **Includes.** `<!-- @include button.html href="..." label="..." -->` drops in a module and fills its slots. A missing slot fails the build.
2. **UTMs.** Every link to the site carries `data-utm="module_element"` in the source. The build expands that into the full query string using the campaign name from the top of the file. A link with no `data-utm` fails the build, so an untagged link can't reach `dist/`. The convention is in [`docs/utm-conventions.md`](docs/utm-conventions.md).
3. **Source notes.** Comments written as `<!--# ... -->` explain the why in the source and are stripped from the output, which keeps the compiled files between 15 and 19 KB.

In a Klaviyo account I'd expect the header, footer, help strip and product card to be saved as universal content so one edit reaches every template. Here the build step stands in for that.

## Testing

Klaviyo's template language is Django's, so [`tools/klaviyo_shim.py`](tools/klaviyo_shim.py) renders the templates locally with Django's engine plus the Klaviyo-only tags these emails use (`catalog`, `currency_format`, `lookup`, `format_date_string`, the unsubscribe and preference links). A tag it doesn't know raises an error instead of guessing.

`pytest` then runs 132 checks across every email and fixture:

- nothing is left unrendered, and no blank value leaves stray punctuation behind (`Hi ,` or `Shipping to , NC`)
- every link to the site has all four UTM parameters, in the agreed format, with the right campaign name
- every image has alt text and dimensions
- one `h1`, no skipped heading levels, layout tables marked `role="presentation"`, data tables with scoped headers, no "click here" links
- every text and background pair meets WCAG AA contrast in both light and dark
- compiled size stays under Gmail's 102 KB clipping limit
- `dist/` matches what `src/` builds to

## What's in the HTML

- **Responsive without relying on media queries.** The product card's two columns are inline-block divs that wrap on their own, with a ghost table for Outlook. Media queries only refine padding and type size.
- **Dark mode.** `color-scheme` meta tags, a `prefers-color-scheme` block, and `[data-ogsc]` / `[data-ogsb]` selectors for Outlook.com and the Outlook apps. The wordmark is text, so there's no logo to swap.
- **Outlook on Windows.** A fixed-width wrapper table in conditional comments, 96 dpi settings, a font override so a missing web font doesn't fall back to Times New Roman, and a padded-link button that doesn't need VML.
- **Accessibility.** `lang` and `dir` set, an `article` role on the wrapper, real headings, decorative images with empty alt text, a labelled link where "Reorder" repeats, and a real `<table>` with `<th scope>` for pricing.
- **Details.** A preheader padded so body copy doesn't leak into the inbox preview, and a reset for the blue links iOS adds to dates and addresses.

## What I've checked, and what I haven't

Checked: Chrome at desktop and phone widths, in light and dark, through [`tools/shots.py`](tools/shots.py). The screenshots in `docs/screenshots/` come from that.

Not yet: I don't have a Litmus or Email on Acid license, so the Outlook and Gmail-specific code follows documented patterns but hasn't been through a full client matrix. I also haven't sent these from a Klaviyo account. The tags follow Klaviyo's [dynamic content reference](https://help.klaviyo.com/hc/en-us/articles/4408802648731) and [catalog lookup reference](https://help.klaviyo.com/hc/en-us/articles/360004785571). A few things I use are standard Django that those pages don't show an example of (`==`, `not`, `forloop.counter`), and the first thing I'd do in a real account is preview each template against a live profile to confirm them.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python tools/build.py      # src/ -> dist/
python tools/render.py     # dist/ x fixtures/ -> preview/
pytest                     # all checks
python tools/shots.py      # screenshots (uses your installed Chrome)
```

Then open `index.html`.

Kiran Silwal · [LinkedIn](https://www.linkedin.com/in/silwal-kiran/) · kiransilwal2002@gmail.com
