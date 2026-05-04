# Full-Stack Todo App (React + Vite + FastAPI + MongoDB)

A simple yet functional full-stack todo application built with modern web technologies.

## Tech Stack

*   **Frontend:** React, Vite
*   **Backend:** FastAPI, Uvicorn
*   **Database:** MongoDB (via MongoEngine)
*   **Styling:** CSS

## Prerequisites

*   **Node.js and npm:** (or yarn) installed on your system.
*   **Python 3.7+:** installed on your system.
*   **MongoDB:** installed and running locally, or accessible remotely.

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-directory>
```

### 2. Backend Setup (FastAPI + MongoDB)

Navigate to the backend directory:

```bash
cd backend
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables:

*   Create a `.env` file in the `backend/` directory by copying `.env.example`:
    ```bash
    cp .env.example .env
    ```
*   Edit the `.env` file to match your MongoDB connection details (if different from default):
    ```
    MONGO_URI=mongodb://localhost:27017/
    DB_NAME=todo_db
    PORT=8000
    ```

Start the backend server:

```bash
# Using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Or if you have the PORT set in .env and want to use the script
# python main.py
```

The API will be available at `http://localhost:8000`. You can access the interactive API documentation at `http://localhost:8000/docs`.

### 3. Frontend Setup (React + Vite)

Navigate to the frontend directory:

```bash
cd ../frontend
```

Install Node.js dependencies:

```bash
npm install
```

Configure environment variables:

*   Create a `.env` file in the `frontend/` directory by copying `.env.example`:
    ```bash
    cp .env.example .env
    ```
*   Edit the `.env` file to ensure `VITE_API_URL` points to your running backend API (default is `http://localhost:8000`):
    ```
    VITE_API_URL=http://localhost:8000
    ```

Start the frontend development server:

```bash
npm run dev
```

The frontend application will be available at the URL provided by Vite (usually `http://localhost:5173`).

## Running the Application

1.  Ensure your MongoDB server is running.
2.  Start the backend server (as described in step 2).
3.  Start the frontend development server (as described in step 3).

Open your browser to the frontend URL. You should see the Todo application.

## Environment Variables

*   **Backend (`backend/.env`):**
    *   `MONGO_URI`: The connection string for your MongoDB instance.
    *   `DB_NAME`: The name of the database to use for storing todos.
    *   `PORT`: The port the FastAPI server will run on (defaults to 8000).

*   **Frontend (`frontend/.env`):**
    *   `VITE_API_URL`: The base URL of your backend API. This is crucial for the frontend to communicate with the backend.

## Common Errors and Fixes

*   **Connection Refused (Frontend to Backend):**
    *   Ensure the backend server is running.
    *   Verify that `VITE_API_URL` in `frontend/.env` matches the backend's host and port.
*   **Connection Refused (Backend to MongoDB):**
    *   Ensure your MongoDB server is running.
    *   Check that `MONGO_URI` in `backend/.env` is correct.
*   **CORS Errors:**
    *   For development, the backend is configured to allow all origins (`"*"`). If you encounter CORS issues, double-check the `origins` list in `backend/main.py` and ensure it includes your frontend's URL in production.
*   **Database Errors (e.g., `Database error: ...`):**
    *   Check MongoDB connection string and ensure the database/collections exist or can be created.
    *   Review the MongoDB logs for more specific error messages.
*   **`npm install` or `pip install` fails:**
    *   Ensure you have a stable internet connection.
    *   Check for compatibility issues with your Node.js or Python versions.
    *   Try clearing the cache (`npm cache clean --force` or `pip cache purge`).
