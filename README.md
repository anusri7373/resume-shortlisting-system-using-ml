# AI Resume Shortlisting

A web application that uses machine learning to analyze resumes and match them with top MNC companies.

## Features

- 3D animated landing page
- Company selection from top 15 MNCs
- Resume upload and analysis
- ML/NLP-based resume parsing
- Visualization of company match scores
- PDF export of results

## Setup Instructions

### Backend Setup

1. Install Python dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Download the SpaCy model:
   ```
   python -m spacy download en_core_web_sm
   ```

3. Run the Flask backend:
   ```
   python app.py
   ```

### Frontend Setup

1. Install Node.js dependencies:
   ```
   npm install
   ```

2. Run the React development server:
   ```
   npm start
   ```

## Project Structure

- `/app.py` - Main Flask application
- `/frontend/src` - React frontend source code
- `/uploads` - Temporary storage for uploaded resumes
- `/requirements.txt` - Python dependencies

## Technologies Used

- **Frontend**: React, Three.js, React Three Fiber, Chart.js
- **Backend**: Flask, SpaCy, PyMuPDF, Transformers
- **ML/NLP**: BERT, SpaCy

## License

MIT