# How to Run the Resume Shortlisting Application

## Prerequisites
- Python 3.7 or higher installed
- Node.js and npm installed
- All dependencies installed (see setup steps below)

## Quick Start (Windows)

### Option 1: Use the Batch File (Easiest)
1. Double-click `START_SERVER.bat` in the project root folder
2. Two command windows will open - one for backend, one for frontend
3. Wait for both servers to start (you'll see "Running on http://..." messages)
4. Open your browser and go to: **http://localhost:3000**

### Option 2: Manual Start (Step by Step)

#### Step 1: Open First Terminal/Command Prompt
1. Open Command Prompt or PowerShell
2. Navigate to the project folder:
   ```
   cd C:\Resume_shortliste-main
   ```

#### Step 2: Start Backend Server (Flask)
1. Make sure you're in the project root folder
2. Run the Flask backend:
   ```
   python app.py
   ```
3. You should see:
   ```
   * Running on http://127.0.0.1:5000
   * Debug mode: on
   ```
4. **Keep this terminal window open** - don't close it!

#### Step 3: Open Second Terminal/Command Prompt
1. Open a **NEW** Command Prompt or PowerShell window
2. Navigate to the frontend folder:
   ```
   cd C:\Resume_shortliste-main\frontend
   ```

#### Step 4: Start Frontend Server (React)
1. Make sure you're in the `frontend` folder
2. Start the React development server:
   ```
   npm start
   ```
3. Wait for it to compile (this may take 30-60 seconds)
4. Your browser should automatically open to **http://localhost:3000**
5. If it doesn't open automatically, manually go to: **http://localhost:3000**
6. **Keep this terminal window open** - don't close it!

## Setup Instructions (First Time Only)

### Backend Setup
1. Open Command Prompt in the project root folder
2. Install Python dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Download the SpaCy language model:
   ```
   python -m spacy download en_core_web_sm
   ```

### Frontend Setup
1. Open Command Prompt in the `frontend` folder
2. Install Node.js dependencies:
   ```
   npm install
   ```

## Troubleshooting

### Port Already in Use Error
- If you see "Port 5000 is already in use":
  - Find and close any other Python processes using port 5000
  - Or change the port in `app.py` line 249: `app.run(debug=True, port=5001)`
  - Then update `package.json` line 47: `"proxy": "http://localhost:5001"`

- If you see "Port 3000 is already in use":
  - Close any other React applications
  - Or press `Y` when prompted to use a different port

### Backend Not Starting
- Make sure Python is installed: `python --version`
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Check if port 5000 is available

### Frontend Not Starting
- Make sure Node.js is installed: `node --version`
- Make sure npm is installed: `npm --version`
- Make sure you're in the `frontend` folder when running `npm start`
- Try deleting `node_modules` folder and running `npm install` again

### Connection Refused Error
- Make sure BOTH servers are running (backend on port 5000, frontend on port 3000)
- Wait a few seconds after starting - servers need time to initialize
- Try refreshing the browser
- Check that no firewall is blocking the ports

## What Should Be Running

You should have **TWO** terminal windows open:
1. **Backend Terminal**: Shows Flask server running on port 5000
2. **Frontend Terminal**: Shows React server running on port 3000

## Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000 (for API calls only)

**Always use http://localhost:3000 in your browser!**

## Stopping the Servers

To stop the servers:
- Press `Ctrl + C` in each terminal window
- Or simply close the terminal windows

