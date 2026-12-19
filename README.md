# Job Tracker

A web app to track job applications from "applied" to "offer". Built with a Python FastAPI backend, a SQLite database and a simple web page.

I built it while job hunting, because I was tracking my own applications in a messy spreadsheet.

## Features

- Add a job application (company, role)
- See all your applications in one list
- Change a job's status: applied, interview, offer, rejected
- Delete a job
- Data is stored in a database, so it stays after a restart
- Clear error messages (for example, 404 when a job doesn't exist)
- Interactive API docs at `/docs`

**In progress:** signup and login, so each user sees only their own jobs.


## STATUS CODES
 200-. success
 400-> bad input 
 401 -> not logged in
 404-> not found(not yours)
 422-> FASTAPIs own validation error
## Tech stack

| Part | Technology |
|---|---|
| Language | Python 3.12 |
| Backend framework | FastAPI |
| Database | SQLite |
| Database toolkit | SQLAlchemy |
| Data validation | Pydantic |
| Frontend | HTML, CSS and JavaScript (fetch API) |

## Screenshots

![Job Tracker web page](docs/screenshot-app.png)

![API docs](docs/screenshot-docs.png)

## Run it on your computer

1. Clone the repository and go into the folder:
   ```
   git clone https://github.com/YOUR-USERNAME/job-tracker.git
   cd job-tracker
   ```
2. Create and activate a virtual environment (Windows PowerShell):
   ```
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install the packages:
   ```
   pip install -r requirements.txt
   ```
4. Start the server:
   ```
   python -m fastapi dev main.py
   ```
5. Open the app at http://127.0.0.1:8000/app and the API docs at http://127.0.0.1:8000/docs

## API endpoints

| Method | Path | What it does |
|---|---|---|
| GET | `/jobs` | List all jobs |
| POST | `/jobs` | Add a new job |
| PUT | `/jobs/{id}` | Update a job's status |
| DELETE | `/jobs/{id}` | Delete a job |
| GET | `/app` | The web page |

## Project structure

```
job-tracker/
├── main.py            # API, database models and endpoints
├── index.html         # Web page
├── requirements.txt   # Python packages
├── docs/              # Screenshots
└── README.md
```

## Progress log

**Day 1 - Setup and first API**
- Set up the project folder, virtual environment and FastAPI
- Built the first endpoints and learned GET and POST
- Fixed my first errors (import typo, environment not active)

**Day 2 - Database and full CRUD**
- Added SQLite and SQLAlchemy, so jobs survive a restart
- Added update (PUT) and delete (DELETE) endpoints with 404 handling
- Built the web page that talks to the API

**Day 3 - Putting it on GitHub**
- Added the README, requirements file and screenshots
- Pushed the project to GitHub

**Next - Day 4: Login and signup**
- Password hashing, JWT tokens, and per-user job lists

## Roadmap

- [x] CRUD API with database
- [x] Web page
- [ ] Signup and login (hashed passwords, JWT)
- [ ] Each user sees only their own jobs
- [ ] Deploy online with PostgreSQL
- [ ] Notes and interview dates for each job
- [ ] Dashboard with counts of applied, interview and offer

## What I learned

- How a request flows from the browser through the API to the database and back
- The difference between GET, POST, PUT and DELETE
- Why data is validated with Pydantic and why missing records return a 404
- How to read an error message and fix it

## Author

**YOUR NAME**
[LinkedIn](https://linkedin.com/in/your-link) · [GitHub](https://github.com/YOUR-USERNAME) · your-email@example.com


1. create_all. Your two sentences contradict each other. The correct version is that create_all checks whether each table exists and creates only the missing ones. If a table is already there, it skips it and never changes it. That's why your old jobs table stayed without user_id.

2. Migration. This one is right. Each change to the database structure is saved in a numbered file, and a tool runs those files in order to bring the live database up to date.

BASELINE MIGRATION-alembic 
Why it contains only pass

The baseline doesn't need to create or change anything. The tables already exist in Neon. Its only job is to put a version number in the alembic_version table, so Alembic knows where the history begins. If it tried to create the tables again, it would crash, because they exist.

Why we need it

Without a baseline, Alembic wouldn't know whether your database is empty or already built. With one, a new migration like "add notes" knows exactly which version it's applied on top of.

Interview answer

"A baseline migration marks the current state of an existing database as the starting version, without changing anything, so future schema changes are tracked from there."

if wee need to addcolumn for existing TABLE:
'''upgrade() is what runs when you apply the migration. Here it adds two columns to the jobs table.
downgrade() is the undo. It removes those two columns again, in case you need to go back.
nullable=True means existing jobs keep working,
 and their new fields are simply empty. A required column would fail on the rows you already have.'''


 STATUS UPDATE/JOB UPDATE Function:
 exclude_unset=True. This is the key idea. model_dump(exclude_unset=True) returns only the fields the client actually sent. Compare two requests:

{"notes": "Call HR"} gives {"notes": "Call HR"}, and the other fields stay untouched.
{"notes": null} gives {"notes": None}, which clears the note.

setattr(job, field, value). This sets an attribute whose name is in a variable. setattr(job, "notes", "Call HR") does exactly what job.notes = "Call HR"