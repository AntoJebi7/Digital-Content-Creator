# Digital Content Creator

<!-- numbers: written by scripts/build-gallery.py -->
<a href="GALLERY.md"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg"><img src="docs/numbers-light.svg" width="100%" alt="277 styles: 26 promo videos and edits, 51 camera moves, 12 screens and recordings, 40 app screens, 15 whatsapp messages, 15 business software, 10 presentations, 14 animated explainers, 12 logo designs and intros, 12 social sets, 30 posters, 40 holiday posters. 12 categories, 26 skills, 12 business types, 198 moving previews, 81 credited sources, 755 linked resources, 47 bundled fonts, 200 app guides"></picture></a>

**[See every style moving](GALLERY.md)**
<!-- end of numbers -->

**Say what you want to see. Claude directs, designs, animates, films in 3D, adds sound and checks the result.** You never need to know the name of an effect or a program.

**Just type it, in any language:**

> *use digital content creator skill and make a video for my shop*

That is a complete order. No command, no style name, no settings. "Make it like After Effects" works too: Claude knows [what people expect](skills/creative-director/references/program-looks.md) when they name a program. It says openly what it was really made with.

Give it a link, a screen recording, a few screenshots, raw footage or only an idea. *"Make this look fantastic, like those premium Instagram animations"* is a complete brief.

It starts white and clean by default. Ask for any other look, colour or size and you get that instead.

It grows one source at a time. Everything listed here works today.

## One studio, full strength

<table>
<tr>
<td width="50%"><img src="showcase/blender-film-live.webp" alt="Rain in a courtyard with columns, lamps and wet stone, made in Blender"><br><b>Real 3D from one sentence.</b> Rain, fog, wet stone and lamp light, built and rendered in Blender by script.</td>
<td width="50%"><img src="showcase/physics-parcels-live.webp" alt="Parcels fall and pile up"><br><b>Real weight.</b> Things fall, stack and stop, with a sound on every hit.</td>
</tr>
</table>

Each part does what it is best at. Claude decides which ones your film needs.

| Part | What it brings to your film | You need |
|---|---|---|
| **Claude** | The director. Understands plain words, reads a reference video, picks one of 40 style families, plans every shot, writes the code and reviews the result | Claude Code or another agent |
| **Browser, SVG, three.js** | Sharp type, app screens, charts, logos and camera moves, exact to the frame | Nothing extra |
| **Blender** | Real light, rooms, cloth, liquid, fire and falling things. Figures that walk on the ground, cars that roll on a road. Checks 150 kinds of faults, repairs what is safe, tunes the render to your computer with a measured before and after and goes on after a crash | Blender, free |
| **FFmpeg and Python** | Steady shots, slow motion, wide into tall with the face kept in view, green screen, matched colours, clean voices | Free |
| **ElevenLabs** | A natural voice and exact word times for captions | Your account, optional |
| **Higgsfield, Runway, Luma, InVideo** | Shots nobody could film: people, places, movement from a picture. Claude looks at what is connected, asks before it spends credits and logs every result | Your account, optional |

**How they work together.** "A ten second perfume advert": Claude plans three shots. Blender makes the bottle with the exact label. A connected video service makes the evening street behind it. ElevenLabs speaks the one line. FFmpeg joins, grades and mixes. Claude checks every picture and tells you which shots were made by AI. Without any account the same film is made with Blender, free music and words on screen.

Start here: [creative director](skills/creative-director/SKILL.md), [Blender film](skills/blender-film/SKILL.md), [connected services](skills/creative-director/references/connected.md), [what After Effects, Premiere Pro, Photoshop and Resolve do and how it is done here](skills/creative-director/references/software.md).

**Said openly:** none of those paid programs is run or needed. The guides for connected services come from their own pages and, for Higgsfield and ElevenLabs, from reading their live tool lists. We have not made a paid film with them for this page. Each guide says what was tested and what was not.

## Promo videos

Every preview below was made by this repo from its own sample apps. No After Effects and no paid editor.

<table>
<tr>
<td width="33%"><img src="showcase/promo-keynote-live.webp" alt="White Keynote promo"><br><b>White Keynote.</b> One object, one line, one number.</td>
<td width="33%"><img src="showcase/promo-laptop-live.webp" alt="White Laptop promo"><br><b>White Laptop.</b> Opens, then the camera goes in.</td>
<td width="33%"><img src="showcase/promo-sleek-live.webp" alt="Sleek UI Motion promo"><br><b>Sleek UI Motion.</b> One shape becomes everything, with no cuts.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/promo-flow-live.webp" alt="One Shape promo"><br><b>One Shape.</b> Typed words become the answer.</td>
<td width="33%"><img src="showcase/promo-board-live.webp" alt="White Board promo"><br><b>White Board.</b> The camera follows the work.</td>
<td width="33%"><img src="showcase/promo-chat-live.webp" alt="White Chat promo"><br><b>White Chat.</b> A conversation becomes a result.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/promo-angle-live.webp" alt="Tilted Screen promo"><br><b>Tilted Screen.</b> A real recording, turned in space.</td>
<td width="33%"><img src="showcase/promo-window-live.webp" alt="Clean Window promo"><br><b>Clean Window.</b> A real recording, step by step.</td>
<td width="33%"><img src="showcase/promo-dive-live.webp" alt="Through the Title promo"><br><b>Through the Title.</b> Into the app through the letters.</td>
</tr>
</table>

| You have | What happens | Guide |
|---|---|---|
| Only a link | Real logo, colours, fonts and words are collected, with Firecrawl or Apify or without them | [brand from link](skills/brand-from-link/SKILL.md) |
| A website or an app | Claude records it and takes sharp screenshots | [screen capture](skills/screen-capture/SKILL.md) |
| One screenshot | It is explained in one of eight designs, as a picture or a short clip | [screenshot styles](skills/screenshot-styles/SKILL.md) |
| One screenshot and no recording | The screen is rebuilt exactly, then tapped, typed in and filled with moving numbers | [screen rebuild](skills/screen-rebuild/SKILL.md) |
| Nothing but the name of an app | The app screen is drawn for you and moves like the real one: chats, posts, mail, maps, rides, music | [app screens](skills/app-screens/SKILL.md) |
| Recordings or screenshots | They become a promo with planned camera moves, words and sound | [promo video](skills/promo-video/SKILL.md) |

**Any size:** `16:9`, `9:16`, `1:1`, `4:5`, `21:9` or exact pixels such as `1200x628`. Each size gets its own layout.

**Where the ideas come from:** measured Apple films, Atlassian's published motion timings and more than 20 open skills, all [linked and credited](docs/promo-research.md).

## Guided demos

Show people how to use your app: where to click, what opens and what each part is for. The screens are living copies of the real ones, so the text stays sharp when the camera moves in.

<table>
<tr>
<td width="50%"><img src="showcase/guided-demo-live.webp" alt="Guided demo of a bicycle workshop app"><br><b>Guided Demo.</b> The pointer clicks, the next screen opens and a numbered caption says why.</td>
<td width="50%"><img src="showcase/guided-demo-lift-live.webp" alt="Numbers rising off a dashboard"><br><b>Raised Numbers.</b> The numbers that matter rise off the screen while the rest fades.</td>
</tr>
</table>

Works from a website, your own app or only screenshots. How it works: [guided demo](skills/guided-demo/SKILL.md).

## Film and drafts

<table>
<tr>
<td width="50%"><img src="showcase/film-drafts-live.webp" alt="A finished film with its rough drafts below"><br><b>Film and Drafts.</b> The finished film on top and its rough drafts below, in sync.</td>
<td width="50%"><img src="showcase/moving-storyboard-live.webp" alt="A plain black and white storyboard that moves"><br><b>Moving Storyboard.</b> Agree on the idea and the timing before anything is designed.</td>
</tr>
</table>

23 kinds of draft, any size, no account and no server. How it works: [film and drafts](skills/film-drafts/SKILL.md).

## Camera and motion moves

51 single shots, edits and scene changes to use alone or in a row. Give a screenshot or a line of text and pick a move.

<table>
<tr>
<td width="33%"><img src="showcase/move-crash-zoom-live.webp" alt="Crash Zoom move"><br><b>Crash Zoom.</b> The camera rushes at one number and stops on it.</td>
<td width="33%"><img src="showcase/move-exploded-live.webp" alt="Lifted Parts move"><br><b>Lifted Parts.</b> Parts of the screen rise off it like glass plates.</td>
<td width="33%"><img src="showcase/move-deal-live.webp" alt="Dealt Cards move"><br><b>Dealt Cards.</b> Cards are dealt onto the table one after another, faster and faster.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/move-dots-to-number-live.webp" alt="Dots to Number move"><br><b>Dots to Number.</b> A cloud of dots gathers into one large number.</td>
<td width="33%"><img src="showcase/move-field-by-field-live.webp" alt="Built Field by Field move"><br><b>Built Field by Field.</b> A card fills in by itself: picture, name, price, button.</td>
<td width="33%"><img src="showcase/move-hub-live.webp" alt="Hub and Lines move"><br><b>Hub and Lines.</b> Lines grow from your logo to everything it connects to.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/move-axis-break-live.webp" alt="Broken Scale move"><br><b>Broken Scale.</b> The last bar shoots past the top and the chart has to stretch.</td>
<td width="33%"><img src="showcase/move-tile-gather-live.webp" alt="Gathering Tiles move"><br><b>Gathering Tiles.</b> Small tiles fly in and lock together into the full screen.</td>
<td width="33%"><img src="showcase/move-group-photo-live.webp" alt="Group Photo move"><br><b>Group Photo.</b> Everything shown so far comes back and gathers around the logo.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/move-subject-flash-live.webp" alt="Subject Flash move"><br><b>Subject Flash.</b> Only the person or product turns white on the beat, then a negative picture carries the cut.</td>
<td width="33%"><img src="showcase/move-pixel-wipe-live.webp" alt="Pixel Wipe move"><br><b>Pixel Wipe.</b> Blocks in the brand colour eat one picture and leave the next.</td>
<td width="33%"><img src="showcase/move-orbit-screens-live.webp" alt="Screens in Orbit move"><br><b>Screens in Orbit.</b> Screens circle a person, passing in front of them and behind them.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/move-clip-tunnel-live.webp" alt="Clip Tunnel move"><br><b>Clip Tunnel.</b> Dozens of clips pour out of the middle and fly past the camera until one number is left.</td>
<td width="33%"><img src="showcase/move-light-beam-live.webp" alt="Light Beam move"><br><b>Light Beam.</b> Two plain shapes click together as a lamp and its beam finds the name.</td>
<td width="33%"><img src="showcase/move-pill-world-live.webp" alt="Pill World move"><br><b>Pill World.</b> The word in the pill grows until the pill is the next scene.</td>
</tr>
</table>

The other 33 are in the [gallery](GALLERY.md#camera-and-motion-moves). How it works: [shot moves](skills/shot-moves/SKILL.md). Saw an edit in a reel? [Edit recipes](skills/shot-moves/references/edit-recipes.md) name it and give its frame counts.

## Presentations

Real PowerPoint files you can edit: titles, tables, charts and notes, with the fonts packed inside. Give notes, screenshots or a link.

<table>
<tr>
<td width="33%"><img src="showcase/deck-clear-live.webp" alt="Clear White slides"><br><b>Clear White.</b> For product tours.</td>
<td width="33%"><img src="showcase/deck-alternate-live.webp" alt="Light and Dark slides"><br><b>Light and Dark.</b> For long feature tours.</td>
<td width="33%"><img src="showcase/deck-night-live.webp" alt="Night Stage slides"><br><b>Night Stage.</b> For launches and talks.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/deck-report-live.webp" alt="Board Report slides"><br><b>Board Report.</b> For quarterly reviews.</td>
<td width="33%"><img src="showcase/deck-swiss-live.webp" alt="Swiss Column slides"><br><b>Swiss Column.</b> For plans and proposals.</td>
<td width="33%"><img src="showcase/deck-block-live.webp" alt="Colour Band slides"><br><b>Colour Band.</b> For pitches.</td>
</tr>
</table>

Four more looks are in the [gallery](GALLERY.md#presentations). How it works: [slide deck](skills/slide-deck/SKILL.md).

## Screenshots, presented

A plain screenshot makes people search for the point. These show it to them.

<table>
<tr>
<td width="33%"><img src="showcase/shot-lift-live.webp" alt="Raised Parts"><br><b>Raised Parts.</b> Each part rises and gets a name.</td>
<td width="33%"><img src="showcase/shot-lens-live.webp" alt="Magnifier"><br><b>Magnifier.</b> Small details made clear.</td>
<td width="33%"><img src="showcase/shot-tour-live.webp" alt="Spotlight Tour"><br><b>Spotlight Tour.</b> One part, one sentence, then the next.</td>
</tr>
</table>

Five more are in the [gallery](GALLERY.md#screenshots-presented).

## Popular apps, drawn for you

No screenshots? Name the app. The screen is drawn from how the app looks today and follows its rules, such as ticks that turn blue only after a message is read.

<table>
<tr>
<td width="33%"><img src="showcase/app-whatsapp-live.webp" alt="WhatsApp"><br><b>WhatsApp.</b> Typing, ticks and replies.</td>
<td width="33%"><img src="showcase/app-instagram-live.webp" alt="Instagram"><br><b>Instagram.</b> Double tap and the heart.</td>
<td width="33%"><img src="showcase/app-chatgpt-live.webp" alt="ChatGPT"><br><b>ChatGPT.</b> The answer writes itself.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/app-google-maps-live.webp" alt="Google Maps"><br><b>Google Maps.</b> The map turns with the drive.</td>
<td width="33%"><img src="showcase/app-uber-live.webp" alt="Uber"><br><b>Uber.</b> Price first, then the ride.</td>
<td width="33%"><img src="showcase/app-spotify-live.webp" alt="Spotify"><br><b>Spotify.</b> The song turns green.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/app-tiktok-live.webp" alt="TikTok"><br><b>TikTok.</b> A heart, then a swipe.</td>
<td width="33%"><img src="showcase/app-youtube-live.webp" alt="YouTube"><br><b>YouTube.</b> Like and subscribe.</td>
<td width="33%"><img src="showcase/app-google-calendar-live.webp" alt="Google Calendar"><br><b>Google Calendar.</b> Pick a time and save.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/app-browser-live.webp" alt="Any website"><br><b>Any website.</b> Typed, loaded and scrolled.</td>
<td width="33%"><img src="showcase/app-airbnb-live.webp" alt="Airbnb"><br><b>Airbnb.</b> A place is saved.</td>
<td width="33%"><img src="showcase/app-slack-desktop-live.webp" alt="Slack on a computer"><br><b>Slack on a computer.</b> A team at work.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/app-netflix-live.webp" alt="Netflix"><br><b>Netflix.</b> Saved to My List.</td>
<td width="33%"><img src="showcase/app-facebook-live.webp" alt="Facebook"><br><b>Facebook.</b> Hold for a reaction.</td>
<td width="33%"><img src="showcase/app-amazon-shopping-live.webp" alt="Amazon"><br><b>Amazon.</b> Added to the cart.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/app-booking-com-live.webp" alt="Booking.com"><br><b>Booking.com.</b> Search, compare, save.</td>
<td width="33%"><img src="showcase/app-trello-live.webp" alt="Trello"><br><b>Trello.</b> A card moves to Done.</td>
<td width="33%"><img src="showcase/app-discord-live.webp" alt="Discord"><br><b>Discord.</b> Friends type and react.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/app-whatsapp-web-live.webp" alt="WhatsApp on a computer"><br><b>WhatsApp on a computer.</b> Typed, sent and read.</td>
<td width="33%"><img src="showcase/app-gmail-web-live.webp" alt="Gmail on a computer"><br><b>Gmail on a computer.</b> Open, reply, send.</td>
<td width="33%"><img src="showcase/app-reddit-live.webp" alt="Reddit"><br><b>Reddit.</b> A vote and an answer.</td>
</tr>
</table>

Telegram, Instagram messages, Messenger, Gmail, LinkedIn, X, Slack, Microsoft Teams, Threads, Notion, Uber Eats, DoorDash, PayPal, Apple Music, Snapchat and Pinterest are in the [gallery](GALLERY.md#popular-app-screens). Written guides for 200 apps help with the rest. Screens use made-up names. Each app belongs to its owner.

### Android, tablet, Windows, Mac and web

The same story on the screen your customers use. Frames, bars, arrows and keyboards change with the system.

<table>
<tr>
<td width="33%"><img src="showcase/screen-android-live.webp" alt="Android"><br><b>Android.</b> Its own bars and keyboard.</td>
<td width="33%"><img src="showcase/screen-windows-live.webp" alt="Windows"><br><b>Windows.</b> Buttons on the right.</td>
<td width="33%"><img src="showcase/screen-tablet-live.webp" alt="Tablet"><br><b>Tablet.</b> Your own tablet picture.</td>
</tr>
</table>

### One screenshot becomes a moving screen

No recording needed. Share a screenshot of your product. The screen is rebuilt to the pixel and checked against your picture, then it is tapped, typed in and filled with its own numbers. See the [guide](skills/screen-rebuild/SKILL.md).

<table>
<tr>
<td width="50%"><img src="showcase/screen-rebuild-booking-live.webp" alt="A rebuilt booking page"><br><b>Taps and typing.</b> Pick a day, a time and a name.</td>
<td width="50%"><img src="showcase/screen-rebuild-dashboard-live.webp" alt="A rebuilt dashboard"><br><b>Numbers and charts.</b> Every value ends where your screenshot has it.</td>
</tr>
</table>

### A camera for any screen

Give a recording or a few screenshots. The camera moves in while someone types, follows each tap, turns the screen to an angle and pulls back at the end. It works for phones, dashboards and websites in any size. See the [camera guide](skills/app-screens/references/camera.md).

<table>
<tr>
<td width="33%"><img src="showcase/cam-recording-live.webp" alt="Recording, closer"><br><b>Recording, closer.</b> Close-ups on taps and typing.</td>
<td width="33%"><img src="showcase/cam-screenshots-live.webp" alt="Screenshots to film"><br><b>Screenshots to film.</b> Three pictures, one demo.</td>
<td width="33%"><img src="showcase/cam-angles-live.webp" alt="Angled camera"><br><b>Angled camera.</b> Left, right, then flat.</td>
</tr>
</table>

### WhatsApp for a business

Every kind of WhatsApp business message: templates, buttons, lists, carousels, offers, codes, orders and Flows. The camera moves in while someone types and follows each tap. A message that WhatsApp would refuse is refused here too.

<table>
<tr>
<td width="33%"><img src="showcase/wa-flow-booking-live.webp" alt="Booking Flow"><br><b>Booking Flow.</b> A form inside the chat.</td>
<td width="33%"><img src="showcase/wa-carousel-live.webp" alt="Card carousel"><br><b>Card carousel.</b> Swipe and choose.</td>
<td width="33%"><img src="showcase/wa-limited-offer-live.webp" alt="Limited-time offer"><br><b>Limited-time offer.</b> A live countdown.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/wa-products-live.webp" alt="Products"><br><b>Products.</b> From chat to order.</td>
<td width="33%"><img src="showcase/wa-list-live.webp" alt="List menu"><br><b>List menu.</b> Pick a time.</td>
<td width="33%"><img src="showcase/wa-utility-live.webp" alt="Updates"><br><b>Updates.</b> A booking with a PDF.</td>
</tr>
</table>

All 15 types are in the [gallery](GALLERY.md) and the [guide](skills/app-screens/references/whatsapp-business.md).

### Business software, old and modern

Hotel systems, sales, billing, support, stock and reports. Most screens have two looks: modern and the older program window that many businesses still use. The [guide](skills/app-screens/references/business-software.md) says which screen fits 286 well-known products and short names.

<table>
<tr>
<td width="33%"><img src="showcase/biz-booking-engine-live.webp" alt="Booking engine"><br><b>Booking engine.</b> Dates to a booked room.</td>
<td width="33%"><img src="showcase/biz-front-desk-live.webp" alt="Hotel front desk"><br><b>Hotel front desk.</b> Move a guest, check in.</td>
<td width="33%"><img src="showcase/biz-rate-grid-live.webp" alt="Rates and channels"><br><b>Rates and channels.</b> One change, every site.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/biz-crm-board-live.webp" alt="Sales board"><br><b>Sales board.</b> A deal moves to Won.</td>
<td width="33%"><img src="showcase/biz-classic-billing-live.webp" alt="Old style billing"><br><b>Old style billing.</b> All keyboard, no mouse.</td>
<td width="33%"><img src="showcase/biz-invoice-live.webp" alt="Modern invoice"><br><b>Modern invoice.</b> Sent, then paid.</td>
</tr>
<tr>
<td width="33%"><img src="showcase/biz-pos-live.webp" alt="Point of sale"><br><b>Point of sale.</b> Tap, pay, receipt.</td>
<td width="33%"><img src="showcase/biz-stock-records-classic-live.webp" alt="Old stock system"><br><b>Old stock system.</b> Grey panels and menus.</td>
<td width="33%"><img src="showcase/biz-insights-live.webp" alt="Reports"><br><b>Reports.</b> One filter, new numbers.</td>
</tr>
</table>

## What else it can do

**[Open the full gallery](GALLERY.md)** for all styles, each with a moving preview or picture, its prompt and credit.

<table>
<tr>
<td width="33%"><img src="showcase/cosmo-pop-live.webp" alt="Cosmo Pop explainer"><br><b>Cosmo Pop.</b> Cartoon space explainer.</td>
<td width="33%"><img src="showcase/sketchbook-bloom-live.webp" alt="Sketchbook Bloom explainer"><br><b>Sketchbook Bloom.</b> Watercolour explainer.</td>
<td width="33%"><img src="showcase/lantern-shadows-live.webp" alt="Lantern Shadows explainer"><br><b>Lantern Shadows.</b> Shadow-puppet explainer.</td>
</tr>
<tr>
<td><img src="showcase/brightline-live.webp" alt="Brightline promo"><br><b>Brightline.</b> Clean promo with data cards.</td>
<td><img src="showcase/close-up-live.webp" alt="Close-Up logo intro"><br><b>Close-Up.</b> Logo intro that pulls back from inside the mark.</td>
<td><img src="showcase/panel-cut-live.webp" alt="Panel Cut logo intro"><br><b>Panel Cut.</b> Logo intro in flat brand colours.</td>
</tr>
<tr>
<td align="center"><img src="showcase/cut-paper-live.webp" width="60%" alt="Cut Paper explainer"><br><b>Cut Paper.</b> Torn-paper story.</td>
<td align="center"><img src="showcase/riso-print-live.webp" width="60%" alt="Riso Print explainer"><br><b>Riso Print.</b> Three-ink print look.</td>
<td align="center"><img src="showcase/math-board-live.webp" width="60%" alt="Math Board explainer"><br><b>Math Board.</b> Formulas that move.</td>
</tr>
<tr>
<td align="center"><img src="showcase/editorial-hero-photo-1.jpg" width="60%" alt="Croissant poster"><br><b>Editorial Hero Photo.</b> One of 30 poster styles.</td>
<td align="center"><img src="showcase/quiet-window-luxury-1.jpg" width="60%" alt="Perfume poster"><br><b>Quiet Window Light.</b> Calm poster for hotels, spas and beauty.</td>
<td align="center"><img src="showcase/kinetic-action-type-1.jpg" width="60%" alt="Dance event poster"><br><b>Action Type.</b> Poster for sport, music and fashion.</td>
</tr>
<tr>
<td align="center"><img src="showcase/set-restaurant-live.webp" width="60%" alt="Seafood restaurant carousel being swiped"><br><b>Restaurant set.</b> A picture that runs across the slides.</td>
<td align="center"><img src="showcase/set-hotel-live.webp" width="60%" alt="Hotel carousel being swiped"><br><b>Hotel set.</b> One of 12 business types.</td>
<td align="center"><img src="showcase/set-event-live.webp" width="60%" alt="Record night carousel being swiped"><br><b>Event set.</b> Loud type for one night.</td>
</tr>
<tr>
<td colspan="3"><img src="showcase/set-real-estate-1.jpg" alt="Thumbnail, post and poster for a made-up estate agent"><br><b>Matching set.</b> Thumbnail, post and poster from one brief.</td>
</tr>
<tr>
<td colspan="3"><img src="showcase/logo-identity-2.jpg" alt="Logo shown on packaging, a sign, an app icon, a website, a shirt and cards"><br><b>Full Logo Identity.</b> From three ideas to a logo shown in use.</td>
</tr>
<tr>
<td colspan="3"><img src="showcase/footage-edit-live.webp" alt="A baker talking to camera with captions"><br><b>Clean Footage Cut.</b> Pauses and slips removed, captions on the exact word.</td>
</tr>
<tr>
<td colspan="3"><img src="showcase/brand-system-2.jpg" alt="Brand guidelines pages for a made-up bakery"><br><b>Full Brand System.</b> Logo, fonts and colours built together, with a guidelines PDF.</td>
</tr>
<tr>
<td colspan="3"><img src="showcase/anti-slop-1.jpg" alt="The same bakery advert before and after the anti-slop guide"><br><b>Anti-Slop Check.</b> The same advert before and after.</td>
</tr>
</table>

| You want | Styles | Guide |
|---|---|---|
| Product promo from recordings, screenshots or a link | White Keynote, White Tiles, White Board, White Chat, One Shape, White Laptop, Clean Window, Tilted Screen, Big Words, Through the Title | [promo video](skills/promo-video/SKILL.md) |
| A guided demo of an app or dashboard | Guided Demo, Raised Numbers | [guided demo](skills/guided-demo/SKILL.md) |
| A making-of, a breakdown or a storyboard that moves | Film and Drafts, Moving Storyboard | [film and drafts](skills/film-drafts/SKILL.md) |
| Animated explainer | Cosmo Pop, Sketchbook Bloom, Lantern Shadows, Halftone Collage, Pen Plot, Red Type, Signal HUD | [explainer](skills/video-studio/references/explainer.md) |
| Short explainer or story, tall or wide | Cut Paper, Ink Crosshatch, Riso Print, Pencil Sketchbook, Math Board, Pixel Game, Isometric Line | [animate](skills/animate/SKILL.md) |
| Promo with footage, voice and captions | Brightline | [promo video](skills/video-studio/references/promo-video.md) |
| Logo intro with sound | Close-Up, Panel Cut, Draftline, Pop Burst | [logo intro](skills/video-studio/references/logo-intro.md) |
| A screenshot, explained | Spotlight Tour, Magnifier, Raised Parts, Big Detail, Drawing Sheet, Colour Blocks, Card Stack, Before and After | [screenshot styles](skills/screenshot-styles/SKILL.md) |
| One strong shot or scene change | Crash Zoom, Pointer Tour, Lifted Parts, Dealt Cards, Broken Scale, Circle Opening and 27 more | [shot moves](skills/shot-moves/SKILL.md) |
| Things that fall, stack, topple or swing with real weight | Letters Find Their Place, Domino Row, Parcels Pile Up, Swinging Sign | [physics scenes](skills/physics-scenes/SKILL.md) |
| "Make it beautiful", "make it premium", "like this reel" | 40 style families, plain words into decisions, a reference reader, 16 tested editing moves | [creative director](skills/creative-director/SKILL.md) |
| "A zombie walks down the road", "a car drives to a house in the forest" | Free models with licence proof, feet that stand on slopes and stairs, a road that reaches the door, a check from six sides | [characters](skills/blender-film/references/characters.md), [scene logic](skills/blender-film/references/scene-logic.md) |
| "A cinematic rainy street", "a realistic product film": say what, the skill decides how | Plan, tested Blender blocks, scene check, render that goes on after a stop | [Blender film](skills/blender-film/SKILL.md) |
| A 3D scene that looks filmed, made in code | Night lamp on a wet floor, Softbox studio, plus a kit of light, air and surface effects and a Blender scene in eight steps | [cinematic 3D](skills/cinematic-3d/SKILL.md) |
| A presentation | Clear White, Light and Dark, Night Stage, Swiss Column, Magazine Serif, Colour Band, Soft Tint, Board Report, Big Words, Technical Sheet | [slide deck](skills/slide-deck/SKILL.md) |
| A popular app on screen | WhatsApp, Instagram, Instagram messages, Telegram, Messenger, Gmail, ChatGPT, Google Maps, Uber, Spotify, LinkedIn, X, Slack, TikTok, YouTube, Microsoft Teams, Airbnb, Google Calendar, Threads, Netflix, Notion, Trello, Uber Eats, DoorDash, Facebook, Amazon, Booking.com, PayPal, Discord, Apple Music, Snapchat, Pinterest, Reddit, any website in a browser. iPhone, Android, tablet, Windows or Mac | [app screens](skills/app-screens/SKILL.md) |
| Logo ideas | Fineline, Solid Geometry, Letter Mark, Crest, Pure Type, Hidden Shape | [logo concepts](skills/video-studio/references/logo-concepts.md) |
| A full logo identity, tested and shown in use | Full Logo Identity | [logo design](skills/logo-design/SKILL.md) |
| Logo, fonts and colours as one brand | Full Brand System | [brand identity](skills/brand-identity/SKILL.md) |
| Real footage cut clean with captions | Clean Footage Cut | [video use](skills/video-use/SKILL.md) |
| Posters and flyers | 30 styles, from Editorial Hero Photo to Torn Horizons, plus 40 for holidays | [poster generator](skills/poster-generator/SKILL.md) |
| Thumbnail, post, poster and carousel that match | 12 business types: restaurant, cafe, hotel, real estate, gym, salon, clinic, shop, school, event, garage, software | [social design](skills/social-design/SKILL.md) |
| Sound effects, music, footage and other free assets | A search over more than 8,000 real effects and 1,700 finished songs without an account, 36 built-in sounds, a mixer, a cutter for one long voice recording and a tool that makes songs longer | [sound and assets](skills/sound-and-assets/SKILL.md) |
| A film that is clear, well paced and ready to post | 32 hooks, 27 editing styles, captions, 35 transitions, 99 motion graphics effects, checks and a gate | [film craft](skills/film-craft/SKILL.md) |
| Work that does not look AI-made | Anti-Slop Check | [anti-slop](skills/anti-slop/SKILL.md) |

**Need something else?** [Video tools](docs/video-tools.md) lists 14 checked repos by job, with links and licences. [Test films](docs/test-films.md) shows what came out of five plain wishes, with the limits.

### Sound and free assets

Search more than 8,000 recorded effects and 1,700 finished songs by mood, genre and tempo. No account, no key. Only the sound you pick is downloaded, checked for faults and written to a licence record. No effect needs a credit and songs that do come with the exact line to show.

There are also 36 built-in sounds, a guide for which sound fits which motion and a list of safe places for footage, icons and voices.

### Understood the first time

Before a film is built, [film craft](skills/film-craft/SKILL.md) gives every shot a purpose, writes and compares hooks, plans the time to read and look and picks one of 27 editing styles. Afterwards it looks for stray frames, flashes and silence. A gate keeps the film back until facts, rights and AI labels are settled. It works for any length, any shape and any AI agent.

<img src="showcase/sound-library.jpg" width="100%" alt="The 36 built-in sounds drawn as waves: effects, places and music">

## Built with

<table>
<tr>
<td align="center" width="25%"><a href="https://claude.com/product/claude-code"><img src="docs/logos/claude.svg" height="40" alt="Claude logo"></a><br><b>Claude</b><br>Plans the work and runs every skill</td>
<td align="center" width="25%"><a href="https://www.python.org"><img src="docs/logos/python.svg" height="40" alt="Python logo"></a><br><b>Python</b><br>Logo, colour, sound and check scripts</td>
<td align="center" width="25%"><a href="https://nodejs.org"><img src="docs/logos/nodejs.svg" height="40" alt="Node.js logo"></a><br><b>Node.js</b><br>Runs the renderers</td>
<td align="center" width="25%"><a href="https://ffmpeg.org"><img src="docs/logos/ffmpeg.svg" height="40" alt="FFmpeg logo"></a><br><b>FFmpeg</b><br>Cuts, joins, mixes and exports video</td>
</tr>
<tr>
<td align="center" width="25%"><a href="https://playwright.dev"><img src="docs/logos/playwright.svg" height="40" alt="Playwright logo"></a><br><b>Playwright</b><br>Drives the browser, frame by frame</td>
<td align="center" width="25%"><a href="https://www.google.com/chrome/"><img src="docs/logos/chrome.svg" height="40" alt="Google Chrome logo"></a><br><b>Google Chrome</b><br>Draws every scene</td>
<td align="center" width="25%"><a href="https://developer.mozilla.org/docs/Web/HTML"><img src="docs/logos/html5.svg" height="40" alt="HTML logo"></a><br><b>HTML</b><br>Scenes, posters and carousels</td>
<td align="center" width="25%"><a href="https://developer.mozilla.org/docs/Web/CSS"><img src="docs/logos/css.svg" height="40" alt="CSS logo"></a><br><b>CSS</b><br>Layout and type</td>
</tr>
<tr>
<td align="center" width="25%"><a href="https://developer.mozilla.org/docs/Web/JavaScript"><img src="docs/logos/javascript.svg" height="40" alt="JavaScript logo"></a><br><b>JavaScript</b><br>Motion, timed to the frame</td>
<td align="center" width="25%"><a href="https://numpy.org"><img src="docs/logos/numpy.svg" height="40" alt="NumPy logo"></a><br><b>NumPy</b><br>Makes sound effects and music</td>
<td align="center" width="25%"><a href="https://python-pillow.github.io"><img src="docs/logos/pillow.png" height="40" alt="Pillow logo"></a><br><b>Pillow</b><br>Picture checks and previews</td>
<td align="center" width="25%"><a href="https://fonts.google.com"><img src="docs/logos/googlefonts.svg" height="40" alt="Google Fonts logo"></a><br><b>Google Fonts</b><br>Every bundled font</td>
</tr>
<tr>
<td align="center" width="25%"><a href="https://www.blender.org"><img src="docs/logos/blender.svg" height="40" alt="Blender logo"></a><br><b>Blender</b><br>Real 3D films, only when a film needs them</td>
<td align="center" width="25%"><a href="https://threejs.org"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/logos/threedotjs-white.svg"><img src="docs/logos/threedotjs.svg" height="40" alt="three.js logo"></picture></a><br><b>three.js</b><br>Quick 3D in the browser</td>
<td align="center" width="25%"><a href="https://opencv.org"><img src="docs/logos/opencv.svg" height="40" alt="OpenCV logo"></a><br><b>OpenCV</b><br>Follows faces and movement in footage</td>
<td></td>
</tr>
</table>

It also uses [Skia](https://skia.org) through skia-python to draw logo intros, [fontTools](https://github.com/fonttools/fonttools) and [HarfBuzz](https://harfbuzz.github.io) to shape type.

**Optional.** Everything works without these:

<table>
<tr>
<td align="center" width="25%"><a href="https://elevenlabs.io"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/logos/elevenlabs-white.svg"><img src="docs/logos/elevenlabs.svg" height="40" alt="ElevenLabs logo"></picture></a><br><b>ElevenLabs</b><br>Best voice-over and word timing, when you have credits</td>
<td align="center" width="25%"><a href="https://www.manim.community"><img src="docs/logos/manim.png" height="40" alt="Manim logo"></a><br><b>Manim</b><br>Maths and diagram animation</td>
<td align="center" width="25%"><a href="https://www.firecrawl.dev"><img src="docs/logos/firecrawl.png" height="40" alt="Firecrawl logo"></a><br><b>Firecrawl</b><br>Reads a brand from a website, when connected</td>
<td align="center" width="25%"><a href="https://apify.com"><img src="docs/logos/apify.svg" height="40" alt="Apify logo"></a><br><b>Apify</b><br>Reads social pages and large sites, when connected</td>
</tr>
<tr>
<td colspan="4" align="center"><a href="https://higgsfield.ai/mcp"><b>Higgsfield</b></a>, <a href="https://runwayml.com/mcp"><b>Runway</b></a>, <a href="https://lumalabs.ai/mcp"><b>Luma</b></a> and <a href="https://invideo.io/mcp/"><b>InVideo</b></a><br>AI pictures and video or a remote timeline, when connected with your own account</td>
</tr>
</table>

Names and logos belong to their owners. They are shown only to say what this repo runs on.

## Install

| Where | How |
|---|---|
| **Claude Code**, in the terminal or the Code part of the desktop app | The two commands below |
| **Claude in the browser or the desktop app** | Run `python scripts/build-zip.py`, then add the zip in Claude under Customize, Plugins, Add, Upload plugin |
| **Codex, Cursor, Copilot, Gemini, Windsurf or another agent** | Clone this repo, open your project and say: *"Read AGENTS.md in [folder] and follow it."* |

```text
/plugin marketplace add AntoJebi7/Digital-Content-Creator
/plugin install digital-content-creator@digital-content-creator
```

To update later, in a terminal: `claude plugin marketplace update digital-content-creator`, then `claude plugin update digital-content-creator@digital-content-creator`.

The terminal is best for long videos and screen recording. The browser version cannot reach your computer and has shorter time limits, so use it for short films, posters and logos. Tested so far: Claude Code on Windows 11.

Then just ask, in your own words. Type *"use digital content creator skill"* and say what you want. Saying only what you want is enough too: *"Turn this logo into a 6 second intro with sound."* Someone who likes commands can type `/digital-content-creator:digital-content-creator`.

**It needs:** Python 3.10 or newer, Node.js, FFmpeg and Chrome or Chromium. The skill checks for its Python and Node packages and installs what is missing. Video Studio is tested on Windows 11 and Ubuntu 24.04. The other skills are tested on Windows 11 so far.

## Made for your business

Every video starts from the client's own colours, fonts and words. No curvy fonts, no filler text and nothing that looks AI-made. The rules are in [brand and type](docs/brand-and-type.md).

## Sources and credits

Every idea keeps its source. [sources/index.json](sources/index.json) lists each one with everything found in it. The [gallery](GALLERY.md) credits the source under every style.

Bundled fonts are Google Fonts under the SIL Open Font License, with each licence beside its font.

## Rule for this repo

It is public: method, scripts and sample pictures only. No client names, logins or client footage. Nobody else's files unless their licence allows it.
