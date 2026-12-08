# CodeCraftHub

A simple personal learning tracker API, built with Python and Flask.

## Project overview

CodeCraftHub helps developers keep track of the courses they want to learn. For each course, you record what it is, when you want to finish it, and how far you've got: **Not Started**, **In Progress** or **Completed**.

It is also a **learning project**. If you're new to REST APIs, it shows the core ideas in one small, readable file (`app.py`), without databases, logins or other complexity getting in the way.

### What is a REST API?

A **REST API** lets programs talk to each other over HTTP, the same protocol your web browser uses. Instead of web pages, it sends and receives data, usually as **JSON**.

You interact with a REST API by sending a **request** to a **URL** (called an *endpoint*), using an **HTTP method** that says what you want to do:

| HTTP method | Meaning | CodeCraftHub example |
|---|---|---|
| `POST` | **Create** something new | Add a course |
| `GET` | **Read** something | List your courses |
| `PUT` | **Update** something | Mark a course as Completed |
| `DELETE` | **Delete** something | Remove a course |

Together these are known as **CRUD** (Create, Read, Update, Delete).

The server replies with a **response**, which contains some data and a **status code** telling you what happened:

| Status code | Meaning |
|---|---|
| `200 OK` | It worked |
| `201 Created` | It worked, and something new was created |
| `400 Bad Request` | Something was wrong with what you sent (e.g. a missing field) |
| `404 Not Found` | That course or URL doesn't exist |
| `405 Method Not Allowed` | That URL doesn't support that HTTP method |
| `500 Internal Server Error` | Something went wrong on the server |

## Features

- **Full CRUD API:** create, read, update and delete courses
- **Statistics endpoint:** see how many courses you have in total and with each status
- **No database needed:** data is saved in a plain `courses.json` file that you can open and read
- **Automatic setup:** `courses.json` is created the first time the server runs
- **Automatic IDs:** each course gets a unique number, starting from 1
- **Partial updates:** to change one field, send only that field
- **Input validation:**
  - required fields must be present
  - dates must be real and in `YYYY-MM-DD` format
  - the status must be one of the three allowed values
- **Helpful error messages:** every error is returned as JSON that explains what went wrong
- **Safe saving:** data is written to a temporary file first, so a crash can't corrupt `courses.json`
- **Works with a browser front end:** CORS headers let a web page on another address call the API, e.g. the [CodeCraftHub Course Dashboard](https://github.com/campat-git/codecrafthub-course-dashboard)
- **Network access:** the server listens on all network interfaces, so other computers on your network can reach it
- **Beginner-friendly code:** a single file with comments throughout
- **Ready-made tests:** a copy-and-paste testing guide and an automated test script

### What a course looks like

```json
{
  "id": 1,
  "name": "Python Basics",
  "description": "Learn Python fundamentals",
  "target_date": "2027-01-31",
  "status": "Not Started",
  "created_at": "2026-12-09T10:30:00.000Z"
}
```

| Field | Required? | Description |
|---|---|---|
| `id` | Automatic | A unique number, assigned by the server |
| `name` | **Yes** | The course name |
| `description` | **Yes** | What the course is about |
| `target_date` | **Yes** | When you want to finish it, in `YYYY-MM-DD` format, e.g. `2027-01-31` |
| `status` | **Yes** | Exactly one of: `Not Started`, `In Progress`, `Completed` |
| `created_at` | Automatic | When the course was added (UTC time) |

## Installation

### Prerequisites

You need **Python 3.9 or newer**, because Flask 3.1 requires it. To check your version, open a terminal and run:

```bash
python3 --version
```

If you see `command not found`, install Python from [python.org](https://www.python.org/downloads/). On macOS you can also use Homebrew: `brew install python`.

You also need **curl** to test the API. It comes with macOS, Linux and Windows 10+.

### Step 1: Get the project

Download or clone the project, then open a terminal in its folder:

```bash
cd codecrafthub-flask
```

### Step 2: Create a virtual environment

A **virtual environment** is a private folder of Python packages just for this project. It keeps Flask separate from the rest of your system.

```bash
python3 -m venv venv
```

This creates a `venv/` folder. You only need to do this once.

### Step 3: Activate the virtual environment

**macOS or Linux:**
```bash
source venv/bin/activate
```

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
venv\Scripts\Activate.ps1
```

Your terminal prompt now starts with `(venv)`. **You need to activate it every time you open a new terminal** to work on this project.

### Step 4: Install the dependencies

```bash
pip install -r requirements.txt
```

This installs Flask, plus the small libraries Flask depends on.

To check it worked, run:
```bash
python -c "import flask; print(flask.__version__)"
```
You should see a version number, such as `3.1.3`.

## Running the application

With the virtual environment active, run:

```bash
python app.py
```

You should see:

```
CodeCraftHub API is starting...
Created new data file: courses.json
Data will be stored in: /path/to/codecrafthub-flask/courses.json
API is available at: http://localhost:5000
 * Serving Flask app 'app'
 * Debug mode: off
WARNING: This is a development server. Do not use it in a production deployment.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

- **"Created new data file"** only appears the first time, when `courses.json` doesn't exist yet.
- **The "development server" warning** is normal. Flask's built-in server is ideal for learning, but not for a real public website.

**Leave this terminal running.** The API only works while the server is running. Open a **second terminal** to send requests to it.

To check it's working, run this in the second terminal:
```bash
curl http://localhost:5000/api/courses
```
You should get `[]`, an empty list, because there are no courses yet.

**To stop the server,** go back to the first terminal and press `Ctrl + C`.

## API documentation

**Base URL:** `http://localhost:5000`

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/courses` | Add a new course |
| `GET` | `/api/courses` | Get all courses |
| `GET` | `/api/courses/stats` | Get course statistics |
| `GET` | `/api/courses/<id>` | Get one course |
| `PUT` | `/api/courses/<id>` | Update a course |
| `DELETE` | `/api/courses/<id>` | Delete a course |

Replace `<id>` with a course's number, e.g. `/api/courses/1`.

> **About curl:** in the examples below, `-X` sets the HTTP method, `-H` adds a header, and `-d` sends data. When you send JSON, you **must** include `-H "Content-Type: application/json"`. Otherwise the server doesn't know you're sending JSON.

### Add a new course

`POST /api/courses`

All four fields are required.

```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Python Basics",
    "description": "Learn Python fundamentals",
    "target_date": "2027-01-31",
    "status": "Not Started"
  }'
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "name": "Python Basics",
  "description": "Learn Python fundamentals",
  "target_date": "2027-01-31",
  "status": "Not Started",
  "created_at": "2026-12-09T10:30:00.000Z"
}
```

### Get all courses

`GET /api/courses`

```bash
curl http://localhost:5000/api/courses
```

**Response:** `200 OK`, with a list of every course. The list is empty (`[]`) if there are no courses yet.
```json
[
  {
    "id": 1,
    "name": "Python Basics",
    "description": "Learn Python fundamentals",
    "target_date": "2027-01-31",
    "status": "Not Started",
    "created_at": "2026-12-09T10:30:00.000Z"
  }
]
```

### Get course statistics

`GET /api/courses/stats`

```bash
curl http://localhost:5000/api/courses/stats
```

**Response:** `200 OK`
```json
{
  "total": 3,
  "by_status": {
    "Not Started": 1,
    "In Progress": 1,
    "Completed": 1
  }
}
```

### Get one course

`GET /api/courses/<id>`

```bash
curl http://localhost:5000/api/courses/1
```

**Response:** `200 OK`, with the course. If no course has that ID, the response is `404 Not Found`.

### Update a course

`PUT /api/courses/<id>`

Send **only the fields you want to change**. Everything else stays the same. You can't change `id` or `created_at`.

```bash
curl -X PUT http://localhost:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "In Progress"}'
```

**Response:** `200 OK`, with the updated course
```json
{
  "id": 1,
  "name": "Python Basics",
  "description": "Learn Python fundamentals",
  "target_date": "2027-01-31",
  "status": "In Progress",
  "created_at": "2026-12-09T10:30:00.000Z"
}
```

### Delete a course

`DELETE /api/courses/<id>`

```bash
curl -X DELETE http://localhost:5000/api/courses/1
```

**Response:** `200 OK`, with the course that was deleted
```json
{
  "message": "Course deleted successfully",
  "course": {
    "id": 1,
    "name": "Python Basics",
    "description": "Learn Python fundamentals",
    "target_date": "2027-01-31",
    "status": "In Progress",
    "created_at": "2026-12-09T10:30:00.000Z"
  }
}
```

### Error responses

When something goes wrong, the response always looks like this:

```json
{ "error": "A message explaining what went wrong" }
```

| Status | When it happens | Example message |
|---|---|---|
| `400` | A required field is missing or blank | `Missing required field(s): description, status` |
| `400` | The status isn't one of the allowed values | `Invalid status. Must be one of: Not Started, In Progress, Completed` |
| `400` | The date is wrong or doesn't exist | `target_date must be a valid date in YYYY-MM-DD format` |
| `400` | The body isn't valid JSON | `Request body is not valid JSON` |
| `400` | The `Content-Type` header is missing | `Request body must be JSON (set the header Content-Type: application/json)` |
| `404` | No course has that ID | `Course with id 999 not found` |
| `404` | The URL doesn't exist, or the ID isn't a number | `Route not found` |
| `405` | The wrong HTTP method was used for that URL | `Method not allowed` |
| `500` | `courses.json` couldn't be read or saved | `Could not read course data from courses.json` |

### About course IDs

A new course gets **the highest existing ID + 1**. For example:

- If you have courses 1, 2 and 3 and delete course 2, the next course gets ID **4**. The gap at 2 isn't filled.
- If you delete the *newest* course (3), the next course gets ID **3** again.

## Testing

There are two ways to test the API. Both need the server to be running, and both expect you to start with **no courses**, so the IDs match:

```bash
# Terminal 1
source venv/bin/activate
rm -f courses.json        # deletes all courses, so you start fresh
python app.py
```

### Option 1: Test by hand

Open **[TESTING.md](TESTING.md)**. It has 31 tests that you can copy and paste into a second terminal, each with the response you should expect. They cover every endpoint and every kind of error: missing fields, invalid data, and courses that don't exist.

### Option 2: Run the automated tests

```bash
# Terminal 2
bash test_api.sh
```

The script runs all 31 tests and prints `PASS` or `FAIL` for each one:

```
=== 1. Create courses (POST) ===
PASS  Create course 1
PASS  Create course 2
...
Results: 31 passed, 0 failed
```

### Testing tips

- **Show the status code:** add `-i` to any curl command, e.g. `curl -i http://localhost:5000/api/courses`.
- **Format JSON neatly:** add `| python3 -m json.tool` to the end of a command.
- **Use a graphical tool:** if you'd rather click than type, try [Postman](https://www.postman.com/), [Insomnia](https://insomnia.rest/) or the VS Code **REST Client** extension.

## Troubleshooting

### `curl: (7) Failed to connect to localhost port 5000`
The server isn't running. Start it with `python app.py` in another terminal, and keep that terminal open while you test.

### `Address already in use` / `Port 5000 is in use by another program`
Something else is already using port 5000.
- **macOS:** the usual cause is **AirPlay Receiver**. Turn it off in System Settings → General → AirDrop & Handoff.
- **Another copy of the server is running:** to find the process using the port, run `lsof -i :5000`. Then stop it with `kill <PID>`. On Windows, use `netstat -ano | findstr :5000`, then `taskkill /PID <PID> /F`.
- **Use a different port instead:** change `PORT = 5000` near the top of `app.py`, e.g. to `5001`.

### `ModuleNotFoundError: No module named 'flask'`
Either the virtual environment isn't active or Flask isn't installed. Run `source venv/bin/activate` (or the Windows equivalent), then `pip install -r requirements.txt`.

### `error: externally-managed-environment` when running `pip install`
You're installing outside a virtual environment, and your system Python blocks that. Follow [Installation](#installation) steps 2 and 3 to create and activate `venv`, then try again.

### `python: command not found`
On macOS and Linux, use `python3` instead. Inside an activated virtual environment, `python` works too.

### `Request body must be JSON (set the header Content-Type: application/json)`
Add `-H "Content-Type: application/json"` to your curl command.

### `Request body is not valid JSON`
Check your JSON carefully. Common mistakes are:
- single quotes inside the JSON (use `"name"`, not `'name'`)
- a missing comma, or a trailing comma after the last field
- a missing closing brace `}`

**Windows Command Prompt** doesn't understand single quotes around the `-d` data. Use double quotes, and escape the ones inside:
```cmd
curl -X POST http://localhost:5000/api/courses -H "Content-Type: application/json" -d "{\"name\":\"Test\",\"description\":\"Demo\",\"target_date\":\"2027-01-31\",\"status\":\"Not Started\"}"
```

### `Invalid status`
The status must match **exactly**, including capital letters and the space: `Not Started`, `In Progress` or `Completed`.

### `target_date must be a valid date in YYYY-MM-DD format`
Use a four-digit year, a two-digit month and a two-digit day, e.g. `2027-03-05` (not `2027-3-5` or `05/03/2027`). The date must also exist, so `2027-02-30` is rejected.

### `Could not read course data from courses.json` (500 error)
`courses.json` contains invalid JSON, usually because it was edited by hand. Either fix the JSON, or stop the server, delete `courses.json` and restart (**this deletes all your courses**). The server terminal shows the exact problem.

### `test_api.sh` says "courses.json is not empty"
The automated tests need a fresh start. Stop the server, run `rm courses.json`, start the server again, and rerun the tests.

### Changes to `app.py` don't take effect
Stop the server (`Ctrl + C`) and start it again. To have it restart automatically whenever you save, run it in debug mode:
```bash
flask --app app run --debug
```
(In this mode, the CodeCraftHub startup messages aren't printed.)

## Project structure

```
codecrafthub-flask/
├── app.py              # The whole application
├── requirements.txt    # Python packages the project needs
├── courses.json        # Your course data (created automatically)
├── TESTING.md          # Copy-and-paste test guide
├── test_api.sh         # Automated test script
├── README.md           # This file
├── .gitignore          # Files git should not track
└── venv/               # Virtual environment (created by you)
```

| File | What it's for |
|---|---|
| `app.py` | The entire API. Read it top to bottom: **settings**, then **helper functions** (reading and writing the JSON file, generating IDs, validating input), then **routes** (one function per endpoint), then **error handlers**, and finally the code that **starts the server**. |
| `requirements.txt` | Lists Flask and its dependencies, with exact versions. `pip install -r requirements.txt` installs everything in it. |
| `courses.json` | Where your courses are stored, as a JSON list. Created automatically. You can open it in any text editor to see your data. **Not committed to git**, because it's your personal data. |
| `TESTING.md` | Step-by-step manual tests with the expected responses. |
| `test_api.sh` | Runs every test from `TESTING.md` automatically. |
| `.gitignore` | Tells git to ignore `venv/`, `__pycache__/` and `courses.json`. |
| `venv/` | Your virtual environment. Not committed to git; anyone can recreate it with steps 2–4 of [Installation](#installation). |

### How a request flows through `app.py`

Every endpoint follows the same four steps:

```
1. LOAD      read all courses from courses.json   -> load_courses()
2. CHANGE    add, update or remove a course in memory
3. SAVE      write all courses back to the file   -> save_courses()
4. RESPOND   send JSON and a status code back     -> jsonify(...), 201
```

Read-only endpoints (the `GET` requests) skip steps 2 and 3.

## Next steps

Once you're comfortable with the code, try extending it:

- Add a `?status=` filter to `GET /api/courses`, e.g. `/api/courses?status=Completed`
- Reject a `target_date` that's in the past
- Add a `PATCH` endpoint that only changes a course's status
- Add a `priority` field (`Low`, `Medium`, `High`)
- Replace the JSON file with a SQLite database
