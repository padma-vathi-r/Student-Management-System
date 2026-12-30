# Student Management System

A Python-based Student Management System with a **FastAPI backend** and a **Streamlit frontend**. The application allows users to manage student records through a web interface, while the frontend communicates with the backend using HTTP requests.

Student information is stored in a local JSON file (`students.json`).

## Project Overview

This project contains two main components:

- **Backend (`main.py`)** – a REST API built with FastAPI and Pydantic for managing student records.
- **Frontend (`app.py`)** – a web interface built with Streamlit that sends requests to the FastAPI backend.

The frontend communicates with the backend through HTTP. It does not access `students.json` directly.

## Technologies Used

- **Python** – programming language
- **FastAPI** – REST API backend
- **Pydantic** – data modelling and validation
- **Uvicorn** – server for running the FastAPI application
- **Streamlit** – frontend user interface
- **Requests** – HTTP communication between the frontend and backend
- **JSON** – local data storage

## Features

### Student Management

- Add a new student
- View all student records
- Find a student by ID
- Update student details
- Delete a student

### Additional API and Frontend Features

- Filter students by course and age
- Search students by name
- Paginate student records
- View student statistics
- Check for duplicate email addresses
- Validate blank student names
- Load course options from the API
- Display API validation and error responses
- Delete all student records with a confirmation step

## Project Structure

```text
student_management/
│
├── app.py                 # Streamlit frontend
├── main.py                # FastAPI backend
├── students.json          # Student data
├── requirements.txt       # Backend dependencies
├── requirements-ui.txt    # Frontend dependencies
│
├── venv/                  # Python virtual environment (not committed to GitHub)
└── __pycache__/           # Python cache files (not committed to GitHub)
```

> The `venv/` and `__pycache__/` folders are generated locally and should not be uploaded to GitHub.

## Requirements

- Python 3.9 or later
- pip

## Installation and Setup

Run the backend and frontend at the same time in **two separate terminals**.

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd student_management
```

Replace `<your-github-repository-url>` with your repository's actual URL.

### 2. Create and activate a virtual environment

Run this from the project folder:

```bash
python -m venv venv
```

**Windows (Command Prompt):**

```cmd
venv\Scripts\activate
```

**Windows (PowerShell):**

```powershell
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source venv/bin/activate
```

### 3. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the FastAPI backend

```bash
uvicorn main:app --reload
```

The backend will be available at:

- **API URL:** `http://127.0.0.1:8000`
- **Interactive API documentation:** `http://127.0.0.1:8000/docs`

Keep this terminal running.

### 5. Install frontend dependencies

Open a second terminal in the same project folder and activate the virtual environment there too.

Then install the frontend dependencies:

```bash
pip install -r requirements-ui.txt
```

### 6. Start the Streamlit frontend

```bash
streamlit run app.py
```

Streamlit will normally open at:

`http://localhost:8501`

Keep both the FastAPI backend and Streamlit frontend running while using the application.

> The frontend is configured to connect to the API at `http://127.0.0.1:8000`. If the backend uses a different address or port, update the API URL configuration in `app.py`.

## Data Storage

Student records are stored in `students.json` in the project folder.

The FastAPI backend reads and writes this file when student records are created, updated, or deleted. The Streamlit frontend accesses student data through the API.

Because API operations can change the data file, keep a backup of `students.json` if you need to restore the original sample data.

## How to Use

1. Start the FastAPI backend.
2. Start the Streamlit frontend in a second terminal.
3. Open `http://localhost:8501` in your browser.
4. Use the interface to add, view, search, update, and delete student records.
5. To test API endpoints directly, open `http://127.0.0.1:8000/docs`.

## Author

**Padmavathi R**



If you find this project useful, consider giving the repository a ⭐.
