# ApiDocs (apps/api-docs)

Modelled on AppWorld's ApiDocs app: arXiv 2407.18901v1, API listings in the appendix. Its code is encrypted and was not opened. Names of tools, arguments and answer fields are the paper's; descriptions and code are ours, so there is no licence file.

- show_app_descriptions: name and description of each app.
- show_api_descriptions(app_name): name and description of each of its tools.
- show_api_doc(app_name, api_name): description, parameters (name, required, schema), and response_schema when the app has one.
- search_api_docs(query = "", page_index = 0, page_limit = 5, at most 20): best match first (a word counts more the fewer tools have it, and twice in a name); an empty query finds all; total counts all.

The documentation is read from apps/<app>/connector.json, with no change to benchmark/apps.py. Data: which apps, and what each is for:

```json
{"apps": [{"name": "enterprise", "description": "Rental cars: search, book and cancel"}, {"name": "google-drive", "description": "The user's files", "texts": {"user": "ann@example.com"}}]}
```

`texts` is what the case's data for that app has for each {{key}} in its connector.json. It must be there exactly when connector.json needs it. Name exactly the other apps of the case: the app cannot see which those are.
