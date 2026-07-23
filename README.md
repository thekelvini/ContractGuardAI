# ContractGuard AI 

Visit using the link: https://mycontractguardai.streamlit.app


ContractGuard AI reviews commercial contracts and provides a contract-specific chatbot after analysis.

## Features

- PDF, DOCX, and TXT upload
- Contract text pasting
- Executive summary
- High, medium, and low-risk classifications
- Contract score
- Priority issues
- Plain-English clause explanations
- Business-impact explanations
- Negotiation suggestions
- JSON download
- Follow-up chatbot
- Chat history
- Suggested questions
- Automatic chat reset when the contract changes
- Dark professional interface

## Open in VS Code

Extract the ZIP file.

Open the `ContractGuardAI` folder in VS Code.

## Create the virtual environment

PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Command Prompt:

```cmd
python -m venv venv
venv\Scripts\activate
```

## Install packages

```bash
pip install -r requirements.txt
```

## Create the environment file

Create a file named `.env` beside `app.py`.

Add:

```env
GROQ_API_KEY=your_new_groq_api_key
```

Do not place `.env` inside the `venv` folder.

## Run the project

```bash
streamlit run app.py
```

The browser should open automatically.

The local address is usually:

```text
http://localhost:8501
```

## Test the analysis

Upload or paste a contract.

Select `Analyze Contract`.

## Test the chatbot

After analysis, ask:

- What are the payment terms?
- Does this agreement renew automatically?
- How can either party terminate?
- What should I negotiate first?
- Which clause creates the greatest risk?
- What information is missing?

## Deploy with Streamlit Community Cloud

Upload these files to GitHub:

- `app.py`
- `analyzer.py`
- `requirements.txt`
- `README.md`
- `.gitignore`
- `.streamlit/config.toml`

Do not upload:

- `.env`
- `venv`
- `.venv`
- API keys

In Streamlit Community Cloud, add:

```toml
GROQ_API_KEY = "your_new_groq_api_key"
```

Set the main file path to:

```text
app.py
```

## Security

Revoke any Groq key that appeared in a screenshot.

Use a new key for this project.
