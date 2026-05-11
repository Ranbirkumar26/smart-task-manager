# Smart Task Manager

A Python-based web application built for the Sankar Group internship assignment. It covers user authentication, a full REST API for task management, PostgreSQL persistence, Pandas/NumPy analytics, real-time WebSocket notifications, and a clean responsive frontend.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Flask |
| Database | PostgreSQL |
| ORM | Flask-SQLAlchemy |
| Auth | Flask-Login, Werkzeug |
| Analytics | Pandas, NumPy |
| Real-time | Flask-SocketIO (WebSockets) |
| Frontend | HTML5, CSS3, Vanilla JS |

---

## Project Structure

```
smart_task_manager/
├── app.py                  # Application entry point & factory
├── extensions.py           # Shared Flask extensions (db, login_manager, socketio)
├── requirements.txt        # Python dependencies
├── schema.sql              # PostgreSQL schema (standalone)
├── .env.example            # Environment variable template
│
├── models/
│   ├── __init__.py
│   ├── user.py             # User model
│   └── task.py             # Task model
│
├── routes/
│   ├── __init__.py
│   ├── auth.py             # Register / Login / Logout
│   ├── tasks.py            # Task CRUD REST API + Dashboard
│   └── analytics.py        # Pandas & NumPy analytics endpoint
│
├── utils/
│   └── socket_events.py    # WebSocket connect/disconnect handlers
│
├── templates/
│   ├── base.html           # Shared layout
│   ├── register.html
│   ├── login.html
│   └── dashboard.html      # Main UI (tasks + analytics + real-time)
│
└── static/
    ├── css/style.css       # Responsive stylesheet
    └── js/dashboard.js     # Frontend logic & WebSocket client
```

---

## Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/smart-task-manager.git
cd smart-task-manager
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up PostgreSQL

Make sure PostgreSQL is running on your machine, then:

```bash
# Create the database
psql -U postgres -c "CREATE DATABASE task_manager;"

# Apply the schema
psql -U postgres -d task_manager -f schema.sql
```

### 5. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your actual values:

```
SECRET_KEY=change-this-to-a-random-string
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/task_manager
```

### 6. Run the Application

```bash
python app.py
```

Open your browser and go to `http://localhost:5000`.

Flask-SQLAlchemy will automatically create the tables on first run if they don't already exist.

---

## REST API Reference

All task endpoints require the user to be logged in (session-based auth).

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Log in |
| GET | `/auth/logout` | Log out |

**Register / Login JSON body:**
```json
{
  "username": "john",
  "email": "john@example.com",
  "password": "secret123"
}
```

---

### Tasks

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/tasks` | Get all tasks for current user |
| POST | `/api/tasks` | Create a new task |
| GET | `/api/tasks/<id>` | Get a single task |
| PUT | `/api/tasks/<id>` | Update a task |
| DELETE | `/api/tasks/<id>` | Delete a task |

**Optional query parameters for GET /api/tasks:**
- `?status=pending` — filter by status (`pending`, `in_progress`, `completed`)
- `?priority=high` — filter by priority (`low`, `medium`, `high`)

**Task JSON body (POST / PUT):**
```json
{
  "title": "Fix login bug",
  "description": "The redirect after login is broken",
  "priority": "high",
  "status": "in_progress"
}
```

**Task object returned:**
```json
{
  "id": 1,
  "title": "Fix login bug",
  "description": "The redirect after login is broken",
  "priority": "high",
  "status": "in_progress",
  "created_at": "2025-01-15T10:30:00",
  "updated_at": "2025-01-15T11:00:00",
  "user_id": 1
}
```

---

### Analytics

| Method | Endpoint | Description |
|---|---|---|
| GET | `/analytics/summary` | Get task analytics for current user |

**Response:**
```json
{
  "total_tasks": 10,
  "completed_tasks": 4,
  "pending_tasks": 5,
  "in_progress_tasks": 1,
  "completion_percentage": 40.0,
  "priority_breakdown": { "low": 3, "medium": 5, "high": 2 },
  "average_tasks_per_priority": 3.33
}
```

---

## WebSocket Events

The frontend connects via Socket.IO. All events are scoped to the logged-in user's personal room so no data leaks between users.

| Event (Server → Client) | Payload | Description |
|---|---|---|
| `connected` | `{ message, user_id }` | Fired on successful connection |
| `task_created` | Task object | Fired when a new task is added |
| `task_updated` | Task object | Fired when a task is modified |
| `task_deleted` | `{ id }` | Fired when a task is deleted |

---

## Database Schema

Two tables: `users` and `tasks`.

```sql
users  (id, username, email, password_hash, created_at)
tasks  (id, title, description, priority, status, created_at, updated_at, user_id → users.id)
```

See `schema.sql` for the full definition including indexes and the `updated_at` trigger.

---

## Evaluation Coverage

| Criteria | Implementation |
|---|---|
| Flask & REST APIs (25) | Full CRUD via `/api/tasks`, auth via `/auth/*` |
| PostgreSQL Integration (20) | SQLAlchemy ORM + raw `schema.sql` with indexes |
| Code Quality (20) | Blueprints, extensions, separation of concerns |
| Pandas & NumPy Usage (15) | `/analytics/summary` uses DataFrame + np.round/mean |
| WebSocket Feature (10) | Flask-SocketIO with per-user rooms |
| Frontend UI (10) | Responsive dashboard with live updates |

---

## Notes

- Passwords are hashed using Werkzeug's `generate_password_hash` (PBKDF2-SHA256). Plain-text passwords are never stored.
- WebSocket events are emitted server-side in the same request that modifies the database, so clients always receive consistent data.
- The analytics module deliberately uses both Pandas (DataFrame, value_counts) and NumPy (np.array, np.mean, np.round) as required.
