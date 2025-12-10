# Database Setup Guide

## Overview
The application now uses SQLite database for persistent storage of:
- User credentials (HR/Admin accounts)
- Company profiles and keywords
- Resume upload history
- Analysis results and scores

## Automatic Setup
The database is automatically initialized when you start the application. No manual setup required!

## Database File
- **Location**: `resume_shortlist.db` (created in project root)
- **Type**: SQLite (no separate server needed)

## Database Schema

### Tables:
1. **users** - HR/Admin user accounts
2. **companies** - Company profiles with keywords
3. **resume_uploads** - Upload history
4. **resume_analysis** - Analysis results
5. **company_scores** - Match scores for each company

## Default Data
On first run, the database is automatically seeded with:
- 15 default companies (Google, Microsoft, Amazon, etc.)
- 2 default user accounts:
  - `hr@company.com` / `hr123`
  - `admin@company.com` / `admin123`

## Features
- ✅ Automatic database initialization
- ✅ Fallback to in-memory data if database fails
- ✅ All analysis results saved to database
- ✅ Upload history tracking
- ✅ User authentication via database

## Manual Database Reset
To reset the database:
1. Delete `resume_shortlist.db` file
2. Restart the application
3. Database will be recreated with default data

## Error Handling
- If database is unavailable, app continues with in-memory fallback
- All errors are logged with detailed traceback
- No crashes - graceful degradation

