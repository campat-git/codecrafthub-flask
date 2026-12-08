# Testing the CodeCraftHub API

This guide has a copy-and-paste curl command for every endpoint and error case, followed by the response you should get.

## Before you start

Start with an **empty** course list, so the IDs in this guide (1, 2, 3, ...) match yours.

**Terminal 1: start the server**
```bash
cd codecrafthub-flask
source venv/bin/activate
rm -f courses.json        # start fresh (deletes any existing courses!)
python app.py
```

**Terminal 2: run the tests**

Paste the commands below one at a time, **in order**. Later tests rely on the courses that earlier tests create.

### Tips
- **`created_at`** will show your own date and time, not the ones in this guide.
- **To see the HTTP status code,** add `-i` after `curl`, e.g. `curl -i http://localhost:5000/api/courses`. The first line shows `HTTP/1.1 200 OK`.
- **For nicely formatted output,** add `| python3 -m json.tool` to the end of any command.
- **To run every test at once,** run `bash test_api.sh`. It prints PASS or FAIL for each test. See [Automated tests](#automated-tests).

---

## 1. Create courses (POST)

### Test 1.1: Create course 1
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
**Expected:** `201 Created`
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

### Test 1.2: Create course 2
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Flask REST APIs",
    "description": "Build REST APIs with Flask",
    "target_date": "2027-02-28",
    "status": "In Progress"
  }'
```
**Expected:** `201 Created`, with `"id": 2`

### Test 1.3: Create course 3
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Git and GitHub",
    "description": "Version control basics",
    "target_date": "2026-12-20",
    "status": "Completed"
  }'
```
**Expected:** `201 Created`, with `"id": 3`

---

## 2. Read courses (GET)

### Test 2.1: Get all courses
```bash
curl http://localhost:5000/api/courses
```
**Expected:** `200 OK`, with an array of all 3 courses
```json
[
  { "id": 1, "name": "Python Basics", "status": "Not Started", "...": "..." },
  { "id": 2, "name": "Flask REST APIs", "status": "In Progress", "...": "..." },
  { "id": 3, "name": "Git and GitHub", "status": "Completed", "...": "..." }
]
```
The `"...": "..."` entries are shorthand here. You'll see all six fields for each course.

### Test 2.2: Get a specific course
```bash
curl http://localhost:5000/api/courses/2
```
**Expected:** `200 OK`
```json
{
  "id": 2,
  "name": "Flask REST APIs",
  "description": "Build REST APIs with Flask",
  "target_date": "2027-02-28",
  "status": "In Progress",
  "created_at": "2026-12-09T10:30:05.000Z"
}
```

### Test 2.3: Get statistics
```bash
curl http://localhost:5000/api/courses/stats
```
**Expected:** `200 OK`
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

---

## 3. Update courses (PUT)

With PUT, you only send the fields you want to change. Everything else stays the same.

### Test 3.1: Update only the status
```bash
curl -X PUT http://localhost:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "In Progress"}'
```
**Expected:** `200 OK`. Only `status` changes.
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

### Test 3.2: Update several fields
```bash
curl -X PUT http://localhost:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Python Basics (Updated)",
    "description": "Python fundamentals and data types",
    "target_date": "2027-03-15",
    "status": "Completed"
  }'
```
**Expected:** `200 OK`
```json
{
  "id": 1,
  "name": "Python Basics (Updated)",
  "description": "Python fundamentals and data types",
  "target_date": "2027-03-15",
  "status": "Completed",
  "created_at": "2026-12-09T10:30:00.000Z"
}
```

### Test 3.3: `id` and `created_at` can't be changed
```bash
curl -X PUT http://localhost:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{"id": 99, "created_at": "hacked"}'
```
**Expected:** `200 OK`. The course still has `"id": 1` and its original `created_at`, because the API ignores these fields.

---

## 4. Delete a course (DELETE)

### Test 4.1: Delete course 2
```bash
curl -X DELETE http://localhost:5000/api/courses/2
```
**Expected:** `200 OK`
```json
{
  "message": "Course deleted successfully",
  "course": {
    "id": 2,
    "name": "Flask REST APIs",
    "description": "Build REST APIs with Flask",
    "target_date": "2027-02-28",
    "status": "In Progress",
    "created_at": "2026-12-09T10:30:05.000Z"
  }
}
```

### Test 4.2: Check that the course is gone
```bash
curl http://localhost:5000/api/courses/2
```
**Expected:** `404 Not Found`
```json
{ "error": "Course with id 2 not found" }
```

### Test 4.3: A new course gets the next ID after the highest one
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Docker Basics",
    "description": "Containers 101",
    "target_date": "2027-04-30",
    "status": "Not Started"
  }'
```
**Expected:** `201 Created`, with `"id": 4`

The new ID is the highest ID (3) + 1. The gap left by deleting course 2 isn't filled.

> **Note:** if you delete the *newest* course, its ID will be reused. For example, if you deleted course 4 now, the next course would get ID 4 again.

---

## 5. Error: missing required fields

### Test 5.1: Empty JSON object
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{}'
```
**Expected:** `400 Bad Request`
```json
{ "error": "Missing required field(s): name, description, target_date, status" }
```

### Test 5.2: Some fields missing
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"name": "Incomplete", "target_date": "2027-01-31"}'
```
**Expected:** `400 Bad Request`
```json
{ "error": "Missing required field(s): description, status" }
```

### Test 5.3: Field containing only spaces
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"name": "   ", "description": "Blank name", "target_date": "2027-01-31", "status": "Not Started"}'
```
**Expected:** `400 Bad Request`
```json
{ "error": "Missing required field(s): name" }
```

### Test 5.4: No request body at all
```bash
curl -X POST http://localhost:5000/api/courses
```
**Expected:** `400 Bad Request`
```json
{ "error": "Missing required field(s): name, description, target_date, status" }
```

### Test 5.5: An update that empties a required field
```bash
curl -X PUT http://localhost:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{"name": ""}'
```
**Expected:** `400 Bad Request`. The course isn't changed.
```json
{ "error": "Missing required field(s): name" }
```

---

## 6. Error: invalid data

### Test 6.1: Invalid status
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"name": "Bad Status", "description": "Wrong status", "target_date": "2027-01-31", "status": "Done"}'
```
**Expected:** `400 Bad Request`
```json
{ "error": "Invalid status. Must be one of: Not Started, In Progress, Completed" }
```

### Test 6.2: Status with the wrong capitalisation
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"name": "Bad Status", "description": "Wrong case", "target_date": "2027-01-31", "status": "not started"}'
```
**Expected:** `400 Bad Request`, with the same error as Test 6.1. Status values are case-sensitive.

### Test 6.3: Date in the wrong format
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"name": "Bad Date", "description": "Wrong format", "target_date": "31/01/2027", "status": "Not Started"}'
```
**Expected:** `400 Bad Request`
```json
{ "error": "target_date must be a valid date in YYYY-MM-DD format" }
```

### Test 6.4: Date that doesn't exist
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"name": "Bad Date", "description": "No Feb 30", "target_date": "2027-02-30", "status": "Not Started"}'
```
**Expected:** `400 Bad Request`, with the same error as Test 6.3

### Test 6.5: Invalid status in an update
```bash
curl -X PUT http://localhost:5000/api/courses/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "Finished"}'
```
**Expected:** `400 Bad Request`
```json
{ "error": "Invalid status. Must be one of: Not Started, In Progress, Completed" }
```

### Test 6.6: Broken JSON (missing closing brace)
```bash
curl -X POST http://localhost:5000/api/courses \
  -H "Content-Type: application/json" \
  -d '{"name": "Broken"'
```
**Expected:** `400 Bad Request`
```json
{ "error": "Request body is not valid JSON" }
```

### Test 6.7: Missing the `Content-Type` header
```bash
curl -X POST http://localhost:5000/api/courses \
  -d '{"name": "No header", "description": "x", "target_date": "2027-01-31", "status": "Not Started"}'
```
**Expected:** `400 Bad Request`
```json
{ "error": "Request body must be JSON (set the header Content-Type: application/json)" }
```

---

## 7. Error: course not found

### Test 7.1: Get a course that doesn't exist
```bash
curl http://localhost:5000/api/courses/999
```
**Expected:** `404 Not Found`
```json
{ "error": "Course with id 999 not found" }
```

### Test 7.2: Update a course that doesn't exist
```bash
curl -X PUT http://localhost:5000/api/courses/999 \
  -H "Content-Type: application/json" \
  -d '{"status": "Completed"}'
```
**Expected:** `404 Not Found`
```json
{ "error": "Course with id 999 not found" }
```

### Test 7.3: Delete a course that doesn't exist
```bash
curl -X DELETE http://localhost:5000/api/courses/999
```
**Expected:** `404 Not Found`
```json
{ "error": "Course with id 999 not found" }
```

### Test 7.4: ID that isn't a number
```bash
curl http://localhost:5000/api/courses/abc
```
**Expected:** `404 Not Found`. The route only matches numeric IDs.
```json
{ "error": "Route not found" }
```

### Test 7.5: Unknown route
```bash
curl http://localhost:5000/api/unknown
```
**Expected:** `404 Not Found`
```json
{ "error": "Route not found" }
```

### Test 7.6: Wrong HTTP method
```bash
curl -X PATCH http://localhost:5000/api/courses/1
```
**Expected:** `405 Method Not Allowed`
```json
{ "error": "Method not allowed" }
```

---

## 8. Final check

### Test 8.1: Statistics after all tests
```bash
curl http://localhost:5000/api/courses/stats
```
**Expected:** `200 OK`. This shows course 1 (Completed), course 3 (Completed) and course 4 (Not Started).
```json
{
  "total": 3,
  "by_status": {
    "Not Started": 1,
    "In Progress": 0,
    "Completed": 2
  }
}
```

---

## Automated tests

`test_api.sh` runs all of the tests above and checks each status code and response.

```bash
# Terminal 1: start the server with an empty course list
rm -f courses.json && python app.py

# Terminal 2: run all the tests
bash test_api.sh
```

**Expected output** (shortened):
```
=== 1. Create courses (POST) ===
PASS  Create course 1
PASS  Create course 2
...
=== 8. Final state ===
PASS  Statistics after all tests

Results: 31 passed, 0 failed
```

If a test fails, the script shows what it expected and what it actually got. It refuses to run if `courses.json` already has courses in it, because the expected IDs would be wrong.
