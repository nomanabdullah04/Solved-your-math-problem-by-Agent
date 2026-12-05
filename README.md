# Math Solver and Data Search Assistant

A Streamlit chat app for math problems, logic and reasoning questions, and factual lookups through Wikipedia. It uses Groq's `openai/gpt-oss-120b` model and supports Bangla and English responses.

## Features

- Chat in Bangla or English, with automatic language selection based on the question or a language choice in the sidebar.
- Solve arithmetic expressions with a calculator tool.
- Work through multi-step math, logic, and reasoning questions with a point-wise explanation.
- Search Wikipedia for factual information. Bangla queries try Bangla Wikipedia first, then fall back to English.
- Keep the current conversation in Streamlit session state while the app is open.
- Use a dark custom theme and a Nexus Lab footer.

## Requirements

- Python 3.10 or newer
- A Groq API key
- Internet access for Groq and Wikipedia searches

## Setup

Create and activate a virtual environment from the project directory.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS or Linux**

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the app dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install streamlit
python -m pip install -r requirement.txt
```

`streamlit` is installed separately because it is imported by the app but is not currently listed in `requirement.txt`.

## Configure the Groq API key

Create a key in the [GroqCloud Console](https://console.groq.com/keys). Start the app and enter the key in the **Groq API Key** password field in the sidebar. The app requires this field to be filled in before it displays the chat.

Although `main.py` calls `load_dotenv()`, it does not read `GROQ_API_KEY` from the environment; the key is currently taken from the sidebar. Keep the key private and do not commit it.

## Run

```bash
streamlit run main.py
```

Choose **Auto (Match Question)**, **Bangla**, or **English** in the sidebar, then ask a question in the chat box. In automatic mode, questions containing Bangla characters receive a Bangla response; other questions receive an English response.

## Project files

```text
main.py             Streamlit chat UI, Groq model, calculator, reasoning, and Wikipedia tools
style.py            Custom theme and footer used by the app
footer.py           Separate footer component; main.py uses the footer from style.py
sqlite.py           Standalone SQLite student-table demo; not used by the chat app
requirement.txt     Python package list
.streamlit/config.toml  Streamlit theme and server configuration
```

`sqlite.py` creates `student.db`, inserts sample student rows, and prints them. It is independent of the Streamlit assistant and should be run separately only if you want to try that demo.
