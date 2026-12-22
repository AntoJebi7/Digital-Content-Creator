# Real estate agency promo (the Brightline reference)

A generic sample: placeholder brand ("BRAND NAME Realty"), placeholder phone (555 range) and web (example.com), sample figures labelled on screen.

**Voice:** ElevenLabs, "Alan - Deep & Smooth Commercial Narrator" (voice_id MnXpgT0t34GbXS2z7PH2), model eleven_v4, take 1 of 2. `voiceover.mp3` is that take; `words.json` holds its word timings.

**Script as sent to the TTS model:**

[warmly] The right home changes everything. [pause] Since 2008, we've helped families find theirs. [pause] 24 local agents who know every street. [pause] More than 1,000 homes sold in five years and growing every year. [pause] Our listings sell in 18 days. The market takes 41. [pause] That's $612 million in sales, at over 99% of asking price. [pause] Every home, handled with the same care. [pause] Thinking of selling? Book your free home valuation today.

**Scenes:** hook, brand, lowerThird (team), statChart (homes sold), compare (days on market), heroStat ($612M and 99.2%), cards (recently sold), cta.

**Media:** `photos/` are fictional AI-generated stand-ins (fallbacks for every slot). `clips.json` lists the Mixkit clips (free licence) that `prep_clips.py` downloads and conforms; stock people are models, so a real agency swaps in its own team and client footage.
