# DSA Sorting Visualizer

A web application to visualize the execution of various sorting algorithms.

## Tech Stack

*   **Frontend:** React, Vite
*   **Backend:** Node.js (for streaming visualization data), Python (FastAPI for API)
*   **Database:** SQLite (not used for visualization data, but included for potential future features)

## Prerequisites

*   **Node.js and npm:** Installed on your system.
*   **Python 3.7+:** Installed on your system.
*   **pip:** Python's package installer.

## Setup and Running

### 1. Clone the Repository

```bash
git clone <repository-url>
cd dsa-sorting-visualizer
```

### 2. Backend Setup

Navigate to the backend directory and install dependencies:

```bash
cd backend
pip install -r requirements.txt
```

Create a `.env` file by copying `.env.example` and filling in any necessary values (though none are strictly required for this basic setup):

```bash
cp .env.example .env
```

Run the backend server:

```bash
python -m uvicorn main:app --reload --port 8000
```

This will start the backend API on `http://localhost:8000`.

### 3. Frontend Setup

Navigate to the frontend directory and install dependencies:

```bash
cd ../frontend
npm install
```

Create a `.env` file if you need to override the default API URL (e.g., if your backend is running on a different port or host). Copy `.env.example` (if it existed, though Vite uses `import.meta.env` directly and we've set a default in `App.jsx`):

```bash
# No .env.example for Vite by default, but you can create .env
# Example .env file content:
VITE_API_URL=http://localhost:8000
```

Run the frontend development server:

```bash
npm run dev
```

This will typically start the frontend on `http://localhost:5173`.

### 4. Access the Application

Open your web browser and navigate to the frontend development server address (usually `http://localhost:5173`).

## Environment Variables

*   **`PORT` (Backend):** The port the backend server will run on. Defaults to `8000`.
*   **`DATABASE_URL` (Backend):** The connection string for the SQLite database. Defaults to `sqlite:///./database.db`.
*   **`VITE_API_URL` (Frontend):** The URL of the backend API. Defaults to `http://localhost:8000`.

## How to Use

1.  **Select Algorithm:** Choose the sorting algorithm you want to visualize from the dropdown.
2.  **Adjust Array Size:** Change the number of elements in the array using the input field.
3.  **Adjust Speed:** Control the animation speed (in milliseconds per step) using the input field.
4.  **New Array:** Click the "New Array" button to generate a new random array of the current size.
5.  **Visualize Sort:** Click the "Visualize Sort" button to start the sorting process and see the algorithm in action.

## Common Errors and Fixes

*   **Backend Not Running:** Ensure you have installed backend dependencies (`pip install -r requirements.txt`) and are running the server (`python -m uvicorn main:app --reload --port 8000`). Check the terminal for any error messages.
*   **Frontend Not Connecting to Backend:** Verify that the `VITE_API_URL` in your frontend environment (or the default `http://localhost:8000`) matches the address and port your backend is running on. Ensure no firewall is blocking the connection.
*   **CORS Errors:** The backend is configured to allow all origins (`"*"`) in development. If you encounter CORS issues, double-check the `allow_origins` setting in `backend/main.py`.
*   **Dependency Issues:** If you encounter issues after cloning, try deleting `node_modules` (frontend) or reinstalling backend dependencies.

