# FastAPI Task App

A modern, single-file FastAPI web application with a responsive interface for managing tasks and submitting contact messages.

## Features

- Modern, responsive four-page interface
- Add, complete, and delete tasks
- Submit and view contact messages
- Automatic task and message counters
- Interactive FastAPI API documentation
- In-memory storage for simple local use

## Pages

| Page | URL | Description |
|---|---|---|
| Home | `http://127.0.0.1:8000/` | App overview |
| Tasks | `http://127.0.0.1:8000/tasks` | Task manager |
| About | `http://127.0.0.1:8000/about` | Project details |
| Contact | `http://127.0.0.1:8000/contact` | Contact form and message inbox |
| API Docs | `http://127.0.0.1:8000/docs` | Interactive Swagger documentation |

## Requirements

- Python 3.8 or newer
- FastAPI
- Uvicorn
- Jinja2
- Python Multipart

## Installation

Clone the project and move into its directory:

```bash
git clone <repository-url>
cd fast_API
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

Activate it on macOS or Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the App

Using Uvicorn:

```bash
uvicorn main:app --reload
```

Or run the Python file directly:

```bash
python main.py
```

Open `http://127.0.0.1:8000` in a browser.

## Data Storage

Tasks and contact messages are stored in memory. Both reset when the server restarts.

## Project Structure

```text
fast_API/
├── main.py
├── requirements.txt
├── README.md
└── venv/
```
