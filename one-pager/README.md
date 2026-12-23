# IndiGo flight rebooking voice agent: one pager

Adit Shah, Section B. Mesa School case study with a mock API. Not affiliated with IndiGo.

**What it does:** calls a passenger whose flight is cancelled, verifies PNR and last name, offers new flights, then rebooks one or refunds, only after a clear yes. English and Hindi. Transfers to a human.

**Stack:** Bolna, Deepgram Nova-3, GPT-4.1 mini, Sarvam Bulbul v3 (fallbacks configured).

**Status:** text chat tests run (see test log). Voice and phone tests not yet logged.

**In this folder**
- [Prompt (English)](prompt.en.md) and [Prompt (Hindi)](prompt.hi.md)
- [Tool JSON](tools/) (API key replaced by a placeholder; transfer uses Bolna's built-in tool)
- [Test log](test_log.md)

[Pitch deck and web call](https://aditshah-sketch.github.io/indigo-rebooking-voice-agent/)
