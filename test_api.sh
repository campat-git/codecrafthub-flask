#!/usr/bin/env bash
# =============================================================
# CodeCraftHub API - automated tests
# Runs every test from TESTING.md and prints PASS or FAIL for each.
#
# Usage:
#   1. Start the server with an EMPTY courses.json (ids must start at 1):
#        rm -f courses.json && python app.py
#   2. In a second terminal:
#        bash test_api.sh
# =============================================================

BASE_URL="http://localhost:5000/api/courses"
PASS=0
FAIL=0

# check <description> <expected status> <expected text in body> <curl arguments...>
check() {
  local description="$1" expected_status="$2" expected_text="$3"
  shift 3

  # -s = silent, -w adds the status code on its own line after the body
  local response status body
  response=$(curl -s -w '\n%{http_code}' "$@")
  status=$(echo "$response" | tail -n 1)
  body=$(echo "$response" | sed '$d')

  if [[ "$status" == "$expected_status" && "$body" == *"$expected_text"* ]]; then
    echo "PASS  $description"
    PASS=$((PASS + 1))
  else
    echo "FAIL  $description"
    echo "      expected: $expected_status containing: $expected_text"
    echo "      got:      $status $body"
    FAIL=$((FAIL + 1))
  fi
}

JSON='Content-Type: application/json'

# Make sure the server is running before we start
if ! curl -s -o /dev/null "$BASE_URL"; then
  echo "Cannot connect to $BASE_URL - start the server first with: python app.py"
  exit 1
fi

# Make sure we start from an empty course list
if [[ "$(curl -s "$BASE_URL")" != "[]" ]]; then
  echo "courses.json is not empty. Stop the server, run: rm courses.json, then start it again."
  exit 1
fi

echo "=== 1. Create courses (POST) ==="
check "Create course 1" 201 '"id":1' \
  -X POST "$BASE_URL" -H "$JSON" \
  -d '{"name":"Python Basics","description":"Learn Python fundamentals","target_date":"2027-01-31","status":"Not Started"}'
check "Create course 2" 201 '"id":2' \
  -X POST "$BASE_URL" -H "$JSON" \
  -d '{"name":"Flask REST APIs","description":"Build REST APIs with Flask","target_date":"2027-02-28","status":"In Progress"}'
check "Create course 3" 201 '"id":3' \
  -X POST "$BASE_URL" -H "$JSON" \
  -d '{"name":"Git and GitHub","description":"Version control basics","target_date":"2026-12-20","status":"Completed"}'

echo "=== 2. Read courses (GET) ==="
check "Get all courses" 200 '"id":3' "$BASE_URL"
check "Get course 2" 200 '"name":"Flask REST APIs"' "$BASE_URL/2"
check "Get statistics" 200 '"total":3' "$BASE_URL/stats"

echo "=== 3. Update courses (PUT) ==="
check "Update status only" 200 '"status":"In Progress"' \
  -X PUT "$BASE_URL/1" -H "$JSON" -d '{"status":"In Progress"}'
check "Update several fields" 200 '"target_date":"2027-03-15"' \
  -X PUT "$BASE_URL/1" -H "$JSON" \
  -d '{"name":"Python Basics (Updated)","description":"Python fundamentals and data types","target_date":"2027-03-15","status":"Completed"}'
check "id and created_at cannot be changed" 200 '"id":1' \
  -X PUT "$BASE_URL/1" -H "$JSON" -d '{"id":99,"created_at":"hacked"}'

echo "=== 4. Delete a course (DELETE) ==="
check "Delete course 2" 200 '"message":"Course deleted successfully"' -X DELETE "$BASE_URL/2"
check "Deleted course is gone" 404 'Course with id 2 not found' "$BASE_URL/2"
check "New course gets id 4 (highest id + 1, the gap at 2 is not filled)" 201 '"id":4' \
  -X POST "$BASE_URL" -H "$JSON" \
  -d '{"name":"Docker Basics","description":"Containers 101","target_date":"2027-04-30","status":"Not Started"}'

echo "=== 5. Error: missing required fields ==="
check "Missing all fields (empty object)" 400 'Missing required field(s): name, description, target_date, status' \
  -X POST "$BASE_URL" -H "$JSON" -d '{}'
check "Missing description and status" 400 'Missing required field(s): description, status' \
  -X POST "$BASE_URL" -H "$JSON" -d '{"name":"Incomplete","target_date":"2027-01-31"}'
check "Name is only spaces" 400 'Missing required field(s): name' \
  -X POST "$BASE_URL" -H "$JSON" \
  -d '{"name":"   ","description":"Blank name","target_date":"2027-01-31","status":"Not Started"}'
check "No request body at all" 400 'Missing required field(s)' -X POST "$BASE_URL"
check "PUT that empties a required field" 400 'Missing required field(s): name' \
  -X PUT "$BASE_URL/1" -H "$JSON" -d '{"name":""}'

echo "=== 6. Error: invalid data ==="
check "Invalid status" 400 'Invalid status' \
  -X POST "$BASE_URL" -H "$JSON" \
  -d '{"name":"Bad Status","description":"Wrong status","target_date":"2027-01-31","status":"Done"}'
check "Status with wrong capitalisation" 400 'Invalid status' \
  -X POST "$BASE_URL" -H "$JSON" \
  -d '{"name":"Bad Status","description":"Wrong case","target_date":"2027-01-31","status":"not started"}'
check "Date in wrong format" 400 'target_date must be a valid date' \
  -X POST "$BASE_URL" -H "$JSON" \
  -d '{"name":"Bad Date","description":"Wrong format","target_date":"31/01/2027","status":"Not Started"}'
check "Date that does not exist" 400 'target_date must be a valid date' \
  -X POST "$BASE_URL" -H "$JSON" \
  -d '{"name":"Bad Date","description":"No Feb 30","target_date":"2027-02-30","status":"Not Started"}'
check "Invalid status on update" 400 'Invalid status' \
  -X PUT "$BASE_URL/1" -H "$JSON" -d '{"status":"Finished"}'
check "Broken JSON" 400 'Request body is not valid JSON' \
  -X POST "$BASE_URL" -H "$JSON" -d '{"name": "Broken"'
check "Missing Content-Type header" 400 'Request body must be JSON' \
  -X POST "$BASE_URL" \
  -d '{"name":"No header","description":"x","target_date":"2027-01-31","status":"Not Started"}'

echo "=== 7. Error: course not found ==="
check "Get missing course" 404 'Course with id 999 not found' "$BASE_URL/999"
check "Update missing course" 404 'Course with id 999 not found' \
  -X PUT "$BASE_URL/999" -H "$JSON" -d '{"status":"Completed"}'
check "Delete missing course" 404 'Course with id 999 not found' -X DELETE "$BASE_URL/999"
check "Non-numeric id" 404 'Route not found' "$BASE_URL/abc"
check "Unknown route" 404 'Route not found' "http://localhost:5000/api/unknown"
check "Wrong HTTP method" 405 'Method not allowed' -X PATCH "$BASE_URL/1"

echo "=== 8. Final state ==="
check "Statistics after all tests" 200 '"total":3,"by_status":{"Not Started":1,"In Progress":0,"Completed":2}' "$BASE_URL/stats"

echo
echo "Results: $PASS passed, $FAIL failed"
[[ $FAIL -eq 0 ]]  # exit code 0 only if everything passed
