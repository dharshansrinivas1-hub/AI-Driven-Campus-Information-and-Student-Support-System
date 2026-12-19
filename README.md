# AI-Driven Campus Information and Student Support System

A complete, production-ready AI-powered college information portal and student support platform. It allows students to query institutional details (admissions, courses, fees, exams, hostels, placements, etc.) in natural language and receive context-aware answers retrieved from official documents, notices, and FAQs.

This project is built as a major project (MCA / CSE) and includes a comprehensive frontend, backend service layer, MySQL relational database, and RAG (Retrieval-Augmented Generation) pipeline with local fallbacks.

---

## Key Features

### 👤 Student Features
- **Dashboard**: Dynamic view of published notices, academic calendar events, placement drives, and user profile summaries.
- **AI Chatbot**: Modern chat interface with suggestion chips, typing indicator, markdown rendering, and scroll animations. It handles context-based questions using RAG.
- **Academic Catalog**: Complete listing of academic courses, duration, fees, eligibility criteria, and detailed curricula.
- **Placement Hub**: Interactive placement records, hiring schedules, annual packages, and live search filtration.
- **Profile Settings**: Personal profile editor, avatar uploads, and password change utilities.

### 🛡️ Admin Control Panel
- **Metrics Summary**: Real-time counter of total students, indexed documents, published notices, and answered chatbot sessions.
- **User Manager**: Directory of student accounts with cascade deletion capability.
- **Notice Board CRUD**: Full dashboard to draft, publish, edit, or delete notices with categorization tags.
- **Placement Drives Manager**: CRUD interface to edit hiring details, Packages (LPA), eligibility, and schedules.
- **FAQ Knowledge Base**: CRUD console for pre-written FAQ questions that are prioritized before executing RAG search.
- **RAG Document Indexer**: Core upload desk accepting PDF, DOCX, and TXT files, chunking, and indexing content into the vector store.

---

## Tech Stack & Architecture

- **Frontend**: HTML5, CSS3, Bootstrap 5, Bootstrap Icons, JavaScript (Vanilla ES6), Marked (Markdown Parser).
- **Backend**: Python 3.12+, Flask (Web Server Framework).
- **Database**: MySQL (Relational storage).
- **AI & Vector DB**: 
  - **Gemini API**: Formulates responsive context-aware answers using the Google `gemini-1.5-flash` model.
  - **ChromaDB & Sentence Transformers**: Local persistence vector database (`all-MiniLM-L6-v2` embeddings).
  - **Zero-Dependency Fallback**: Automatic pure-python TF-IDF indexer + Local context renderer if ChromaDB or Gemini keys are missing, ensuring **zero crashes**.

---

## Project Structure

```
project_root/
├── app.py                  # Web application entry point
├── config.py               # Config parsing and folder initializations
├── requirements.txt        # PIP dependencies list
├── schema.sql              # Database structure definitions
├── sample_data.sql         # Seed records for testing
├── .env.example            # Environment configurations template
├── README.md               # User guide documentation
├── models/
│   └── db.py               # MySQL pool wrappers and queries executor
├── routes/
│   ├── auth.py             # Security login / registration router
│   ├── student.py          # Student dashboard & chatbot endpoints
│   └── admin.py            # Admin dashboard and CRUD operations
├── services/
│   ├── rag.py              # Parsers (PDF/DOCX), Chunking, and ChromaDB engine
│   └── llm.py              # Gemini API helper & local fallback formatter
├── utils/
│   └── helpers.py          # Hashing, file checks, input sanitization
├── sample_documents/       # Sample files for testing the RAG uploader
└── static/
    ├── css/style.css       # App styling (variables, light/dark themes, animations)
    ├── js/main.js          # Theme persistence & mobile sidebar toggle
    └── uploads/            # Student avatars and indexed PDF folders
```

---

## Setup & Installation

### Step 1: Install MySQL and Import Schema
Ensure MySQL Server is installed and running on your local machine.

1. Log into your MySQL shell:
   ```bash
   mysql -u root -p
   ```
2. Run the schema creation and seed data scripts:
   ```sql
   SOURCE /path/to/project_root/schema.sql;
   SOURCE /path/to/project_root/sample_data.sql;
   ```

### Step 2: Set Up Virtual Environment & Dependencies
Initialize a Python virtual environment and install the required modules.

1. Navigate to the project root:
   ```bash
   cd "/path/to/project_root"
   ```
2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```
3. Install package requirements:
   ```bash
   pip install -r requirements.txt
   ```

### Step 3: Configure Environment Variables
1. Copy the `.env.example` file to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Edit `.env` to configure your MySQL connection details and optionally add your **Gemini API Key**:
   ```ini
   DB_HOST=127.0.0.1
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=campus_support_db
   
   # Optional: If omitted, chatbot uses direct RAG search outputs.
   GEMINI_API_KEY=AIzaSy...
   ```

### Step 4: Run the Application
Start the Flask web server:
```bash
python app.py
```
Open your browser and navigate to: `http://127.0.0.1:5000`

---

## Demo Test Credentials

To login immediately for testing, use the following pre-seeded credentials:

| Account Type | Email | Password |
| :--- | :--- | :--- |
| **System Admin** | `admin@college.edu` | `admin123` |
| **Student** | `student@college.edu` | `student123` |

---

## How to Test the AI Chatbot (RAG)
1. Log in as **Admin** (`admin@college.edu` / `admin123`).
2. Go to **Document (RAG)** in the sidebar.
3. Click "Choose File" and upload one of the files from the `sample_documents/` folder (e.g., `hostel_rules.txt` or `syllabus_mca.txt`). Specify a category and click **Upload & Vectorize**.
4. Log out, then log in as the **Student** (`student@college.edu` / `student123`).
5. Open the **AI Chatbot** page.
6. Ask a question regarding the document you uploaded, for example:
   - *"Who is the boys hostel warden and what is his email?"* (if you uploaded `hostel_rules.txt`)
   - *"What are the core subjects taught in semester 2 of MCA?"* (if you uploaded `syllabus_mca.txt`)
7. Observe how the system retrieves relevant document chunks and formulates a response referencing those sources.
