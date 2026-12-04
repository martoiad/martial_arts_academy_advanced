# Martial Arts Academy Advanced

A Django web application for exploring martial arts, managing an academy's curriculum and events, and organizing training sessions. Students can reserve places in training sessions, while instructors manage their own content and generate asynchronous attendance reports. Authenticated members can update their own training experience.

This is the individual project for the SoftUni Django Advanced Regular Exam (December 2026). It extends the original Django Basics Martial Arts Academy project; the earlier development history is intentionally preserved in Git.

**Repository:** [martoiad/martial_arts_academy_advanced](https://github.com/martoiad/martial_arts_academy_advanced)

## Contents

- [Features and user roles](#features-and-user-roles)
- [Technology stack](#technology-stack)
- [Local installation](#local-installation)
- [Groups and permissions](#groups-and-permissions)
- [Clean installation verification](#clean-installation-verification)
- [Run the application](#run-the-application)
- [Demonstration walkthrough](#demonstration-walkthrough)
- [Applications and database design](#applications-and-database-design)
- [Forms and validation](#forms-and-validation)
- [REST API](#rest-api)
- [Asynchronous processing](#asynchronous-processing)
- [Templates, static files and media](#templates-static-files-and-media)
- [Security and error handling](#security-and-error-handling)
- [Automated tests](#automated-tests)
- [Deployment status](#deployment-status)
- [Troubleshooting](#troubleshooting)
- [Project structure](#project-structure)

## Features and user roles

| Feature | Visitor | Student | Instructor |
| --- | --- | --- | --- |
| Browse martial arts, curriculum, events and training schedules | Yes | Yes | Yes |
| Register and log in | Yes | Yes | Yes |
| Access personal member dashboard | No | Yes | Yes |
| Update own training experience | No | Yes | Yes |
| Join and leave training sessions | No | Yes | No* |
| Read training REST API | No | Yes | Yes |
| Create martial arts, events and training sessions | No | No | Yes |
| Edit and delete own martial arts, events and training sessions | No | No | Yes |
| Create curriculum items | No | No | Yes |
| Generate attendance reports for own training sessions | No | No | Yes |

*These roles assume separate Students and Instructors group memberships. A user belonging to both groups receives the corresponding capabilities. Superusers administer the application through Django admin and can bypass ownership restrictions in the management views and API. Student participation and report generation still require the appropriate group membership; reports also require ownership of the session.

### Main functionality

- Public lists and detail pages for academy content.
- Full website CRUD (create, read, update, delete) for martial arts, events and training sessions, with ownership checks on editing and deletion.
- Curriculum creation and browsing, organized by martial art, level and name; administrators can also edit and delete curriculum items through Django admin.
- Events filtered by type: Seminar, Competition or Gala.
- Training schedules ordered by date and start time, with available places and capacity checks.
- Registration, login, POST-based logout and a private member dashboard showing training experience and joined or teaching sessions.
- Edit Profile functionality allowing authenticated users to update or clear their own optional training experience.
- Django admin registration for all five application models, including a Training section on the existing user edit page.
- Image uploads for martial arts, with bundled static image fallbacks.
- Django REST Framework API for training sessions with authenticated reads and restricted writes.
- Celery tasks and Redis for background attendance reports.
- Responsive, server-rendered templates, custom template filter and custom error pages.

## Technology stack

The project was developed on Windows using PyCharm and PowerShell.

| Technology | Version / purpose |
| --- | --- |
| Python | 3.14.0 (development version used) |
| Django | 6.1.2 |
| Django REST Framework | 3.18.3 |
| PostgreSQL | Relational database |
| psycopg / psycopg-binary | 3.3.8 |
| Celery | 5.7.0 |
| redis (Python client) | 8.2.0 |
| Redis server | Broker and result backend; Redis Cloud used in development |
| Pillow | 13.0.0, image handling |
| HTML / CSS | Django templates and responsive styling |

All Python dependencies and their pinned versions are listed in `requirements.txt` (UTF-8). No separate JavaScript build process is required.

## Local installation

The following instructions use Windows PowerShell. Install Python 3.14, Git and PostgreSQL before starting. Ensure the PostgreSQL server is running and that you know the database user's password. pgAdmin is convenient but not required. A reachable Redis instance is required only for asynchronous attendance reports.

### 1. Clone the repository and create a virtual environment

```powershell
git clone https://github.com/martoiad/martial_arts_academy_advanced.git
cd martial_arts_academy_advanced
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

Alternatively, open the repository as a new project in PyCharm and select the new `.venv` interpreter. If Python 3.14 is not the default interpreter, select it explicitly when creating the environment. If activation is blocked by a PowerShell execution policy, use the activated PyCharm terminal or run commands with `.\.venv\Scripts\python.exe` directly.

### 2. Create an empty PostgreSQL database

In pgAdmin, connect to your local PostgreSQL server, right-click **Databases → Create → Database**, and create `martial_arts_academy_advanced` with owner `postgres` (or your chosen database user).

Alternatively, execute the following SQL in pgAdmin's Query Tool while connected to an existing maintenance database such as `postgres`, not to the database being created:

```sql
CREATE DATABASE martial_arts_academy_advanced;
```

Use a new name, such as `martial_arts_academy_clean`, if you are testing a fresh installation alongside an existing copy. Do not delete, overwrite or reuse the populated development database for the clean-install test. The configured database user must have permission to create tables; running the Django test suite also requires permission to create a temporary test database.

### 3. Configure environment variables

All configuration is read from the process environment. The committed [`.env.example`](.env.example) contains placeholder values only. Django does **not** automatically read this file or a copied `.env` file. No dotenv package is required.

| Variable | Meaning | Default in settings |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Private Django signing key | Required; no fallback |
| `DJANGO_DEBUG` | Local debug mode; exact value `True` enables it | `False` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hosts without spaces | `localhost,127.0.0.1` |
| `POSTGRES_DB` | PostgreSQL database name | `martial_arts_academy_advanced` |
| `POSTGRES_USER` | Database user | `postgres` |
| `POSTGRES_PASSWORD` | Database password | Supply your own password |
| `POSTGRES_HOST` | Database hostname | `localhost` |
| `POSTGRES_PORT` | Database port | `5432` |
| `REDIS_URL` | Redis broker and result backend URL | Optional for non-report features |

Set the variables in the same terminal from which you run Django:

```powershell
$env:DJANGO_SECRET_KEY = python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
$env:DJANGO_DEBUG = "True"
$env:DJANGO_ALLOWED_HOSTS = "localhost,127.0.0.1"
$env:POSTGRES_DB = "martial_arts_academy_advanced"
$env:POSTGRES_USER = "postgres"
$env:POSTGRES_HOST = "localhost"
$env:POSTGRES_PORT = "5432"
```

Enter your PostgreSQL password without putting its literal value in the command history:

```powershell
$env:POSTGRES_PASSWORD = [System.Net.NetworkCredential]::new('', (Read-Host 'PostgreSQL password' -AsSecureString)).Password
```

If you created `martial_arts_academy_clean`, set `POSTGRES_DB` to that name instead. The example uses a fresh signing key for the installation. Keep the same key across processes and restarts when you need existing sessions to remain valid; store it securely outside Git.

Redis configuration is described in the [Asynchronous processing](#asynchronous-processing) section. You may set it now or before starting the report demonstration.

Environment variables set in PowerShell are process-specific. A new independent terminal needs the same configuration. Do not commit real passwords, connection URLs, secret keys or a populated `.env` file. Do not use the example placeholders as actual credentials.

### 4. Apply migrations and create an administrator

Before applying migrations, verify the selected database and the connection in the configured terminal:

```powershell
python manage.py shell -c "from django.db import connection; print(connection.settings_dict['NAME']); connection.ensure_connection(); print('Database connected')"
```

Confirm that the displayed database name matches the intended installation. If testing alongside an existing project, it must be `martial_arts_academy_clean` (or your chosen separate database name), not the original populated database.

```powershell
python manage.py migrate
python manage.py check
python manage.py createsuperuser
```

Choose a new administrator username and password when prompted. No production or personal credentials are supplied with this repository. Demo users and content are created in the steps below; a populated database is not included.

## Groups and permissions

The two groups are configured through Django's administration site. They are stored in the database, not in Git, and must be created once for each fresh database.

Start the server:

```powershell
python manage.py runserver
```

Open [Django admin](http://127.0.0.1:8000/admin/) and sign in with the superuser created above.

### 1. Create Students

Open **Authentication and Authorization → Groups → Add group**. Name the group exactly `Students` and leave the permissions list empty. Save.

The `accounts` application uses a `post_save` signal to add newly created users to this group if the group exists. Creating it before registering demonstration users is essential. Joining and leaving sessions is controlled by the Students membership check in the application, not by Django model permissions.

### 2. Create Instructors

Create a second group with the exact name `Instructors`. Assign these ten permissions in the admin permissions selector and save.

| Application | Permission codename |
| --- | --- |
| curriculum | `add_curriculumitem` |
| events | `add_event` |
| events | `change_event` |
| events | `delete_event` |
| martial_arts | `add_martialart` |
| martial_arts | `change_martialart` |
| martial_arts | `delete_martialart` |
| training | `add_trainingsession` |
| training | `change_trainingsession` |
| training | `delete_trainingsession` |

For example, `training.add_trainingsession` is displayed in admin as the permission to add a training session. The table reproduces the development database's actual group configuration. No extra model permissions are required for Students, and no curriculum change/delete permissions are assigned to Instructors.

### 3. Create demonstration users

Use the website [registration page](http://127.0.0.1:8000/accounts/register/) in a logged-out or private browser session. Register the following users with distinct passwords of your choice and optional example email addresses:

| Username | Training experience | Final group |
| --- | --- | --- |
| `student_demo` | Beginner | Students |
| `student_demo2` | Intermediate | Students |
| `instructor_demo` | Advanced | Instructors |
| `instructor_demo2` | Advanced | Instructors |

After registration, log into Django admin as the administrator. Open the **Users** section and edit each instructor account: add `Instructors` and remove `Students`. Save. Leave both students in `Students`. Normal demonstration users should not be staff or superusers and do not need individual permissions.

Registration creates users in Students automatically if that group exists. If a user was created before the group, assign the desired membership manually. The second instructor and second student are useful for testing object ownership and capacity boundaries.

## Clean installation verification

On 4 December 2026, the application was cloned from GitHub into a separate PyCharm project (`martial_arts_academy_clean`), with a new Python 3.14 virtual environment and an empty PostgreSQL database of the same name. The original project and database were kept separate. The following checks were completed without changing the cloned source code:

| Verification | Result |
| --- | --- |
| Dependency installation from `requirements.txt` | Successful; `pip check` reported no broken requirements |
| Database connection and migrations | Successful in the separate PostgreSQL database |
| Django system check | No issues reported |
| Superuser and Django admin | Created and accessible |
| Groups, instructor permissions and website registration | Configured successfully; automatic Students membership verified |
| Martial art, curriculum, event and training session creation | Successful through the website; static image fallback displayed |
| Student participation and member dashboard | Session joined and displayed; optional experience fallback displayed |
| Browsable REST API | HTTP 200 for student and instructor; creation form visible only to instructor |
| Redis and Celery | Redis connectivity, worker startup, task execution and report retrieval successful |
| Automated tests | 16 tests passed in 19.251 seconds; temporary test database destroyed |

The attendance report for the demonstration training session returned a capacity of 10, one registered student and nine available places. The existing Redis Cloud instance was reused with the original worker stopped; a new Redis subscription was not needed.

This verification covers the cloned revision at the time of testing. The subsequent profile editing and form styling enhancements were implemented in the original project and checked manually, as described below. The full 16-test suite was rerun successfully in the original project after both enhancements (18.325 seconds), and again after the two admin improvements described below (18.275 seconds). A clean local installation is not a public deployment verification.

## Run the application

With the virtual environment active and the required environment variables configured, run:

```powershell
python manage.py runserver
```

| Page | URL |
| --- | --- |
| Home | <http://127.0.0.1:8000/> |
| Martial Arts | <http://127.0.0.1:8000/martial-arts/> |
| Curriculum | <http://127.0.0.1:8000/curriculum/> |
| Events | <http://127.0.0.1:8000/events/> |
| Training | <http://127.0.0.1:8000/training/> |
| Register | <http://127.0.0.1:8000/accounts/register/> |
| Login | <http://127.0.0.1:8000/accounts/login/> |
| Member Area | <http://127.0.0.1:8000/accounts/dashboard/> |
| Edit Profile | <http://127.0.0.1:8000/accounts/profile/edit/> |
| Training API | <http://127.0.0.1:8000/api/training/> |
| Admin | <http://127.0.0.1:8000/admin/> |

The development server alone is enough for the ordinary website and API features. To generate attendance reports, run the Celery worker as described below as well.

## Demonstration walkthrough

All demonstration data can be created through the website after the roles have been configured. Use dates in the future relative to the day of testing where appropriate. IDs are assigned by the database; click the actual record links instead of assuming specific numeric IDs.

### 1. Create martial arts as `instructor_demo`

Log into the website as the instructor. Open Martial Arts and click **Add Martial Art**.

| Name | Example description |
| --- | --- |
| Wing Tsun | Chinese martial art focused on close-range combat, structure and sensitivity. |
| Karate | Martial art focused on striking techniques, discipline and traditional forms. |
| Tai Chi | Chinese martial art focused on controlled movement, balance and relaxation. |

An optional fourth entry, Aikido, can demonstrate image upload and long-description previews. Use any appropriate local JPG or PNG image that you are permitted to use. The three named martial arts have bundled static image fallbacks, so no additional downloads are required for the basic demonstration.

### 2. Create curriculum items

Open Curriculum and use its add option as the instructor. Enter a name, description, level and the related martial art.

| Name | Martial art | Level | Example description |
| --- | --- | --- | --- |
| Siu Nim Tao | Wing Tsun | Beginner | Fundamental form and body structure. |
| Chum Kiu | Wing Tsun | Intermediate | Turning, coordination and footwork. |
| Heian Shodan | Karate | Beginner | Introductory kata and basic techniques. |
| 24 Form | Tai Chi | Intermediate | Coordinated, flowing sequence of movements. |

### 3. Create events

Open Events and click **Add Event**. Supply a future date, location, description and at least one martial art. The guest field is optional.

| Title | Type | Location | Martial arts |
| --- | --- | --- | --- |
| Chi Sao Seminar | Seminar | Academy training hall | Wing Tsun |
| Academy Open Tournament | Competition | Sports hall | Wing Tsun, Karate |
| Martial Arts Gala | Gala | Academy training hall | Wing Tsun, Karate, Tai Chi |

Try the event type filter to verify the list changes. The event creation form rejects dates in the past.

### 4. Create and join a training session

As `instructor_demo`, open Training and click **Add Training Session**. Create a session with the following example values:

| Field | Example value |
| --- | --- |
| Title | Wing Tsun Partner Practice |
| Martial Art | Wing Tsun |
| Date | A future date |
| Start Time | 18:00 |
| End Time | 19:30 |
| Capacity | 2 |
| Description | Controlled partner exercises and sensitivity practice. |

The instructor is assigned automatically from the authenticated user. Log out and log in as `student_demo`. Open the session and click **Join Session**. Repeat as `student_demo2`. The detail page should show 2/2 attendees and zero remaining places. Each student can see the session in the Member Area and leave it when desired.

### 5. Edit your training experience

As a logged-in student or instructor, open **Member Area → Edit Profile**. The form shows the current training experience, with Beginner, Intermediate and Advanced choices and an empty option. Select a different experience and click **Save Changes**. The application redirects to the Member Area and displays the updated value. Clearing the optional field displays `Not specified` on the dashboard.

Training experience is self-reported, not an instructor-awarded qualification, and does not determine group membership or permissions. Editing it does not change joined or teaching sessions. Anonymous users who visit `/accounts/profile/edit/` are redirected to the login page.

### 6. Verify ownership and validation

- As `instructor_demo`, open your session. Edit its capacity to 1 while both students are registered. Saving should be rejected. A capacity of 2 is valid.
- The instructor field is disabled on the edit form. Martial art names are also disabled on their edit form.
- As `instructor_demo2`, open the first instructor's session. Edit/delete controls should be hidden, and directly visiting its edit/delete URLs should not grant access (owner-filtered website views return 404).
- A martial art with related training sessions or curriculum items cannot be deleted through the website's delete view. This prevents accidental cascading deletion through that interface.
- As an ordinary student, open the API and confirm that read access works but creating or editing sessions is forbidden.
- As the owning instructor, generate an attendance report with the worker running. It should show the session title, capacity, number of registered students and places left.

## Applications and database design

The project contains five Django applications and five main application models. The project configuration package is `martial_arts_academy`.

| Application | Model | Responsibility |
| --- | --- | --- |
| `accounts` | `CustomUser` | Authentication, registration, profile editing, training experience, member dashboard and group assignment |
| `martial_arts` | `MartialArt` | Martial art catalogue, description, unique name, optional uploaded image and owner |
| `curriculum` | `CurriculumItem` | Named training items, descriptions, levels and related martial art |
| `events` | `Event` | Events, event type, date, location, optional guest, participating martial arts and owner |
| `training` | `TrainingSession` | Sessions, instructor, attendees, schedule, capacity, API and attendance report tasks |

`CustomUser` extends Django's `AbstractUser` and adds an optional `training_experience` choice field (Beginner, Intermediate, Advanced). The setting `AUTH_USER_MODEL` points to this model. The experience field can be changed through the authenticated profile editing view.

### Django administration

All five application models are registered in Django admin. Administrators can manage curriculum items through **Curriculum → Curriculum items**, including creating, editing and deleting records. The website continues to offer curriculum creation and browsing; instructor group permissions remain unchanged.

`accounts/admin.py` defines `CustomUserAdmin` as a subclass of Django’s `UserAdmin`, extending its existing `fieldsets` with a **Training** section for `training_experience` on the user edit page. The standard admin user creation form is unchanged.

On 4 December 2026, the admin curriculum creation workflow was verified by saving and reopening a Siu Nim Tao item, with editing fields and the Delete button visible. The Training section was verified with the existing Intermediate value displayed. Actual deletion and saving changes to existing records were not separately exercised in these checks. Neither admin configuration change requires a database migration.

### Relationships

```text
CustomUser   1 ---- * MartialArt       (owner, nullable)
CustomUser   1 ---- * Event            (owner, nullable)
MartialArt   1 ---- * CurriculumItem   (martial_art)
MartialArt   1 ---- * TrainingSession  (martial_art)
CustomUser   1 ---- * TrainingSession  (instructor)

Event           * ---- * MartialArt    (martial_arts)
TrainingSession * ---- * CustomUser    (attendees)
```

There are five application-level foreign keys and two many-to-many relationships. Martial art and event ownership fields use `SET_NULL`; curriculum and training session foreign keys use `CASCADE`. The website restricts deletion of martial arts with associated curriculum or training sessions, although this is a view-level restriction, not a database-level protected foreign key.

The `TrainingSession` model includes a minimum-capacity validator and two computed properties: `places_left` (capacity minus attendee count) and `is_full` (attendee count at least equal to capacity).

## Forms and validation

The application uses Django forms, ModelForms, form inheritance, customized labels, widgets, placeholders, help text and error messages.

| Concrete form | Purpose |
| --- | --- |
| `CustomUserCreationForm` | Registration and training experience |
| `CustomUserEditForm` | Update the current user's optional training experience only |
| `MartialArtCreateForm` | Create martial art, optionally upload image |
| `MartialArtEditForm` | Edit martial art; name disabled |
| `CurriculumItemCreateForm` | Create curriculum item |
| `EventCreateForm` | Create event; validate future/current date |
| `EventEditForm` | Edit event |
| `TrainingSessionForm` | Create training session |
| `TrainingSessionEditForm` | Edit session; instructor disabled |

Django's built-in login form is also used. The base martial art and event forms share configuration between create and edit forms.

`CustomUserEditForm` is a `ModelForm` with an explicit field list containing only `training_experience`. `CustomUserEditView` combines `LoginRequiredMixin` and `UpdateView`; its `get_object()` method returns `self.request.user`. No user ID is accepted through the profile editing URL. Successful updates redirect to the `member-dashboard` URL.

Validation examples:

- Unique martial art names and rejection of digits in names.
- Required event martial art selection and rejection of past event dates on creation.
- Training end time must be later than start time.
- Training capacity must be at least one and cannot be reduced below the current attendee count through the website or API.
- Instructor and owner values are assigned on the server when creating the corresponding records; irrelevant fields are excluded from forms.
- Delete confirmation pages and POST requests protect ordinary deletion and participation workflows.

The capacity and deletion checks described here apply to the implemented website/API interfaces. Direct database writes, admin operations and concurrent booking edge cases are outside these safeguards.

## REST API

The `training` application contains Django REST Framework generic class-based views, `TrainingSessionSerializer` and `IsInstructorOrReadOnly` permissions.

| Method | Endpoint | Access |
| --- | --- | --- |
| GET | `/api/training/` | Authenticated users |
| POST | `/api/training/` | Instructors and superusers |
| GET | `/api/training/<pk>/` | Authenticated users |
| PUT / PATCH | `/api/training/<pk>/` | Owning instructor or superuser |
| DELETE | `/api/training/<pk>/` | Owning instructor or superuser |

The browsable API can be used after logging in through the website in the same browser session. Session authentication requires the normal CSRF protection for unsafe requests. The instructor is read-only in the serializer and assigned from the authenticated user on creation. Attendee lists are not exposed by the serializer.

Example POST body (replace `martial_art` with an existing record's ID and choose a suitable date):

```json
{
  "title": "Karate Training",
  "martial_art": 1,
  "date": "2027-01-15",
  "start_time": "10:00:00",
  "end_time": "11:00:00",
  "capacity": 10,
  "description": "Kata and partner practice."
}
```

Typical responses: `200 OK` for reads/updates, `201 Created` for successful creation, `204 No Content` for successful deletion, `400 Bad Request` for validation errors and `403 Forbidden` for denied permissions with the current authentication configuration. Missing objects return `404 Not Found`.

## Asynchronous processing

Attendance reports use Celery with Redis as both message broker and result backend. The report summarizes registered students; it is not a record of actual physical attendance.

### 1. Configure Redis

Use a reachable Redis instance (for example, an existing Redis Cloud database or a locally running Redis instance). Obtain the connection URL from your provider. For local Redis without authentication the URL may be `redis://localhost:6379/0`. For an authenticated Redis service use the actual provider-supplied URL and credentials, e.g. `redis://default:PASSWORD@HOST:PORT/0` for a non-TLS service. Use the provider's appropriate TLS configuration when required; do not disable certificate validation to make a connection work. Avoid sending credentials over an untrusted connection.

In the configured PowerShell terminal, enter the URL without putting its literal value in command history:

```powershell
$env:REDIS_URL = [System.Net.NetworkCredential]::new('', (Read-Host 'Redis connection URL' -AsSecureString)).Password
```

Restart Django after changing the environment variable if it was already running. A presence check can be performed without printing credentials:

```powershell
if ($env:REDIS_URL) { 'REDIS_URL is configured' } else { 'REDIS_URL is missing' }
```

A configured URL does not itself prove connectivity. The Redis client can verify the connection without printing the URL:

```powershell
python -c "import os, redis; print(redis.Redis.from_url(os.environ['REDIS_URL']).ping())"
```

A successful ping returns `True`. A successful worker connection and completed task are the functional checks. The original development setup used Redis Cloud; the evaluator supplies their own accessible Redis URL (no personal cloud credentials are included).

### 2. Run two processes

Both processes must use the same project, database settings, Redis URL and Django secret key. To open another Windows PowerShell process inheriting the configured environment and working directory, you can run the following from the configured terminal before starting Django:

```powershell
Start-Process powershell.exe -WorkingDirectory (Get-Location).Path
```

In the new shell, activate `.venv` if necessary. Alternatively, open a second PyCharm terminal and set the same environment variables independently, using the same secret key rather than generating a different one. Do not print secret values for troubleshooting.

**Terminal 1 — Django:**

```powershell
python manage.py runserver
```

**Terminal 2 — Celery worker (Windows):**

```powershell
celery -A martial_arts_academy worker --loglevel=info --pool=solo
```

The `solo` pool is the configuration tested for local Windows development. The worker should register `training.tasks.generate_attendance_report`, connect to Redis and display `ready`. Leave both processes running.

For a clean-install test, stop the original project's Django server and Celery worker first. Do not run competing workers for different PostgreSQL databases on the same Redis queue. Ideally use a dedicated test broker/queue or ensure no old tasks are pending before reusing the existing development broker; do not flush a shared Redis database.

### 3. Generate an attendance report

Log in as the instructor who owns a training session, open its detail page and click **Generate Attendance Report**. If the task is still being processed, click **Refresh Report**. The report displays the session title, capacity, registered student count and available places.

```text
Django view -> Celery task -> Redis broker -> Celery worker -> PostgreSQL
Django view <- Redis result backend <- Celery worker
```

The view enqueues the task with `.delay()`, stores its ID in the user's Django session and retrieves its status/result through `AsyncResult`. The task uses the ORM to retrieve the training session and returns a JSON-compatible dictionary. Error messages are shown if the service is unavailable or a task fails; exceptions caught by the report views are logged using Python's `logging` module.

## Templates, static files and media

The project uses a shared `templates/base.html`, reusable header and footer partials, template inheritance, Django's built-in template tags and filters, and the custom `martial_art_image` filter. The martial arts list uses `truncatewords:30`; the detail page displays the complete description. The member dashboard uses `default` for unspecified training experience.

CSS in `static/css/styles.css` provides responsive layouts, wrapping navigation, a single-column mobile card layout and appropriately sized form fields and images. Text, password, email, number, date and time inputs, select elements and textareas share font, padding, box-sizing and maximum-width rules. Consistent input sizing was visually checked on the login, registration and training session forms. The profile editing template (`templates/accounts/profile_edit.html`) extends the shared base template and renders its ModelForm with `form.as_p`.

Bundled images are stored in `static/images/`. The Wing Tsun, Karate and Tai Chi images are selected by name when a martial art has no uploaded image; other names use the hero image as a fallback. Uploaded images take priority and are stored under `media/martial_arts/` via Django's `ImageField` and Pillow.

Uploaded media and the local environment are excluded from Git. In local development, Django serves media with `DEBUG=True`. For production, static files and persistent uploaded media need an appropriate serving/storage configuration; Django's development server is not intended for production.

## Security and error handling

- Django authentication, password hashing/validation and private dashboard access.
- Authenticated self-service profile editing: only the current user is selected, and only training experience is exposed by the form; usernames, email addresses, passwords, groups and permissions cannot be changed through this endpoint.
- Permission-aware management links and server-side authorization using `PermissionRequiredMixin`, `LoginRequiredMixin` and owner-filtered querysets.
- API role and object-level permissions; server-side instructor assignment; attendee lists excluded from API responses.
- CSRF middleware and tokens on relevant POST forms; ORM-based queries and default template escaping.
- Sensitive settings supplied through environment variables; debug mode defaults to off and allowed hosts are configurable.
- `.env` and uploaded media excluded from Git; `.env.example` contains placeholders only.
- Custom `404.html` and `500.html` pages and basic exception logging in report views.

### Verify custom error pages locally

Stop the development server and temporarily disable debugging:

```powershell
$env:DJANGO_DEBUG = "False"
python manage.py runserver --insecure
```

Visit <http://127.0.0.1:8000/nonexistent-page/> to see the custom 404 page. `--insecure` is used here solely to serve static assets during a local check; it must not be used in production. Uploaded media serving is not enabled by this flag.

Stop the development server with `Ctrl+C`. The custom 500 template can then be checked directly through Django's default error handler in the same terminal, without introducing an intentionally broken route:

```powershell
python manage.py shell
```

```python
from django.test import RequestFactory
from django.views.defaults import server_error
response = server_error(RequestFactory().get('/'))
print(response.status_code)
print(response.content.decode())
exit()
```

This should return status 500 and the custom template's HTML. It checks the handler/template rather than simulating a complete failing HTTP request. Restore `$env:DJANGO_DEBUG = "True"` when finished.

## Automated tests

The suite uses Django's built-in `TestCase`, `Client`, `reverse()` and standard assertions. Tests are organized by application under the root `tests/` package.

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --verbosity=2
```

| Test module | Tests | Coverage focus |
| --- | ---: | --- |
| `tests/accounts/test_views.py` | 2 | Registration and anonymous dashboard access |
| `tests/accounts/test_signals.py` | 1 | Automatic Students membership |
| `tests/training/test_models.py` | 3 | String representation, available places and full-session logic |
| `tests/training/test_forms.py` | 3 | Valid and invalid time ranges |
| `tests/training/test_views.py` | 4 | List template, joining, full session and leaving |
| `tests/training/test_api.py` | 3 | Authenticated read, student write denial, instructor creation |
| **Total** | **16** | |

All 16 tests passed in the development environment after the configuration improvements, in the separate clean installation on 4 December 2026 (19.251 seconds), and again in the original project after the profile editing and CSS improvements on the same day (18.325 seconds). Following the registration of `CurriculumItem` in admin and the extension of `UserAdmin`, the final regression run completed all 16 tests in 18.275 seconds with `OK` and no failures or errors. The admin additions were checked manually; the automated suite has no dedicated tests for them. Profile editing was manually checked for a successful update, dashboard display and anonymous login redirection; it does not have dedicated automated tests. The CSS changes were visually verified on the login, registration and training session forms. Django creates and destroys a separate temporary PostgreSQL test database; the configured PostgreSQL user needs database creation privileges. The tests do not require a live Celery worker or Redis connection. Stop unrelated workers before using a shared test environment. The suite does not measure percentage code coverage; the attendance-report workflow, ownership restrictions and capacity boundary behavior have also been manually checked.

## Deployment status

At this stage the application has been developed and tested locally using PostgreSQL and Redis Cloud. A public cloud deployment has not yet been verified. The repository's current configuration is intended for local execution and does not include a complete production static/media setup or production process definition.

A planned cloud deployment would use Northflank for the web and Celery worker processes, managed Redis, and Neon for PostgreSQL. Before publishing, the production configuration must provide a stable private secret key, `DEBUG=False`, explicit allowed hosts, appropriate HTTPS/CSRF settings, secure PostgreSQL/Redis connections, a production WSGI server (e.g. Gunicorn), static asset collection and serving, and persistent media handling. Apply migrations and recreate the documented groups and demo data in the production database. Run `python manage.py check --deploy` and verify the live site and asynchronous workflow.

No public deployment URL is claimed here. The local installation instructions above describe the current working setup; this section should be updated if a deployment is completed.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Missing `DJANGO_SECRET_KEY` / settings import error | Configure the key in the current terminal before running Django or Celery. |
| PostgreSQL reports no password or connection refused | Check that PostgreSQL is running and `POSTGRES_PASSWORD`, host, port, user and database name are set correctly. |
| Profile editing redirects to login | Sign in first; the profile editing page is restricted to the current authenticated user. |
| Form fields still have old styling | Force a browser refresh (Ctrl+F5) and check that the updated static CSS is being served. |
| Student cannot join a session | Check membership in the exact `Students` group, remaining places and whether the user already joined. |
| Instructor does not see add/edit/delete links | Verify the ten permissions, group membership and record ownership. |
| Attendance report service unavailable | Verify `REDIS_URL` is set in the Django terminal and the configured Redis endpoint is reachable. Restart Django after changing the variable. |
| Report stays pending | Verify that the Celery worker is running, connected to the same broker, uses the same database settings and has registered the task. Refresh the report page. |
| Report fails | Review Django and Celery terminal logs; redact secrets before sharing any output. |
| Uploaded image missing after cloning | Uploaded media is not tracked. Re-upload a local image, or use the bundled static fallbacks. |
| Custom error pages not displayed | Verify `DJANGO_DEBUG=False` and restart the server. |
| Test database permission error | Allow the PostgreSQL test user to create databases. Do not run tests against or delete a populated database manually. |

## Project structure

```text
martial_arts_academy_advanced/
├── accounts/                 # Custom user, registration, profile editing, dashboard, signals, admin
├── martial_arts/             # Catalogue, forms, ownership, template filter
├── curriculum/               # Curriculum models, creation, browsing and admin management
├── events/                   # Event management and filtering
├── training/                 # Scheduling, participation, API and Celery tasks
├── martial_arts_academy/      # Settings, root URLs, WSGI/ASGI and Celery app
├── static/
│   ├── css/
│   └── images/
├── templates/
│   ├── accounts/             # Login, registration, dashboard and profile edit
│   ├── common/
│   ├── curriculum/
│   ├── events/
│   ├── martial_arts/
│   ├── training/
│   ├── 404.html
│   ├── 500.html
│   ├── base.html
│   └── home.html
├── tests/
│   ├── accounts/
│   └── training/
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

`media/` is created locally when files are uploaded. Database migrations are included inside the applications. Virtual environments, local credentials and uploaded media are not included in the repository.
