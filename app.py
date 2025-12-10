from flask import Flask, request, jsonify, render_template, send_from_directory, session
from flask_cors import CORS
import os
import json
import sys
import atexit
import signal
import traceback
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
import fitz  # PyMuPDF
import docx
import spacy

# Import database module
try:
    from database import (
        init_database, seed_default_data, get_company_profiles,
        get_user_by_email, save_resume_analysis, create_upload_record
    )
    DATABASE_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  WARNING: Database module not available: {e}")
    DATABASE_AVAILABLE = False

app = Flask(__name__, static_folder='frontend/public', static_url_path='')
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production-' + os.urandom(32).hex())

# Configure session for cross-origin requests
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS

# Configure CORS with proper credentials support
CORS(app, 
     supports_credentials=True,
     origins=['http://localhost:3000', 'http://127.0.0.1:3000', 'http://localhost:3002', 'http://127.0.0.1:3002'],
     allow_headers=['Content-Type', 'Authorization'],
     methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])

# Initialize database
if DATABASE_AVAILABLE:
    try:
        init_database()
        seed_default_data()
        print("✓ Database initialized and seeded")
    except Exception as e:
        print(f"⚠️  WARNING: Database initialization failed: {e}")
        print("   Continuing with in-memory data...")
        traceback.print_exc()

# Load NLP model with error handling
try:
    nlp = spacy.load("en_core_web_sm")
    print("✓ NLP model loaded successfully")
except OSError as e:
    print(f"❌ ERROR: SpaCy model 'en_core_web_sm' not found!")
    print(f"Please install it by running: python -m spacy download en_core_web_sm")
    print(f"Error details: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ ERROR loading NLP model: {e}")
    traceback.print_exc()
    sys.exit(1)

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'docx'}
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Fallback company profiles (used if database is not available)
FALLBACK_COMPANY_PROFILES = {
    'Google': ['machine learning', 'python', 'tensorflow', 'cloud', 'algorithms', 'data structures', 'distributed systems'],
    'Microsoft': ['azure', 'cloud', 'c#', '.net', 'sql', 'windows', 'office'],
    'Amazon': ['aws', 'cloud', 'java', 'distributed systems', 'algorithms', 'scalability', 'microservices'],
    'TCS': ['java', 'j2ee', 'spring', 'hibernate', 'sql', 'agile', 'banking'],
    'Infosys': ['java', 'oracle', 'sap', 'erp', 'banking', 'healthcare', 'retail'],
    'Wipro': ['java', 'oracle', 'sap', 'testing', 'automation', 'devops', 'cloud'],
    'Accenture': ['consulting', 'strategy', 'cloud', 'digital', 'analytics', 'ai', 'blockchain'],
    'IBM': ['watson', 'cloud', 'java', 'analytics', 'mainframe', 'consulting', 'security'],
    'Deloitte': ['consulting', 'audit', 'tax', 'risk', 'advisory', 'finance', 'analytics'],
    'Oracle': ['database', 'sql', 'plsql', 'java', 'cloud', 'erp', 'middleware'],
    'Capgemini': ['java', 'sap', 'cloud', 'testing', 'devops', 'agile', 'digital'],
    'Cognizant': ['healthcare', 'banking', 'java', 'analytics', 'cloud', 'testing', 'consulting'],
    'HP': ['hardware', 'software', 'cloud', 'security', 'networking', 'storage', 'printing'],
    'HCL': ['engineering', 'infrastructure', 'application', 'digital', 'iot', 'cloud', 'cybersecurity'],
    'Adobe': ['creative', 'design', 'marketing', 'analytics', 'cloud', 'digital', 'experience']
}

def get_company_profiles_dict():
    """Get company profiles from database or fallback"""
    if DATABASE_AVAILABLE:
        try:
            return get_company_profiles()
        except Exception as e:
            print(f"⚠️  Error loading companies from database: {e}")
            return FALLBACK_COMPANY_PROFILES
    return FALLBACK_COMPANY_PROFILES

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(file_path):
    """Extract text from PDF file with proper error handling"""
    text = ""
    try:
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text()
        doc.close()
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        traceback.print_exc()
        raise ValueError(f"Failed to extract text from PDF: {str(e)}")
    return text

def extract_text_from_docx(file_path):
    """Extract text from DOCX file with proper error handling"""
    text = ""
    try:
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error extracting text from DOCX: {e}")
        traceback.print_exc()
        raise ValueError(f"Failed to extract text from DOCX: {str(e)}")
    return text

def analyze_resume(text):
    doc = nlp(text)
    
    # Extract skills (this is a simple approach, can be enhanced)
    skills = []
    for token in doc:
        if token.pos_ in ["NOUN", "PROPN"] and len(token.text) > 2:
            skills.append(token.text.lower())
    
    # Extract education (simple approach)
    education = []
    education_keywords = ["bachelor", "master", "phd", "degree", "university", "college", "school"]
    for sent in doc.sents:
        if any(keyword in sent.text.lower() for keyword in education_keywords):
            education.append(sent.text)
    
    # Extract experience (simple approach)
    experience = []
    experience_keywords = ["experience", "work", "job", "position", "role", "company"]
    for sent in doc.sents:
        if any(keyword in sent.text.lower() for keyword in experience_keywords):
            experience.append(sent.text)
    
    # Extract all keywords for matching
    all_keywords = set(skills)
    for sent in doc.sents:
        for token in sent:
            if token.pos_ in ["NOUN", "PROPN", "ADJ"] and len(token.text) > 2:
                all_keywords.add(token.text.lower())
    
    return {
        "skills": list(set(skills)),
        "education": education[:5],  # Limit to top 5
        "experience": experience[:5],  # Limit to top 5
        "all_keywords": list(all_keywords)
    }

def calculate_match_score(resume_keywords, company_keywords):
    # Convert to sets for intersection calculation
    resume_set = set(resume_keywords)
    company_set = set(company_keywords)
    
    # Calculate intersection
    matches = resume_set.intersection(company_set)
    
    # Calculate score (percentage of company keywords matched)
    if len(company_set) > 0:
        score = (len(matches) / len(company_set)) * 100
    else:
        score = 0
        
    # Ensure score is between 0 and 100
    score = min(max(score, 0), 100)
    
    return round(score, 2)

@app.route('/')
def serve():
    return send_from_directory(app.static_folder, 'index.html')
    
@app.route('/company-selection')
def company_selection():
    return send_from_directory(app.static_folder, 'company-selection.html')

@app.route('/resume-upload')
def resume_upload():
    return send_from_directory(app.static_folder, 'resume-upload.html')

@app.route('/api/companies', methods=['GET', 'OPTIONS'])
def get_companies():
    if request.method == 'OPTIONS':
        return '', 200
    try:
        company_profiles = get_company_profiles_dict()
        return jsonify(list(company_profiles.keys()))
    except Exception as e:
        print(f"Error getting companies: {e}")
        traceback.print_exc()
        return jsonify({'error': 'Failed to load companies'}), 500

@app.route('/api/upload', methods=['POST', 'OPTIONS'])
def upload_file():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        # Check if 'resumes' (multiple) or 'resume' (single) is in request
        if 'resumes' not in request.files and 'resume' not in request.files:
            return jsonify({'error': 'No file part'}), 400
        
        # Get files - handle both single and multiple uploads for backward compatibility
        files = request.files.getlist('resumes')
        if not files or (len(files) == 1 and files[0].filename == ''):
            # Try single file upload for backward compatibility
            single_file = request.files.get('resume')
            if single_file and single_file.filename:
                files = [single_file]
            else:
                return jsonify({'error': 'No selected files'}), 400
        
        # Filter out empty filenames
        files = [f for f in files if f.filename]
        if not files:
            return jsonify({'error': 'No selected files'}), 400
        
        # Validate file count (max 10)
        if len(files) > 10:
            return jsonify({'error': 'Maximum 10 resumes allowed'}), 400
        
        companies = request.form.get('companies')
        if not companies:
            return jsonify({'error': 'No companies selected'}), 400
        
        try:
            selected_companies = json.loads(companies)
            if not isinstance(selected_companies, list) or len(selected_companies) == 0:
                return jsonify({'error': 'Invalid companies data. Please select at least one company.'}), 400
        except json.JSONDecodeError as e:
            return jsonify({'error': f'Invalid companies data format: {str(e)}'}), 400
        except Exception as e:
            return jsonify({'error': f'Error parsing companies data: {str(e)}'}), 400
        
        # Process all resumes
        all_results = []
        file_paths = []
        
        for idx, file in enumerate(files):
            if not allowed_file(file.filename):
                # Clean up already processed files
                for path in file_paths:
                    if os.path.exists(path):
                        try:
                            os.remove(path)
                        except:
                            pass
                return jsonify({'error': f'File type not allowed: {file.filename}'}), 400
            
            filename = secure_filename(file.filename)
            # Add index to filename to avoid conflicts
            name, ext = os.path.splitext(filename)
            unique_filename = f"{name}_{idx}{ext}"
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            
            try:
                file.save(file_path)
            except Exception as e:
                # Clean up on save error
                for path in file_paths:
                    if os.path.exists(path):
                        try:
                            os.remove(path)
                        except:
                            pass
                return jsonify({'error': f'Error saving file {filename}: {str(e)}'}), 500
            
            file_paths.append(file_path)
            
            try:
                # Extract text based on file type
                if filename.endswith('.pdf'):
                    text = extract_text_from_pdf(file_path)
                elif filename.endswith('.docx'):
                    text = extract_text_from_docx(file_path)
                else:
                    # Clean up
                    for path in file_paths:
                        if os.path.exists(path):
                            try:
                                os.remove(path)
                            except:
                                pass
                    return jsonify({'error': f'Unsupported file type: {filename}. Only PDF and DOCX files are supported.'}), 400
                
                if not text or len(text.strip()) == 0:
                    raise ValueError(f'Could not extract text from {filename}. The file may be corrupted or empty.')
                
                # Analyze resume
                try:
                    analysis = analyze_resume(text)
                except Exception as e:
                    print(f"Error analyzing resume {filename}: {str(e)}")
                    raise ValueError(f'Error analyzing resume: {str(e)}')
                
                # Calculate match scores for selected companies
                company_profiles = get_company_profiles_dict()
                scores = {}
                for company in selected_companies:
                    if company in company_profiles:
                        try:
                            score = calculate_match_score(analysis['all_keywords'], company_profiles[company])
                            scores[company] = score
                        except Exception as e:
                            print(f"Error calculating score for {company}: {e}")
                            scores[company] = 0
                
                # Store results for this resume
                resume_result = {
                    'filename': filename,
                    'analysis': analysis,
                    'scores': scores
                }
                all_results.append(resume_result)
                
                # Save to database if available
                if DATABASE_AVAILABLE:
                    try:
                        user_id = session.get('user_id')
                        file_type = 'pdf' if filename.endswith('.pdf') else 'docx'
                        upload_id = create_upload_record(filename, file_type, user_id)
                        save_resume_analysis(upload_id, filename, analysis, scores)
                    except Exception as e:
                        print(f"⚠️  Warning: Failed to save to database: {e}")
                        # Continue without database save
                
            except ValueError as e:
                # Clean up on validation error
                for path in file_paths:
                    if os.path.exists(path):
                        try:
                            os.remove(path)
                        except:
                            pass
                return jsonify({'error': str(e)}), 400
            except Exception as e:
                # Clean up on error
                for path in file_paths:
                    if os.path.exists(path):
                        try:
                            os.remove(path)
                        except:
                            pass
                print(f"Error processing {filename}: {str(e)}")
                import traceback
                traceback.print_exc()
                return jsonify({'error': f'Error processing {filename}: {str(e)}'}), 500
        
        # Clean up all uploaded files after processing
        for path in file_paths:
            if os.path.exists(path):
                try:
                    os.remove(path)
                except Exception as e:
                    print(f"Warning: Could not remove temporary file {path}: {e}")
                    pass
        
        # Calculate aggregated scores (average across all resumes)
        company_profiles = get_company_profiles_dict()
        aggregated_scores = {}
        if all_results:
            for company in selected_companies:
                if company in company_profiles:
                    company_scores = [res['scores'].get(company, 0) for res in all_results]
                    aggregated_scores[company] = round(sum(company_scores) / len(company_scores), 2)
        
        return jsonify({
            'resumes': all_results,
            'aggregated_scores': aggregated_scores,
            'total_resumes': len(all_results)
        })
    
    except Exception as e:
        print(f"Unexpected error in upload_file: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/login', methods=['POST', 'OPTIONS'])
def login():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Invalid request data'}), 400
            
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Username and password required'}), 400
        
        # Try database first, fallback to default credentials
        user = None
        if DATABASE_AVAILABLE:
            try:
                user = get_user_by_email(username)
            except Exception as e:
                print(f"⚠️  Error querying database: {e}")
        
        # Fallback to default credentials if database not available or user not found
        if not user:
            # Default fallback credentials
            default_users = {
                'hr@company.com': 'hr123',
                'admin@company.com': 'admin123'
            }
            if username in default_users and password == default_users[username]:
                session['authenticated'] = True
                session['username'] = username
                return jsonify({
                    'success': True, 
                    'message': 'Login successful',
                    'username': username
                })
        else:
            # Check password from database
            if check_password_hash(user['password_hash'], password):
                session['authenticated'] = True
                session['username'] = username
                session['user_id'] = user['id']
                return jsonify({
                    'success': True, 
                    'message': 'Login successful',
                    'username': username
                })
        
        return jsonify({'error': 'Invalid username or password'}), 401
    except Exception as e:
        print(f"Login error: {e}")
        traceback.print_exc()
        return jsonify({'error': f'Login error: {str(e)}'}), 500

@app.route('/api/logout', methods=['POST', 'OPTIONS'])
def logout():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        session.clear()
        return jsonify({'success': True, 'message': 'Logged out successfully'})
    except Exception as e:
        return jsonify({'error': f'Logout error: {str(e)}'}), 500

@app.route('/api/check-auth', methods=['GET', 'OPTIONS'])
def check_auth():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        if session.get('authenticated'):
            return jsonify({
                'authenticated': True, 
                'username': session.get('username')
            })
        return jsonify({'authenticated': False}), 401
    except Exception as e:
        return jsonify({'authenticated': False, 'error': str(e)}), 401

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request'}), 400

# Cleanup function for graceful shutdown
def cleanup():
    """Cleanup function to remove uploaded files on shutdown"""
    try:
        upload_folder = app.config['UPLOAD_FOLDER']
        if os.path.exists(upload_folder):
            for filename in os.listdir(upload_folder):
                file_path = os.path.join(upload_folder, filename)
                try:
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                except Exception as e:
                    print(f"Error removing file {file_path}: {e}")
    except Exception as e:
        print(f"Error during cleanup: {e}")

atexit.register(cleanup)

# Handle SIGINT and SIGTERM for graceful shutdown
def signal_handler(sig, frame):
    print('\nShutting down gracefully...')
    cleanup()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
if hasattr(signal, 'SIGTERM'):
    signal.signal(signal.SIGTERM, signal_handler)

if __name__ == '__main__':
    import sys
    
    # Get port from command line argument or use default
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    
    try:
        print(f"Starting Flask server on port {port}...")
        print(f"Backend API: http://localhost:{port}")
        print(f"Frontend should connect to: http://localhost:3000")
        print("Press Ctrl+C to stop the server")
        app.run(debug=True, host='0.0.0.0', port=port, threaded=True)
    except OSError as e:
        if "Address already in use" in str(e) or "address is already in use" in str(e).lower():
            print(f"\n❌ ERROR: Port {port} is already in use!")
            print(f"Please close the application using port {port} or use a different port:")
            print(f"  python app.py {port + 1}")
            sys.exit(1)
        else:
            print(f"\n❌ ERROR starting server: {e}")
            sys.exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("Please check your configuration and try again.")
        sys.exit(1)
