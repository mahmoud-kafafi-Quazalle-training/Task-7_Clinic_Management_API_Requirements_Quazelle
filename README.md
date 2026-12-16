# Clinic Management API

Quazelle backend training. Python 3.10+, FastAPI, Pydantic 2, SQLite through Python's sqlite3 module.

## Run

Open the repository folder, then run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Startup creates the required tables in `data/clinic.sqlite3`. Git excludes the database. Data persists across restarts. Open `/docs` for the API documentation.

## Request flow

1. Router defines the URL, method and HTTP response.
2. Schema checks the request types and allowed values.
3. Controller passes the validated fields to the service.
4. Service checks business rules and coordinates repositories.
5. Repository runs SQL and converts database rows to model objects.
6. Database opens connections and creates tables. Model holds entity fields.

`app/main.py` passes dependencies into constructors (`__init__`). FastAPI `Depends` retrieves each controller from application state. `Path()` validates IDs, `Query()` validates optional filters and pagination, and `Depends()` supplies the controller directly in each function signature. Error classes and handlers provide consistent responses. `try/finally` closes each connection, including when a query fails; writes commit or roll back. SQL values use placeholders. List comprehensions convert each returned row into an object.

## Modules in this branch

- Specialties
- Doctors
- Patients
- Appointments

Each module provides POST/GET on its plural collection URL and GET/PUT/DELETE on `/{id}`. PUT replaces all editable fields. Lists accept `limit` (1..100, default 10) and `offset` (nonnegative, default 0), ordered by ID.

Creation returns 201, reads/updates 200, and deletion 204 with no body. Missing records return 404, invalid input 422, and relationship conflicts 409. Names are trimmed and cannot be blank. IDs come from SQLite AUTOINCREMENT.

GET `/specialties/{id}/doctors` lists linked doctors. Deleting a specialty with doctors returns 409.

Doctors require an existing specialty. Experience cannot be negative. GET `/doctors/{id}/appointments` lists their appointments; it returns an empty list before the appointments table exists. Doctors with appointments cannot be deleted.

GET `/patients/{id}/appointments` lists the patient's appointments; it returns an empty list before the appointments table exists. Patients with appointments cannot be deleted. Birth dates use Pydantic date validation.

## Appointments

POST `/appointments` creates a booking with existing doctor and patient IDs. PATCH `/appointments/{id}/status` changes its status. GET `/appointments` supports combined `status`, `doctor_id` and `patient_id` filters, in addition to pagination.

Allowed statuses: Pending, Confirmed, Completed, Cancelled. New bookings default to Pending. A doctor or patient cannot have two appointments at the same date and time; database UNIQUE constraints also enforce this. Updates exclude the appointment itself from the conflict lookup. Times use the clinic's local clock with no timezone offsets. Equivalent forms such as 10:00 and 10:00:00 are normalized to the same value.

Cancelled and Completed appointments still reserve their slot. Delete related appointments before deleting a doctor/patient, then delete doctors before their specialty. The assignment does not define status-transition restrictions, contact uniqueness, doctor-availability booking rules, or past-date restrictions, so this exercise does not add them.

## Postman

Import `postman/clinic-management.postman_collection.json` and set `base_url` to `http://127.0.0.1:8001`. Run a module folder in order so setup requests save the IDs used later. Requests include assertions and fictional fixtures. A collection being included does not mean it has been executed. A failed run can leave test fixtures behind.

## Feature branches

| Branch | Based on | Commit |
|---|---|---|
| specialties-management | main | Implement specialties management |
| doctors-management | specialties-management | Implement doctors management |
| patients-management | doctors-management | Implement patients management |
| appointments-management | patients-management | Implement appointments management |

Later branches include the earlier work. Each feature's implementation and readability changes are grouped in its named commit.

## Verification

The reviewed stages passed 12, 26, 36 and 64 offline checks respectively. These check schemas, controllers/services/repositories, disposable SQLite data, relationships, persistence after initialization and OpenAPI operation counts. The final app exposes 24 operations. These are not Postman runs; the exported collection has not been executed in the Postman application during this review.

## Resource relationships

`GET /doctors/{doctor_id}` identifies one doctor. `GET /specialties/{specialty_id}/doctors` lists doctors belonging to one specialty. When creating or updating a doctor, `specialty_id` belongs in the JSON body. Pagination uses the optional `limit` and `offset` query parameters.

## Doctor availability filter

`GET /doctors` returns all doctors. Add `is_available=true` to return available doctors or `is_available=false` to return unavailable doctors. This optional query filter combines with `limit` and `offset`:

```text
GET http://127.0.0.1:8001/doctors?is_available=true
GET http://127.0.0.1:8001/doctors?is_available=false&limit=10&offset=0
GET http://127.0.0.1:8001/specialties/2/doctors
```

The nested specialty path identifies the parent resource; availability is an optional filter on the doctors list. Both true and false are filter values; omitting the query parameter leaves the list unfiltered.

Run the offline layer/database checks with `python -m unittest discover -s tests -v`. For HTTP testing, import `postman/doctors-review.postman_collection.json` into Postman. Run its folder in order: it creates fictional fixtures, verifies availability and specialty relationships, then deletes only those fixtures. The collection is included but has not been executed in Postman as part of this change.

## Nested resource filters

Use the parent ID in the path and optional filters in the query string:

```text
GET http://127.0.0.1:8001/specialties/2/doctors?is_available=true
GET http://127.0.0.1:8001/specialties/2/doctors?is_available=false&limit=10&offset=0
```

Availability filtering is also supported within one specialty. Omitting the filter returns all doctors in that specialty. Filtering happens before pagination. A missing specialty still returns 404; an existing specialty with no matching doctors returns an empty list. The doctors review collection includes both availability values on this nested path.

For appointments, use `GET /doctors/{doctor_id}/appointments?status=Pending` or `GET /patients/{patient_id}/appointments?status=Confirmed`. Status is optional and accepts Pending, Confirmed, Completed or Cancelled. Omitting it returns all appointments for that parent. Filters combine with `limit` and `offset` and never change the parent scope. Missing parents return 404; no matches return an empty list. Invalid status values are rejected by FastAPI validation with 422.

For Postman examples, import `postman/nested-appointments-review.postman_collection.json` and set its `doctor_id` and `patient_id` collection variables to existing records. The example URLs use `http://127.0.0.1:8001` directly. These requests are read-only and have not been run in Postman during this change. Run the offline checks using `python -m unittest discover -s tests -v`.
