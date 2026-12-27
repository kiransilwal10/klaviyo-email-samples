# UTM conventions

Every link to the site gets the same four parameters. Lowercase only, hyphens inside a word, underscores between parts. No spaces, ever, because `Welcome Flow` and `welcome-flow` show up as two different campaigns in reporting.

| Parameter | Value | Example |
|---|---|---|
| `utm_source` | always `klaviyo` | `klaviyo` |
| `utm_medium` | always `email` | `email` |
| `utm_campaign` | which send | `flow_welcome_e1` |
| `utm_content` | which link in that send | `hero_cta` |

## utm_campaign

Flows: `flow_<flow-name>_e<step>`

- `flow_welcome_e1`
- `flow_refill-reminder_e1`

Campaigns: `cmp_<audience>_<name>_<yyyymmdd>`, where the date is the send date.

- `cmp_b2b_scalp-serum-wholesale_20270112`
- `cmp_dtc_spring-sale_20270315`

The `flow_` and `cmp_` prefixes mean one filter in analytics separates automated revenue from campaign revenue. The audience part does the same for B2B against consumer.

## utm_content

`<module>_<element>`: the block the link sits in, then the thing clicked.

- `header_logo`
- `hero_cta`
- `actions_skip`
- `addon_scalp-serum`
- `restock_item-2` (links inside a loop end with their position)

This is what answers "did people click the button or the product photo?" without setting up anything extra.

## How it's enforced

Nobody types a UTM string by hand. In the source a link looks like this:

```html
<a href="https://www.fernhollow.example/quiz" data-utm="quiz_cta">
```

`utm_campaign` is declared once at the top of the email file. `tools/build.py` reads both and writes:

```html
<a href="https://www.fernhollow.example/quiz?utm_source=klaviyo&amp;utm_medium=email&amp;utm_campaign=flow_welcome_e1&amp;utm_content=quiz_cta">
```

The build stops with an error if:

- a site link has no `data-utm`
- `data-utm` isn't in `module_element` form
- `utm_campaign` doesn't match one of the two patterns above

If a URL already has a query string (`?action=skip`), the UTMs are joined with `&` instead of a second `?`.

## What doesn't get tagged

- Unsubscribe, preferences and view-in-browser links. Klaviyo generates those.
- `mailto:` and `tel:` links.

## One thing to watch

Catalog URLs (`{{ catalog_item.url }}`) get `?utm_...` appended, so they need to be stored without a query string of their own. If the catalog feed adds tracking parameters, the join would produce a second `?` and break the link.
