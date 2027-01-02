# signant-poc

A proof-of-concept site for Signant Health, by Ray Serrano, Integrationals. It is not Signant Health's site.

The site shows a clinical trial dashboard and Sisu, the site's agent, both reading one governed semantic layer over the Clinical UDM. The trial data is public: two de-identified trials published to ImmPort.

Its documents live in Pilot, in the branch knowledge of Manager task 2307, Signant POC site.

To build: `python3 tools/fetch_pilot.py` copies the Pilot items the pages read, then `python3 tools/build.py --env dev --out DIR`. `tools/publish.sh --env dev|qa --dry-run` does both and lists the pages a publish would change, with the list's hash; `tools/publish.sh --env dev|qa --approve HASH` publishes, only when HASH is that list's hash, once the list is approved.

The Ask page comes in two forms. An environment with the three settings `signed_in/sisu`, `signed_in/issuer` and `signed_in/client` gets `tools/ask_signed_in.html`, where a person signs in at Okta. Every other environment gets `tools/ask.html`, with the access code. An environment that also has `signed_in/dashboard`, the address of the function in Integrationals/clinical-udm `cube/opener`, gets `tools/dashboard_signed_in.html` on its home page: the app in Cube, opened as the person who signs in. Every other environment has the Hex app there (WE-2500). `tools/sign_in.js` is what both pages do at Okta. `setup/site_settings.py` sets the four, `--set signed_in/dashboard=none` brings the Hex app back, and `--unset signed_in` takes all four away. To test: `python3 -m unittest discover tools/tests`; the tests of the pages with the sign-in, `tools/tests/test_ask_signed_in.py` and `test_dashboard_signed_in.py`, need Node's Playwright, whose folder `NODE_PATH` names.
