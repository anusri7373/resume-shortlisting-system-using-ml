"""
Database models and setup for Resume Shortlisting Application
"""
import sqlite3
import os
import json
from datetime import datetime
from werkzeug.security import generate_password_hash

DB_NAME = 'resume_shortlist.db'

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize database with all tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Users table for HR credentials
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'hr',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Companies table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            keywords TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Resume uploads table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resume_uploads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            file_type TEXT NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Resume analysis results table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resume_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            upload_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            skills TEXT,
            education TEXT,
            experience TEXT,
            all_keywords TEXT,
            analysis_data TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (upload_id) REFERENCES resume_uploads(id)
        )
    ''')
    
    # Company match scores table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS company_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            analysis_id INTEGER NOT NULL,
            company_id INTEGER NOT NULL,
            score REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (analysis_id) REFERENCES resume_analysis(id),
            FOREIGN KEY (company_id) REFERENCES companies(id),
            UNIQUE(analysis_id, company_id)
        )
    ''')
    
    # Create indexes for better performance
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_upload_user ON resume_uploads(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_analysis_upload ON resume_analysis(upload_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_scores_analysis ON company_scores(analysis_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_scores_company ON company_scores(company_id)')
    
    conn.commit()
    conn.close()
    print("✓ Database initialized successfully")

def seed_default_data():
    """Seed database with default company profiles and users"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Default company profiles
    company_profiles = {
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
    
    # Insert companies
    for company_name, keywords in company_profiles.items():
        keywords_json = json.dumps(keywords)
        cursor.execute('''
            INSERT OR IGNORE INTO companies (name, keywords)
            VALUES (?, ?)
        ''', (company_name, keywords_json))
    
    # Default users
    default_users = [
        ('hr@company.com', 'hr123', 'hr'),
        ('admin@company.com', 'admin123', 'admin')
    ]
    
    for email, password, role in default_users:
        password_hash = generate_password_hash(password)
        cursor.execute('''
            INSERT OR IGNORE INTO users (email, password_hash, role)
            VALUES (?, ?, ?)
        ''', (email, password_hash, role))
    
    conn.commit()
    conn.close()
    print("✓ Default data seeded successfully")

def get_company_profiles():
    """Get all company profiles from database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT name, keywords FROM companies')
    rows = cursor.fetchall()
    conn.close()
    
    profiles = {}
    for row in rows:
        profiles[row['name']] = json.loads(row['keywords'])
    return profiles

def get_user_by_email(email):
    """Get user by email"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    except Exception as e:
        print(f"Database error in get_user_by_email: {e}")
        return None

def save_resume_analysis(upload_id, filename, analysis_data, company_scores_data):
    """Save resume analysis and scores to database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Save analysis
        cursor.execute('''
            INSERT INTO resume_analysis 
            (upload_id, filename, skills, education, experience, all_keywords, analysis_data)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            upload_id,
            filename,
            json.dumps(analysis_data.get('skills', [])),
            json.dumps(analysis_data.get('education', [])),
            json.dumps(analysis_data.get('experience', [])),
            json.dumps(analysis_data.get('all_keywords', [])),
            json.dumps(analysis_data)
        ))
        
        analysis_id = cursor.lastrowid
        
        # Save company scores
        for company_name, score in company_scores_data.items():
            # Get company ID
            cursor.execute('SELECT id FROM companies WHERE name = ?', (company_name,))
            company = cursor.fetchone()
            if company:
                cursor.execute('''
                    INSERT OR REPLACE INTO company_scores (analysis_id, company_id, score)
                    VALUES (?, ?, ?)
                ''', (analysis_id, company['id'], score))
        
        conn.commit()
        return analysis_id
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def create_upload_record(filename, file_type, user_id=None):
    """Create a new upload record"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO resume_uploads (filename, file_type, user_id)
        VALUES (?, ?, ?)
    ''', (filename, file_type, user_id))
    upload_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return upload_id

def get_analysis_history(limit=50):
    """Get recent analysis history"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT ra.*, ru.filename, ru.uploaded_at
        FROM resume_analysis ra
        JOIN resume_uploads ru ON ra.upload_id = ru.id
        ORDER BY ra.created_at DESC
        LIMIT ?
    ''', (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

