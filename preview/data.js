window.PREVIEWS = {
  "pro-serum-launch": {
    "title": "Scalp Serum is now open for wholesale",
    "subject": "Scalp Serum is now open for wholesale",
    "preheader": "Your pricing, opening-order terms, and a quick way to restock your usuals.",
    "utm_campaign": "cmp_b2b_scalp-serum-wholesale_20270112",
    "sends": "One-off campaign to the Pro (wholesale) segment: salons, dermatology practices, med spas.",
    "bytes": 16143,
    "scenarios": [
      {
        "id": "01-salon-preferred",
        "about": "Salon on the Preferred tier with an account rep and two products to restock.",
        "data": {
          "person": {
            "first_name": "Jo",
            "email": "jo@copperandcomb.example",
            "Practice Name": "Copper & Comb",
            "Account Type": "Salon",
            "Pro Tier": "Preferred",
            "Account Rep Name": "Dana Whitfield",
            "Account Rep Email": "dana@fernhollow.example",
            "Recommended Products": [
              "FH-DRC-60",
              "FH-SS-2OZ"
            ]
          }
        }
      },
      {
        "id": "02-dermatology-partner",
        "about": "Dermatology practice on the base tier. Rep is named but has no email on file. Nothing to restock.",
        "data": {
          "person": {
            "first_name": "priya",
            "email": "priya@blueridgederm.example",
            "Practice Name": "Blue Ridge Dermatology",
            "Account Type": "Dermatology",
            "Pro Tier": "Partner",
            "Account Rep Name": "Sam Ortega"
          }
        }
      },
      {
        "id": "03-email-only",
        "about": "Imported from a trade-show list: an address and nothing else.",
        "data": {
          "person": {
            "email": "orders@example.com"
          }
        }
      },
      {
        "id": "04-discontinued-product",
        "about": "One of the restock IDs has been removed from the catalog. Klaviyo skips the send.",
        "data": {
          "person": {
            "first_name": "Lena",
            "email": "lena@example.com",
            "Account Type": "Salon",
            "Recommended Products": [
              "FH-DRC-60",
              "FH-OLD-001"
            ]
          }
        },
        "skipped": "catalog item 'FH-OLD-001' not found"
      }
    ]
  },
  "refill-reminder": {
    "title": "Your Fernhollow refill is coming up",
    "subject": "Your refill ships {% if event.next_charge_date %}{{ event.next_charge_date|format_date_string|date:'F j' }}{% else %}soon{% endif %}",
    "preheader": "Nothing to do if you're all set. Skip, move, or add to it before it ships.",
    "utm_campaign": "flow_refill-reminder_e1",
    "sends": "Refill reminder flow, email 1. Triggered by the subscription app's upcoming-charge event, three days ahead.",
    "bytes": 17351,
    "scenarios": [
      {
        "id": "01-two-items",
        "about": "The common case: two items, month three, no serum on the subscription yet.",
        "data": {
          "person": {
            "first_name": "Marisol",
            "email": "marisol@example.com",
            "Subscription Month": 3
          },
          "event": {
            "subscription_id": "sub_48213",
            "next_charge_date": "2027-01-05T00:00:00",
            "$value": 84.0,
            "shipping_address": {
              "city": "Asheville",
              "region": "NC"
            },
            "extra": {
              "line_items": [
                {
                  "title": "Daily Root Complex",
                  "variant": "60 capsules",
                  "quantity": 1,
                  "line_price": 58.0,
                  "image": "https://kiransilwal10.github.io/klaviyo-email-samples/assets/img/daily-root-complex.png"
                },
                {
                  "title": "Gentle Scalp Wash",
                  "variant": "8 oz",
                  "quantity": 1,
                  "line_price": 26.0,
                  "image": "https://kiransilwal10.github.io/klaviyo-email-samples/assets/img/gentle-scalp-wash.png"
                }
              ]
            }
          }
        }
      },
      {
        "id": "02-has-serum-month-seven",
        "about": "Already gets the serum, so no add-on. Seven months in, so the later milestone shows.",
        "data": {
          "person": {
            "first_name": "theo",
            "email": "theo@example.com",
            "Subscription Month": 7,
            "Has Scalp Serum": true
          },
          "event": {
            "subscription_id": "sub_51877",
            "next_charge_date": "2027-01-18T00:00:00",
            "$value": 106.0,
            "shipping_address": {
              "city": "Tulsa",
              "region": "OK"
            },
            "extra": {
              "line_items": [
                {
                  "title": "Daily Root Complex",
                  "variant": "60 capsules",
                  "quantity": 1,
                  "line_price": 58.0,
                  "image": "https://kiransilwal10.github.io/klaviyo-email-samples/assets/img/daily-root-complex.png"
                },
                {
                  "title": "Scalp Serum",
                  "variant": "2 oz",
                  "quantity": 1,
                  "line_price": 48.0,
                  "image": "https://kiransilwal10.github.io/klaviyo-email-samples/assets/img/scalp-serum.png"
                }
              ]
            }
          }
        }
      },
      {
        "id": "03-no-line-items",
        "about": "The event arrived with an empty line_items list.",
        "data": {
          "person": {
            "first_name": "Priya",
            "email": "priya@example.com",
            "Subscription Month": 1
          },
          "event": {
            "subscription_id": "sub_60012",
            "next_charge_date": "2027-01-09T00:00:00",
            "shipping_address": {
              "city": "Madison",
              "region": "WI"
            },
            "extra": {
              "line_items": []
            }
          }
        }
      },
      {
        "id": "04-bare-event",
        "about": "Worst case: no name, no date, no address, no total, and an item missing its photo, variant and price.",
        "data": {
          "person": {
            "email": "someone@example.com",
            "Subscription Month": "4"
          },
          "event": {
            "extra": {
              "line_items": [
                {
                  "title": "Daily Root Complex"
                }
              ]
            }
          }
        }
      }
    ]
  },
  "welcome-01": {
    "title": "Welcome to Fernhollow",
    "subject": "Welcome to Fernhollow. Here's how this works.",
    "preheader": "What to expect month by month, and one small thing to do today.",
    "utm_campaign": "flow_welcome_e1",
    "sends": "Welcome flow, email 1. Triggered when someone joins the newsletter list.",
    "bytes": 18968,
    "scenarios": [
      {
        "id": "01-full-profile",
        "about": "Took the quiz, has a product match, already subscribed.",
        "data": {
          "person": {
            "first_name": "Marisol",
            "email": "marisol@example.com",
            "Hair Goal": "Thinning",
            "Recommended Product ID": "FH-DRC-60",
            "Subscription Status": "active"
          }
        }
      },
      {
        "id": "02-no-first-name",
        "about": "Signed up from the footer form: no name, no quiz, not a subscriber.",
        "data": {
          "person": {
            "email": "reader@example.com",
            "Hair Goal": "Shedding"
          }
        }
      },
      {
        "id": "03-shouting-name",
        "about": "Name typed in all caps at checkout. Product match has no tagline in the catalog.",
        "data": {
          "person": {
            "first_name": "DEVON",
            "email": "devon@example.com",
            "Hair Goal": "Postpartum",
            "Recommended Product ID": "FH-GS-8OZ"
          }
        }
      },
      {
        "id": "04-unknown-goal",
        "about": "Quiz answer we have no copy for. Should fall through to the general intro.",
        "data": {
          "person": {
            "first_name": "Ana",
            "email": "ana@example.com",
            "Hair Goal": "Texture change"
          }
        }
      },
      {
        "id": "05-email-only",
        "about": "The emptiest profile that can receive this email: an address and nothing else.",
        "data": {
          "person": {
            "email": "someone@example.com"
          }
        }
      },
      {
        "id": "06-stale-product-id",
        "about": "Recommended Product ID points at something no longer in the catalog. Klaviyo skips the send.",
        "data": {
          "person": {
            "first_name": "Jules",
            "email": "jules@example.com",
            "Recommended Product ID": "FH-OLD-001"
          }
        },
        "skipped": "catalog item 'FH-OLD-001' not found"
      }
    ]
  }
};
