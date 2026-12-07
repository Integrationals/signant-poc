# signant-poc

A proof-of-concept site for Signant Health, by Ray Serrano, Integrationals. It is not Signant Health's site.

The site shows a clinical trial dashboard and Sisu, the site's agent, both reading one governed semantic layer over the Clinical UDM. The trial data is public: two de-identified trials published to ImmPort.

Its documents live in Pilot, in the branch knowledge of Manager task 2307, Signant POC site.

To build: `python3 tools/fetch_pilot.py` copies the Pilot items the pages read, then `python3 tools/build.py --env dev --out DIR`. `tools/publish.sh --env dev|qa` does both and publishes.
