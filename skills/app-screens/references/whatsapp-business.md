# WhatsApp business messages and Flows

How to show a business on WhatsApp the way it really looks and works. Layouts were drawn from the example pictures in Meta's own guides on 2026-12-22. The render script refuses a message that WhatsApp itself would refuse.

## The two kinds of message

| | Template | Normal message |
|---|---|---|
| When | Any time, after Meta approves it | Only within 24 hours of the customer's last message |
| Who starts | The business | The customer |
| Types | Marketing, utility, authentication | Text, buttons, list, cards, link, location request, Flow |

A film where a business writes first shows a **template**. A film where the customer writes first can show either.

## Every type, with a ready example

| Type | What people see | Example |
|---|---|---|
| Marketing with a picture | Picture, text, grey footer, up to 10 buttons | [wa-template-image](../examples/wa-template-image.json) |
| Marketing with a video | The same, with a play button and a length | [wa-template-video](../examples/wa-template-video.json) |
| Limited-time offer | A gift box with a countdown and a code. The time turns red in the last hour | [wa-limited-offer](../examples/wa-limited-offer.json) |
| Coupon | One button that copies the code | [wa-coupon](../examples/wa-coupon.json) |
| Card carousel | 2 to 10 cards that slide sideways | [wa-carousel](../examples/wa-carousel.json) |
| Product carousel | Cards with a price, then the product page, cart and order | [wa-products](../examples/wa-products.json) |
| Utility with a document | A PDF and the details of a booking or order | [wa-utility](../examples/wa-utility.json) |
| Utility with a map | A map, a name and an address | [wa-location-header](../examples/wa-location-header.json) |
| Verification code | A fixed sentence, a code and a copy button | [wa-code](../examples/wa-code.json) |
| Many buttons | Two buttons and "See all options", which opens a panel | [wa-options](../examples/wa-options.json) |
| List | One button that opens a menu. The choice comes back as a reply | [wa-list](../examples/wa-list.json) |
| Call request | Asks before calling. Allow always, for 7 days or not at all | [wa-call-permission](../examples/wa-call-permission.json) |
| Location request | A button that opens the map to share a place | [wa-location-request](../examples/wa-location-request.json) |
| Flow: booking | A form inside the chat with a calendar, time, name and summary | [wa-flow-booking](../examples/wa-flow-booking.json) |
| Flow: feedback | A menu, a rating and a photo | [wa-flow-feedback](../examples/wa-flow-feedback.json) |

## Writing the job

Messages run in order. A business message can carry these parts:

```json
{ "from": "them",
  "header": { "kind": "image" },
  "text": "Hi Maya, our autumn menu starts today.",
  "footer": "Reply STOP to opt out",
  "buttons": [ { "type": "url", "text": "See the menu" }, { "type": "reply", "text": "Book a table" } ] }
```

| Part | Values |
|---|---|
| `header` | A line of text, or `kind`: `image`, `video`, `document`, `location` |
| `buttons` | `type`: `reply`, `url`, `phone`, `copy`, `list`, `flow`, `location` |
| `offer` | `text`, `code`, and `seconds` for a live countdown |
| `cards` | `text` and `buttons`, or `title` and `price` for products |
| `call` | `true` for a call request |
| `sections` | The rows behind a `list` button |

What the customer does next is a step with `do`:

| `do` | Also needs |
|---|---|
| `reply` | `button` |
| `swipe` | `to`, the card to stop on. The first card is 0 |
| `copy` | |
| `link` | `title`, `address`, `heading`, `text`, `action` |
| `options`, `list`, `call` | `pick` |
| `location` | `place` |
| `order` | |
| `flow` | `screens` |

A Flow screen has a `title`, a `next` button and `parts`: `heading`, `subheading`, `body`, `caption`, `image`, `text`, `area`, `dropdown`, `calendar`, `radio`, `check`, `chips`, `optin`, `upload`, `menu`, `summary`.

## Rules of the app

- Buttons stay on the message after a tap. The answer comes back as a green bubble that quotes the message.
- Link, phone and copy buttons do **not** send a reply. Only reply buttons and list choices do.
- A copied code shows a short "Code copied" line.
- A footer is grey and small. A limited-time offer has none.
- A Flow opens as a panel over the chat. The first screen has a cross, later screens have a back arrow. Every screen with a button says "Managed by the business".
- A Flow is short: one idea per screen, a summary before the last button.
- Marketing messages need the customer's permission first. Show a way to stop them.

## Limits

| Part | Limit |
|---|---|
| Header text, footer | 60 characters |
| Message text | 1,024, or 600 with an offer |
| Buttons | 10. At most 2 links, 1 phone, 1 copy code |
| Button text | 40, on a card 25, on a list button 20 |
| Offer text, offer code | 16 and 15 |
| List | 10 rows and 10 sections. Row title 24, description 72 |
| Flow | Heading 80, field name 20, choice 30, button 35, opt-in 120 |

## What is not exact

- The panels for call preference, location and the finished Flow bubble follow the written rules. Meta's guides had no large picture of them, so compare with a phone before client work.
- Android and iPhone differ a little. These screens follow the iPhone.
- Text is in Inter and icons are from Lucide.

## Sources

Meta's guides, read on 2026-12-22. Their pictures were looked at and not copied.

- [Template components](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/components)
- [Media card carousel](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/media-card-carousel-templates)
- [Product card carousel](https://developers.facebook.com/documentation/business-messaging/whatsapp/catalogs/product-card-carousel-template-messages)
- [Limited-time offer](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/limited-time-offer-templates)
- [Coupon codes](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/coupon-templates)
- [Call permission request](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/call-permission-request-message-template) and [its choices](https://developers.facebook.com/documentation/business-messaging/whatsapp/calling/user-call-permissions)
- [Utility templates](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/utility-templates/utility-templates)
- [Copy code button](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/authentication-templates/copy-code-button-authentication-templates)
- [List messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/interactive-list-messages) and [reply buttons](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/interactive-reply-buttons-messages)
- [Location request](https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/location-request-messages)
- [Flow components](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/components) and [Flow messages](https://developers.facebook.com/documentation/business-messaging/whatsapp/flows/guides/sendingaflow)
