# Backend setup

Run these commands from the `backend` directory using Python 3.11 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest
```

Copy `.env.example` to `.env` when configuring live providers. Environment variables override values in `.env`. Offline configuration tests need no API keys.

The initial provider settings are OpenAI for the LLM and Brave for search. The adapters are planned for P1-03 and P1-04. Confirm model access and search quota before running live integrations. Set the model ID and API keys in your local environment when those adapters are implemented.

Settings are defined in `app/config.py`. Limits default to five queries, eight successful pages, a 20-second request timeout and two million response bytes. Outputs default to the repository's `outputs` directory.
