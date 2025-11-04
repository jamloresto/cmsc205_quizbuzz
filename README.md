

# QuizBuzz – Real-Time Classroom Buzzer System
 
QuizBuzz is a **real-time, centralized quiz buzzer system** built with **FastAPI**, **WebSockets**, and **HTTP**.

It allows a **teacher (host)** to control a quiz session and multiple **student clients** to join via web browsers and “buzz in” their answers.

The **central server** ensures fair play by recording the **earliest valid press**, synchronizing messages, and persisting events in a **SQLite database** with checksum verification.
 

## Project Overview
### Key Features
-  **Centralized architecture**
	- All messages (buzzes, status updates, broadcasts) pass through a single WebSocket + HTTP server.
-  **Real-time communication**
	- Uses FastAPI’s built-in WebSocket support for live interaction between teacher and students.
-  **Reliable event handling**
	- Includes message acknowledgment, timestamp comparison, and connection heartbeats.
-  **Persistence and integrity**
	- Logs every buzzer event with timestamps and SHA-256 checksum for verification.
-  **Modular design**
	- Codebase is split into clear modules: HTTP routes, WebSocket routes, state management, database, and utilities.

## Architecture
![Quizbuzz architechture](https://i.ibb.co/7xSnNpBC/quizbuzz-1.png)

**Flow of Events:**

1. Clients connect to the central WebSocket server.

2. When a student presses the buzzer:

	- The message (with timestamp and message ID) is sent to the server.

	- The server compares timestamps and accepts the earliest valid press.

3. The result is **broadcast** to all clients.

4. Events are persisted in the database for audit and replay.

## Tech Stack
|Layer|Technology  |
|--|--|
| **Backend Framework** | [FastAPI](https://fastapi.tiangolo.com/) |
|**WebSocket Engine** | FastAPI’s native WebSocket |
| **Database** | SQLite (via `aiosqlite`) |
| **Runtime** | Python 3.9+ |
| **Frontend Clients** | Simple HTML + JavaScript (teacher.html, student.html) |

## Project Structure

quizbuzz/
├─ app/
│ ├─ init.py
│ ├─ main.py # FastAPI app initialization
│ ├─ config.py # Configuration and constants
│ ├─ utils.py # Helper functions (checksum, broadcast, etc.)
│ ├─ db.py # SQLite initialization and persistence
│ ├─ state.py # In-memory room and client state
│ ├─ schemas.py # Pydantic request/response models
│ ├─ http_routes.py # REST endpoints (room creation, join, lock, etc.)
│ └─ ws_routes.py # WebSocket handling for live quiz sessions
├─ requirements.txt
└─ run.py # Uvicorn entrypoint

Here's a Python example:

## Requirements
### Prerequisites
-  **Python** ≥ 3.9
-  **Pip** ≥ 21.0
- (Optional) **Virtual Environment** for isolation

## Installation & Setup
### 1. Clone the repository
    ```bash
		git clone https://github.com/jamloresto/cmsc205_quizbuzz.git
    cd quizbuzz
		```
### 2. Create a virtual environment
    ```bash
		python -m venv .venv
    # Activate
    # Windows:
	    source .venv/Scripts/activate
	  # macOS/Linux:
		  source .venv/bin/activate
		```
### 3. Install dependencies
    ```bash
		pip install -r requirements.txt
		```
### 4. Initialize database
The database is automatically created on startup (quizbuzz.db).
If you want to reset it: `rm quizbuzz.db`

## Running the Server
Development mode (auto-reload)
		```bash
    python run.py
		```
or manually with Uvicorn:
		```bash
    uvicorn app.main:app --reload
		```
  The server runs by default at: `http://localhost:8000`
 
## Testing the System
### 1. Teacher Client
- Open teacher.html in your browser.
- Create a room via HTTP:
`POST /rooms → body: { "room_code": "ABC123", "teacher_id": "t-001" }`
- Connect the teacher WebSocket:
`ws://localhost:8000/ws/ABC123?role=teacher&clientId=t-001`
- Start a round:
`POST /rooms/ABC123/start`
### 2. Student Clients
- Open multiple copies of student.html and connect with:
`ws://localhost:8000/ws/ABC123?role=student&clientId=s-001`
- Each student can press **BUZZ!** — the first press wins and is broadcast to all.

## Example API Endpoints
| Method | Endpoint | Description|
|--|--|--|
| `POST` | `/rooms` | Create a quiz room |
| `POST` | `/rooms/{code}/join` | Join a room as teacher/student |
| `POST` | `/rooms/{code}/start` | Start accepting buzzes |
| `POST` | `/rooms/{code}/lock` | Lock current round |
| `GET` | `/rooms/{code}/state` | Fetch current room state |


## WebSocket Messages
| Type | Direction | Description |
|--|--|--|
| `buzz` | Client → Server | Student pressed buzzer |
| `winner` | Server → All | Announces earliest valid press |
| `late` | Server → Student | Buzzer pressed too late |
| `round_open` | Server → All | Start of new question |
| `round_locked` | Server → All | Buzzing disabled |
| `ack` | Server → Client | Message acknowledgment |
| `ping/pong` | Bidirectional | Heartbeat messages |


## Troubleshooting
| Issue | Fix |
|--|--|
| Port 8000 already in use | Run `uvicorn app.main:app --port 8080 --reload` |
| No response on WS | Ensure CORS allows your origin (`config.py`) |
| Database not updating | Check `quizbuzz.db` permissions or reinitialize |
| Late messages | Verify both server and client clocks; server uses server timestamp for fairness |


## License

This project is released under the **MIT License**.  
You are free to use, modify, and distribute it for educational or non-commercial projects.


## Author

Developed by **Just Modulate and Kommunicate**  
Part of the **CMSC 205 Requirement**

> _“Fast answers, fair play, real-time learning — that’s QuizBuzz.”_