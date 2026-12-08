# =============================================================
# CodeCraftHub - a simple course tracker REST API (Flask version)
# Data is stored in a JSON file (courses.json) - no database needed.
# =============================================================

import json  # built-in module for converting between JSON text and Python objects
import os  # built-in module for working with files and paths
import re  # built-in module for regular expressions (pattern matching)
from datetime import datetime, timezone

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException  # Werkzeug is installed along with Flask

app = Flask(__name__)

# Keep the fields in the order we write them (Flask sorts them alphabetically by default)
app.json.sort_keys = False

PORT = 5000

# courses.json lives in the same folder as this file
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "courses.json")

# The only status values a course is allowed to have
VALID_STATUSES = ["Not Started", "In Progress", "Completed"]

# Fields the client must provide when creating a course
REQUIRED_FIELDS = ["name", "description", "target_date", "status"]


# Allow a front end running on a different address (e.g. http://localhost:8000)
# to call this API from the browser. Browsers block these "cross-origin" requests
# unless the server sends these CORS headers. after_request runs for every response.
@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


# Our own error type for problems reading or writing courses.json.
# Raising it anywhere sends a 500 response (see the error handlers below).
class DataFileError(Exception):
    pass


# =============================================================
# Helper functions
# =============================================================


def ensure_data_file():
    """Make sure courses.json exists. If it doesn't, create it with an empty list."""
    if not os.path.exists(DATA_FILE):
        save_courses([])
        print("Created new data file: courses.json")


def load_courses():
    """Read all courses from courses.json and return them as a list."""
    try:
        ensure_data_file()
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if not content:
            return []  # an empty file means "no courses yet"
        return json.loads(content)  # convert the JSON text into a Python list
    except (OSError, json.JSONDecodeError) as err:
        # Wrap the low-level error in a friendlier message for the API response
        raise DataFileError("Could not read course data from courses.json") from err


def save_courses(courses):
    """Save the full list of courses back to courses.json."""
    try:
        # indent=2 makes the file nicely formatted and readable.
        # We write to a temporary file first, then replace the real file, so a
        # crash halfway through writing can never leave courses.json broken.
        temp_file = DATA_FILE + ".tmp"
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(courses, f, indent=2)
        os.replace(temp_file, DATA_FILE)
    except OSError as err:
        raise DataFileError("Could not save course data to courses.json") from err


def get_next_id(courses):
    """Next id = highest existing id + 1 (or 1 if there are no courses).
    Using the highest id (not the list length) avoids duplicate ids after a delete.
    Note: if you delete the newest course, its id will be given to the next new course."""
    return max((course["id"] for course in courses), default=0) + 1


def is_valid_date(date_string):
    """True if the string is in YYYY-MM-DD format AND is a real date
    (e.g. "2027-02-30" has the right format but is not a real date)."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_string):
        return False
    try:
        datetime.strptime(date_string, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_course(course):
    """Check a course dict. Returns an error message string, or None if it's valid."""
    # 1. Every required field must be a string that isn't just empty spaces
    missing = [
        field
        for field in REQUIRED_FIELDS
        if not isinstance(course.get(field), str) or not course[field].strip()
    ]
    if missing:
        return f"Missing required field(s): {', '.join(missing)}"

    # 2. The date must be a real date in YYYY-MM-DD format
    if not is_valid_date(course["target_date"]):
        return "target_date must be a valid date in YYYY-MM-DD format"

    # 3. The status must be one of the allowed values
    if course["status"] not in VALID_STATUSES:
        return f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}"

    return None  # no problems found


def get_request_data():
    """Read the JSON body of the request.
    Returns (data, error). data is {} if no body was sent."""
    if not request.content_length:  # no body was sent
        return {}, None
    if not request.is_json:
        return None, "Request body must be JSON (set the header Content-Type: application/json)"
    data = request.get_json(silent=True)  # silent=True returns None instead of raising
    if not isinstance(data, dict):
        return None, "Request body is not valid JSON"
    return data, None


def now_timestamp():
    """Current time in UTC, e.g. "2026-12-09T10:30:00.000Z"."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def not_found(course_id):
    """Standard 404 response for a course that doesn't exist."""
    return jsonify({"error": f"Course with id {course_id} not found"}), 404


# =============================================================
# Routes (the API endpoints)
# Each route follows the same pattern: load -> change -> save -> respond
# =============================================================


# POST /api/courses - Add a new course
@app.route("/api/courses", methods=["POST"])
def create_course():
    data, error = get_request_data()
    if error:
        return jsonify({"error": error}), 400

    error = validate_course(data)
    if error:
        return jsonify({"error": error}), 400  # 400 = Bad Request

    courses = load_courses()

    # Only copy the fields we expect, so clients can't add random extra data
    new_course = {
        "id": get_next_id(courses),
        "name": data["name"].strip(),
        "description": data["description"].strip(),
        "target_date": data["target_date"],
        "status": data["status"],
        "created_at": now_timestamp(),
    }

    courses.append(new_course)
    save_courses(courses)

    return jsonify(new_course), 201  # 201 = Created


# GET /api/courses - Get all courses
@app.route("/api/courses", methods=["GET"])
def get_courses():
    return jsonify(load_courses())  # status 200 (OK) is the default


# GET /api/courses/stats - Get statistics about courses
# Unlike Express, the order of routes doesn't matter here: Flask always prefers a
# fixed path like "/stats" over a variable one like "/<int:course_id>".
@app.route("/api/courses/stats", methods=["GET"])
def get_stats():
    courses = load_courses()

    # Start every status at 0, so statuses with no courses still show up
    by_status = {status: 0 for status in VALID_STATUSES}

    # Count how many courses have each status
    for course in courses:
        if course.get("status") in by_status:
            by_status[course["status"]] += 1

    return jsonify({"total": len(courses), "by_status": by_status})


# GET /api/courses/<id> - Get a specific course
# <int:course_id> means Flask only matches whole numbers and passes them in as an int,
# so /api/courses/abc never reaches this function (it gets a 404 instead).
@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    courses = load_courses()

    # next() returns the first matching course, or None if there isn't one
    course = next((c for c in courses if c["id"] == course_id), None)
    if course is None:
        return not_found(course_id)  # 404 = Not Found

    return jsonify(course)


# PUT /api/courses/<id> - Update a course
# You can send just the fields you want to change, e.g. {"status": "Completed"}
@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    data, error = get_request_data()
    if error:
        return jsonify({"error": error}), 400

    courses = load_courses()

    # enumerate gives us each course AND its position (index) in the list
    index = next((i for i, c in enumerate(courses) if c["id"] == course_id), None)
    if index is None:
        return not_found(course_id)

    existing = courses[index]

    # Merge the old course with the new values. id and created_at are never changed.
    updated_course = {
        "id": existing["id"],
        "name": data.get("name", existing["name"]),
        "description": data.get("description", existing["description"]),
        "target_date": data.get("target_date", existing["target_date"]),
        "status": data.get("status", existing["status"]),
        "created_at": existing["created_at"],
    }

    # Validate the result, so an update can't make a course invalid
    error = validate_course(updated_course)
    if error:
        return jsonify({"error": error}), 400

    updated_course["name"] = updated_course["name"].strip()
    updated_course["description"] = updated_course["description"].strip()

    courses[index] = updated_course
    save_courses(courses)

    return jsonify(updated_course)


# DELETE /api/courses/<id> - Delete a course
@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    courses = load_courses()

    index = next((i for i, c in enumerate(courses) if c["id"] == course_id), None)
    if index is None:
        return not_found(course_id)

    # pop removes the item at position "index" and returns it
    deleted_course = courses.pop(index)
    save_courses(courses)

    return jsonify({"message": "Course deleted successfully", "course": deleted_course})


# =============================================================
# Error handling
# Flask normally returns HTML error pages - these make every error a JSON response.
# =============================================================


# Any URL that doesn't match a route above
@app.errorhandler(404)
def route_not_found(err):
    return jsonify({"error": "Route not found"}), 404


# A URL that exists, but not with this HTTP method (e.g. PATCH /api/courses)
@app.errorhandler(405)
def method_not_allowed(err):
    return jsonify({"error": "Method not allowed"}), 405


# Problems reading or writing courses.json
@app.errorhandler(DataFileError)
def data_file_error(err):
    print(f"{err} ({err.__cause__})")  # show the real cause in the terminal
    return jsonify({"error": str(err)}), 500  # 500 = Internal Server Error


# Anything else that goes wrong
@app.errorhandler(Exception)
def unexpected_error(err):
    # Other HTTP errors Flask raises itself (e.g. 400) keep their own status code
    if isinstance(err, HTTPException):
        return jsonify({"error": err.description}), err.code
    print(f"Unexpected error: {err!r}")
    return jsonify({"error": "Internal server error"}), 500


# =============================================================
# Start the server
# This block only runs when you start the file directly with "python app.py"
# =============================================================

if __name__ == "__main__":
    print("CodeCraftHub API is starting...")
    try:
        ensure_data_file()  # create courses.json (if needed) before accepting requests
    except DataFileError as err:
        print(f"Failed to start: {err} ({err.__cause__})")
        raise SystemExit(1)
    print(f"Data will be stored in: {DATA_FILE}")
    print(f"API is available at: http://localhost:{PORT}")
    # host="0.0.0.0" lets other computers on your network reach the API,
    # not just this one. Use host="127.0.0.1" to allow this computer only.
    app.run(host="0.0.0.0", port=PORT)
