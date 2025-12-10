# How to Run the Resume Shortlisting Application

## Quick Start (Easiest Method)

### Option 1: Use the Batch File
1. **Double-click `START_SERVER.bat`** in the project root folder
2. Two command windows will open automatically
3. Wait for both servers to start
4. Your browser will open automatically to http://localhost:3000

### Option 2: Manual Start

#### Terminal 1 - Backend (Flask)
```bash
cd C:\Resume_shortliste-main
python app.py
```
Wait for: `Starting Flask server on port 5000...`

#### Terminal 2 - Frontend (React)
```bash
cd C:\Resume_shortliste-main\frontend
npm start
```
Or use the helper script:
```bash
cd C:\Resume_shortliste-main\frontend
start-dev.bat
```

## First Time Setup

### Backend Setup
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Frontend Setup
```bash
cd frontend
npm install
```

## Troubleshooting

### Webpack Dev Server Error (allowedHosts)
**Error:** `Invalid options object. Dev Server has been initialized using an options object that does not match the API schema. options.allowedHosts[0] should be a non-empty string.`

**Solution:** 
- Use `START_SERVER.bat` (it sets the environment variable automatically)
- Or manually set: `set DANGEROUSLY_DISABLE_HOST_CHECK=true` before running `npm start`
- Or use `frontend/start-dev.bat` which sets this automatically

### Port Already in Use
**Backend (Port 5000):**
```bash
python app.py 5001
```
Then update `frontend/package.json` line 47: `"proxy": "http://localhost:5001"`

**Frontend (Port 3000):**
- Press `Y` when prompted to use a different port
- Or close other React applications

### Python/Node Not Found
- Make sure Python 3.7+ is installed and in PATH
- Make sure Node.js is installed and in PATH
- Restart your terminal after installation

### NLP Model Not Found
```bash
python -m spacy download en_core_web_sm
```

## What Should Be Running

You need **TWO** terminal windows:
1. **Backend**: Flask server on http://localhost:5000
2. **Frontend**: React server on http://localhost:3000

**Always access the app via:** http://localhost:3000

## Stopping the Servers

Press `Ctrl + C` in each terminal window, or simply close the windows.

## Login Credentials

- **Email:** hr@company.com
- **Password:** hr123

Or:

- **Email:** admin@company.com  
- **Password:** admin123

