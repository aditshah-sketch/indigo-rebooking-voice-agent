# IndiGo flight rebooking voice agent

Mesa School case study (mock API and mock data). Not affiliated with or endorsed by IndiGo.

An outbound Bolna voice agent, in English and Hindi, that verifies a passenger (PNR and last name),
explains a cancellation, offers new flights, then rebooks one or raises a refund.

- `agent/` prompts and settings
- `tools/` the four API tools (the API key is a placeholder)
- `scripts/deploy.py` creates or updates the agent, reading keys from a local `.env`
- `tests/eval_set.md` test cases and results
- `docs/index.html` pitch deck
