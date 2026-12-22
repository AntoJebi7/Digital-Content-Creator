# Business software: hotel systems, sales, billing and more

For a video about software that runs a business, when there are no screenshots. Twelve screens cover the kinds people use most. They are our own designs that follow the working order real products share. They are not copies of one product.

**When a real product is named, look at it first.** Open its website, help pages or demo and note the menu, the colours and the words it uses. Ask the person for a screenshot or a recording. Their own screen is always better than a drawn one. If only the drawn screen is possible, say in the video that the screen was recreated.

## The twelve screens

| `app` | What happens | Rules it keeps |
|---|---|---|
| `booking-engine` | Dates, rooms, a rate, guest details, reference | The price is for the whole stay. Taxes are shown before the button. A room says how many are left |
| `front-desk` | A guest is moved to a room and checked in | A bar starts at midday because guests arrive in the afternoon and leave in the morning. Two guests cannot hold one room on the same night. A red dot is a room that needs cleaning |
| `rate-grid` | One price change goes to every channel | A closed day sells nothing. Nothing changes outside until it is saved |
| `crm-board` | A deal moves to the next stage | The totals above the columns follow the card |
| `classic-billing` | A sales bill typed with the keyboard | No mouse. Enter moves to the next field. The program asks before it saves |
| `invoice` | Written, sent, paid | The status goes from draft to sent to paid and never skips |
| `pos` | Items tapped, payment, receipt | The bill, the card screen and the receipt show the same total |
| `helpdesk` | A ticket is answered and solved | A solved ticket leaves the open list and the count drops |
| `records` | Search, open, change, save | The list changes only after saving |
| `insights` | One filter changes every number and chart | The axis stays the same so the two views can be compared |
| `schedule` | A task moves and the linked work follows | Work never starts before the work it waits for |
| `automation` | Steps run in order | A step runs only after the steps before it |

Start from the file with the same name in [examples](../examples). `records` has two: `stock-records` and `stock-records-classic`.

## Old look or modern look

Every screen except `classic-billing`, which is always old, has both. Add this to the job for the old one:

```json
"look": { "era": "classic" }
```

| | Modern | Classic |
|---|---|---|
| Window | Browser with a web address | Program window with a title bar, menus and a status bar |
| Type and shapes | Clean type, round corners, white space | Small system type, square corners, grey panels, dense tables |
| Colour | One accent on white | Blue title bar, grey background |
| How people work | Mouse and touch, side panels | Keyboard, function keys, pop-up questions |
| Good for | New products, promos | Before and after films, training, trades that still use it |

A strong promo idea: show the job in the classic look, cut to the same job in the modern look. The content can be the same in both files.

`look.accent` sets the colour. `content.currency` sets the money sign and `content.locale` sets how numbers are grouped, such as `en-IN`.

## Rules for the content

- Names, companies, prices and patients are made up. Never put a real customer in a drawn screen.
- Sums must be right. The screens add up items and taxes themselves. `front-desk` and `insights` show the numbers you give them, so check those.
- The camera follows the pointer and the typing with `"camera": "auto"`. Desktop screens lose their sides in tall videos, so pick `9:16` only when one part of the screen tells the story.

## Hotel systems

| System | Use |
|---|---|
| Djubo | `booking-engine` for guests, `front-desk` or `rate-grid` for staff |
| STAAH | `rate-grid` for channels, `booking-engine` for guests |
| Simplotel, ASR, EaseRoom | `booking-engine` |

A hotel usually has three parts. Guests book in the booking engine. The channel manager keeps prices and rooms the same on every site. The front desk system knows who sleeps where.

## Which screen for which software

| Kind | `app` | Software | Show |
|---|---|---|---|
| Business Management and ERP | `records` | SAP, Oracle ERP, Microsoft Dynamics 365, Odoo, NetSuite, ERPNext, Sage, Zoho One, Infor | Stock, orders or ledgers |
|  | `classic-billing` | TallyPrime |  |
| CRM and Sales | `crm-board` | Salesforce, HubSpot, Zoho CRM, Pipedrive, Freshsales, Microsoft Dynamics CRM, SAP Sales Cloud, Monday Sales CRM, Copper, Close | Deals by stage |
| Booking and Reservation Systems | `booking-engine` | FareHarbor, Peek Pro, Calendly, SimplyBook.me, Mindbody, Fresha, Resy, OpenTable | Dates, choice, details, reference |
|  | `booking-engine` (classic look) | Amadeus, Sabre, Travelport |  |
|  | `front-desk` | Cloudbeds, Hotelogix, eZee Absolute, OYO OS |  |
| Billing, Invoicing and Accounting | `invoice` | QuickBooks, Xero, FreshBooks, Zoho Books, Sage Accounting, Wave, MYOB, Chargebee, Recurly, Stripe Billing, Razorpay | Draft, sent, paid |
|  | `classic-billing` | TallyPrime |  |
| HR and Payroll | `records` | Workday, SAP SuccessFactors, Darwinbox, Keka, greytHR, Zoho People, BambooHR, Rippling, ADP, Gusto, Deel, Paylocity | People, leave and pay |
| Inventory and Warehouse Management | `records` | Zoho Inventory, Cin7, Fishbowl, NetSuite WMS, SAP EWM, Manhattan Associates, Infor WMS, Unleashed, Odoo Inventory, Sortly | Items, places and stock |
| Point of Sale (POS) | `pos` | Shopify POS, Square POS, Toast POS, Lightspeed, Clover, Petpooja, Posist | Items, bill, payment |
|  | `pos` (classic look) | GoFrugal, RetailGraph |  |
|  | `classic-billing` | Marg ERP |  |
| E-commerce and Marketplace | `records` | Shopify, WooCommerce, Magento (Adobe Commerce), BigCommerce, Wix, Squarespace, Salesforce Commerce Cloud, VTEX, PrestaShop, OpenCart | Orders and products in the shop admin. For the shop itself use `browser` |
| Project and Task Management | `crm-board` | Jira, Asana, Trello, Monday.com, ClickUp, Basecamp, Linear | Rename the stages to To do, Doing and Done |
|  | `schedule` | Wrike, Smartsheet, Microsoft Project |  |
| Customer Support and Helpdesk | `helpdesk` | Zendesk, Freshdesk, Intercom, Zoho Desk, Salesforce Service Cloud, Help Scout, Jira Service Management, ServiceNow, Gorgias | Ticket, reply, solved |
| Marketing Automation | `automation` | Mailchimp, HubSpot Marketing Hub, Marketo, ActiveCampaign, Brevo, Klaviyo, Salesforce Marketing Cloud, Constant Contact, MoEngage, CleverTap | Sign-up, wait, message |
| Document and Workflow Management | `records` | SharePoint, Dropbox, Box, Notion, Confluence, M-Files, OpenText | Files, owners and dates |
|  | `browser` | DocuSign, Google Workspace, Microsoft 365 |  |
| Supply Chain and Procurement | `records` | SAP Ariba, Coupa, Oracle SCM, GEP SMART, Jaggaer, Procurify, Ivalua | Requests, orders and suppliers |
|  | `insights` | Blue Yonder, Kinaxis |  |
| Banking and Financial Systems | `records` | Temenos, Mambu, nCino | Accounts and entries. Use the classic look for branch systems |
|  | `records` (classic look) | Finacle, Oracle FLEXCUBE, FIS, Fiserv, T24, Flexcube |  |
| Healthcare and Hospital Management | `records` | Epic, Oracle Health, Cerner, eClinicalWorks, OpenMRS, Practo, MocDoc, Clinicea, KareXpert | Patients and visits. Made-up people only |
|  | `records` (classic look) | Meditech |  |
| Education and Learning Management | `records` | Moodle, Canvas LMS, Blackboard, Google Classroom, Brightspace, TalentLMS, Schoology, ERPNext Education, Fedena, Teachmint | Students, lessons and marks |
| Restaurant and Food Service Management | `pos` | Toast, Petpooja, Restroworks, Posist, UrbanPiper, Deliverect, TouchBistro, Lightspeed Restaurant, HungerRush | Tables, orders and payment |
| Real Estate and Property Management | `records` | Yardi, AppFolio, Buildium, MRI Software, RealPage, Propertyware, Zoho Creator, Entrata | Homes, tenants and rent |
|  | `front-desk` | Guesty |  |
| Manufacturing and Production | `schedule` | SAP Manufacturing, Siemens Opcenter, Plex MES, Epicor, Katana MRP, MRPeasy, Odoo Manufacturing, Fishbowl Manufacturing, Infor CloudSuite | Work orders on a time line |
| IT and Infrastructure Management | `insights` | SolarWinds, Datadog, Dynatrace, Splunk, Zabbix, Nagios | System health in numbers and charts |
|  | `helpdesk` | ServiceNow, ManageEngine, Jira Service Management, BMC Helix |  |
| Logistics and Fleet Management | `schedule` | Samsara, Fleetio, Motive, Verizon Connect, Locus, FarEye, Shipsy, FourKites, project44 | Trips on a time line. For a live map use `google-maps` |
| Legal and Compliance Management | `records` | Clio, MyCase, PracticePanther, iManage, Relativity, Thomson Reuters, LexisNexis, Ironclad, ContractPodAi | Cases, papers and dates |
| Business Intelligence and Analytics | `insights` | Power BI, Tableau, Looker, Qlik Sense, Metabase, Apache Superset, Sisense, Domo, ThoughtSpot | Figures, chart and filter |
| Communication and Collaboration | `slack-desktop` | Slack, Microsoft Teams, Discord, Mattermost, Workplace | Channels and messages |
|  | `browser` | Zoom, Google Meet, RingCentral, Webex |  |
| Low-Code and Business Process Automation | `automation` | Microsoft Power Apps, Appian, Mendix, OutSystems, Make, Zapier, n8n | Joined steps that run in order |
|  | `records` | Retool, Zoho Creator, Airtable |  |
| Identity and Access Management | `records` | Okta, Auth0, Keycloak, Microsoft Entra ID, Ping Identity, OneLogin, JumpCloud, CyberArk | People, access and status |
| Expense and Travel Management | `records` | SAP Concur, Expensify, Ramp, Brex, Navan, TravelPerk, Zoho Expense, Happay | Claims, amounts and approval |

Some names appear twice because they do two jobs. Trello, Slack and Discord also have their own look, so check the real app first.

### Short names

| Short name | Means | `app` |
|---|---|---|
| POS | Retail POS, Restaurant POS | `pos` |
| PMS | Property Management System | `front-desk` |
| LMS | Learning Management System | `records` |
| WMS | Warehouse Management System | `records` |
| TMS | Transportation Management System | `schedule` |
| DMS | Document Management System | `records` |
| CMS | Content Management System | `records` |
| BPM | Business Process Management | `automation` |
| MRP | Material Requirements Planning | `schedule` |
| MES | Manufacturing Execution System | `schedule` |
| EAM | Enterprise Asset Management | `records` |
| CMMS | Computerized Maintenance Management System | `helpdesk` |
| QMS | Quality Management System | `records` |
| RMS | Revenue Management System | `rate-grid` |
| GRC | Governance, Risk & Compliance | `records` |
| CPQ | Configure, Price, Quote | `invoice` |
| CDP | Customer Data Platform | `records` |
| DAM | Digital Asset Management | `records` |
| KMS | Knowledge Management System | `records` |
| EDI | Electronic Data Interchange | `automation` |
| ESB | Enterprise Service Bus | `automation` |

## Where this comes from

The working order was checked against public guides: [booking details](https://www.hotellinksolutions.com), [hotel systems](https://stayller.com/guides/what-is-a-hotel-pms), [front desk screens](https://www.cloudbeds.com/articles/pms-user-experience), [STAAH booking engine](https://www.staah.com/booking-engine) and [Djubo booking engine](https://www.djubo.com/blog/hotel-booking-engine-direct-reservations). The software names were sent as a list. The other products were not opened one by one, so the table says which kind of screen fits, not how each product looks.

All product names belong to their owners.
