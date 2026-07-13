# Trekking App
A comprehensive Trekking Management Application using Flask (Backend) and Vue 3 (Frontend).

---

## 🛠️ First Time Setup
Follow these steps if you have just cloned the repository and are setting it up for the first time.

### 1. Prerequisites
- **Python 3.10+** installed.
- **Node.js & npm** installed.
- **WSL (Windows Subsystem for Linux)** with Ubuntu installed (to run Redis).
- **Redis** installed inside WSL (`sudo apt update && sudo apt install redis-server`).

### 2. Backend Setup
Open a terminal in the `backend/` directory and run:
```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install all required Python packages
pip install -r requirements.txt
```

### 3. Frontend Setup
Open a new terminal in the `frontend/` directory and run:
```bash
# Install all required Node packages
npm install
```

---

## 🚀 Running the App (Second Time Onwards)
Whenever you want to run the application again, you need to start 4 separate services. Open 4 separate terminal windows to do this:

### Terminal 1: Start Redis (Inside WSL)
Redis acts as our message broker for background jobs. 
Open your **WSL Ubuntu** terminal and run:
```bash
sudo service redis-server start
```
*(You can verify it's running by typing `redis-cli ping` which should return `PONG`)*

### Terminal 2: Start the Flask API
Open a **Windows** terminal, navigate to the `backend/` directory, activate your virtual environment, and run:
```bash
cd backend
venv\Scripts\activate
python app.py
```

### Terminal 3: Start the Celery Worker (Background Jobs)
Open another **Windows** terminal, navigate to the `backend/` directory, activate your virtual environment, and run:
```bash
cd backend
venv\Scripts\activate
celery -A app.celery worker --loglevel=info --pool=solo
```



### Terminal 4: Start the Vue Frontend
Open a **Windows** terminal, navigate to the `frontend/` directory, and run:
```bash
cd frontend
npm run dev
```

### Terminal 5: Start the Celery Beat (Background Scheduler)
Open another **Windows** terminal, navigate to the `backend/` directory, activate your virtual environment, and run:
```bash
cd backend
venv\Scripts\activate
celery -A app.celery beat --loglevel=info
```

---

## 🐛 Troubleshooting
- **Celery Worker Fails to Start (`ConnectionError`)**: This means Redis is not running in WSL. Go back to Terminal 1 and ensure it's started.
- **Background Jobs are queued but not executing**: Make sure your Celery Worker (Terminal 3) is running.
- **Scheduled Reminders/Reports aren't triggering automatically**: You need to run a 5th terminal for the scheduler: `celery -A app.celery beat --loglevel=info` (inside the backend folder).
