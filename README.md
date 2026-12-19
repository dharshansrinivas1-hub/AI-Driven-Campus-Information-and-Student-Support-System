
# 🎓 AI-Driven Campus Information and Student Support System

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Backend-black?logo=flask)
![MySQL](https://img.shields.io/badge/MySQL-Database-4479A1?logo=mysql&logoColor=white)
![AI](https://img.shields.io/badge/Artificial_Intelligence-AI-purple)
![Gemini](https://img.shields.io/badge/Google-Gemini_AI-blue)
![RAG](https://img.shields.io/badge/RAG-Enabled-green)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Database-orange)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)

## 📌 Project Overview

The **AI-Driven Campus Information and Student Support System** is an intelligent web-based platform designed to improve communication between students and educational institutions by providing centralized access to academic and campus-related information.

The system integrates Artificial Intelligence (AI), Natural Language Processing (NLP), Generative AI, Semantic Search, and Retrieval-Augmented Generation (RAG) to deliver context-aware responses to student queries.

Students can access information regarding courses, admissions, syllabus, examinations, hostel facilities, placement opportunities, academic events, and institutional policies through an intelligent chatbot.

The platform also provides a dedicated administrator dashboard for managing students, documents, announcements, placement drives, and the AI knowledge base.

---

## 🎯 Project Objectives

- Develop an intelligent AI-powered student assistance platform.
- Centralize academic and institutional information.
- Automate responses to frequently asked student queries.
- Implement semantic search using vector embeddings.
- Generate context-aware responses using RAG and Generative AI.
- Reduce repetitive administrative workload.
- Improve accessibility to campus information.
- Provide an alternative local retrieval mechanism when external AI services are unavailable.

---

## ✨ Key Features

### 👨‍🎓 Student Module

- Student registration and authentication.
- Interactive student dashboard.
- AI-powered campus assistance chatbot.
- Natural language query processing.
- Academic course catalog.
- Course fees, duration, eligibility, and curriculum information.
- Placement opportunities and recruitment schedules.
- Academic calendar and college announcements.
- Chat history management.
- Student profile management.
- Profile picture upload.
- Password change and recovery.
- Responsive user interface.
- Light and dark mode support.

### 🛡️ Administrator Module

- Dedicated administrator dashboard.
- Student account management.
- Institutional document management.
- College notice management.
- Placement drive management.
- Frequently Asked Questions (FAQ) management.
- AI knowledge base management.
- Document indexing and vector storage.
- Dashboard statistics and activity monitoring.
- Create, read, update, and delete operations.

### 🤖 Artificial Intelligence Module

- Retrieval-Augmented Generation (RAG).
- Google Gemini API integration.
- Natural Language Processing (NLP).
- Transformer-based sentence embeddings.
- Semantic similarity search.
- ChromaDB vector database.
- Cosine similarity-based retrieval.
- PDF, DOCX, and TXT document processing.
- Automated text chunking.
- Context-aware response generation.
- TF-IDF fallback retrieval.
- Local context-based response formatting.

---

## 🧠 AI and Machine Learning Concepts

| Concept | Implementation |
|---|---|
| Artificial Intelligence | Intelligent student assistance |
| Machine Learning | Pretrained models and information retrieval |
| Deep Learning | Transformer-based sentence embeddings |
| Natural Language Processing | Student query processing |
| Generative AI | Gemini-based response generation |
| Retrieval-Augmented Generation | Document-grounded AI responses |
| Semantic Search | Meaning-based information retrieval |
| Vector Embeddings | Numerical representation of text |
| Cosine Similarity | Identification of relevant document chunks |
| TF-IDF | Alternative text retrieval mechanism |

---

## 🛠️ Technology Stack

### Frontend

- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Bootstrap Icons
- Marked.js

### Backend

- Python
- Flask
- Flask Blueprints
- Werkzeug
- Python-dotenv

### Database

- MySQL
- ChromaDB

### Artificial Intelligence and Machine Learning

- Google Gemini API
- Sentence Transformers
- all-MiniLM-L6-v2
- Retrieval-Augmented Generation
- Natural Language Processing
- Cosine Similarity
- TF-IDF
- NumPy

### Document Processing

- PyPDF2
- pdfplumber
- python-docx

### Development Tools

- Visual Studio Code
- Git
- GitHub
- Python Virtual Environment

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Student] --> C[Web Interface]
    B[Administrator] --> C
    C --> D[Flask Backend]
    D --> E[Authentication and User Management]
    D --> F[MySQL Database]
    D --> G[AI and RAG Engine]
    B --> H[Document Upload]
    H --> I[Text Extraction]
    I --> J[Text Chunking]
    J --> K[Sentence Transformer]
    K --> L[ChromaDB Vector Database]
    G --> M[Query Embedding]
    M --> L
    L --> N[Relevant Context Retrieval]
    N --> O[Google Gemini]
    N --> P[Local Fallback]
    O --> Q[AI Response]
    P --> Q
    Q --> A
```

---

## ⚙️ Working Methodology

### Phase 1: Document Processing

1. The administrator uploads institutional documents.
2. Text is extracted from PDF, DOCX, or TXT files.
3. Extracted text is cleaned and preprocessed.
4. Text is divided into smaller overlapping chunks.
5. Sentence Transformers convert text chunks into vector embeddings.
6. Embeddings and document metadata are stored in ChromaDB.

### Phase 2: Student Query Processing

1. The student enters a question through the chatbot.
2. The system checks relevant FAQ information.
3. The student query is converted into a vector embedding.
4. Semantic similarity search retrieves relevant document chunks.
5. Retrieved information is provided to the Gemini language model.
6. The model generates a context-aware response.
7. The response is displayed to the student.
8. Conversation details are stored in MySQL.

### Phase 3: Fallback Mechanism

When the primary AI services are unavailable, the system supports:

- TF-IDF-based document retrieval.
- Local knowledge base searching.
- FAQ-based responses.
- Local formatting of retrieved document content.

This reduces dependency on external AI services.

---

## 🔍 Retrieval-Augmented Generation (RAG)

Retrieval-Augmented Generation combines information retrieval with generative artificial intelligence.

Instead of relying exclusively on the general knowledge of a Large Language Model, the system retrieves relevant information from institutional documents before generating a response.

```mermaid
flowchart LR
    A[Student Query] --> B[Query Embedding]
    B --> C[Vector Search]
    C --> D[Relevant Documents]
    D --> E[Gemini LLM]
    E --> F[Context-Aware Answer]
```

### Benefits of RAG

- Improved contextual relevance.
- Reduced risk of AI hallucinations.
- Institution-specific responses.
- Dynamic knowledge base updates.
- No requirement to train a new LLM from scratch.
- Better utilization of institutional documents.

---

## 📐 Algorithm Used

### Cosine Similarity

Cosine similarity measures the similarity between the student query embedding and stored document embeddings.

$$
\text{Cosine Similarity}(A,B)=
\frac{A \cdot B}{\|A\|\|B\|}
$$

Where:

- A represents the student query vector.
- B represents the document vector.
- A · B represents the dot product.
- ||A|| and ||B|| represent vector magnitudes.

The system retrieves relevant document chunks based on their semantic similarity to the student query.

### Sentence Transformer Model

The project uses the pretrained `all-MiniLM-L6-v2` model to generate 384-dimensional sentence embeddings for semantic information retrieval.

---

## 📂 Project Structure

```text
AI-Driven-Campus-Information-and-Student-Support-System/
│
├── app.py
├── config.py
├── requirements.txt
├── schema.sql
├── sample_data.sql
├── .env.example
├── .gitignore
├── README.md
│
├── models/
│   └── db.py
│
├── routes/
│   ├── auth.py
│   ├── student.py
│   └── admin.py
│
├── services/
│   ├── rag.py
│   └── llm.py
│
├── utils/
│   └── helpers.py
│
├── templates/
│   ├── index.html
│   ├── base.html
│   ├── about.html
│   ├── login.html
│   ├── dashboard.html
│   ├── chat.html
│   ├── courses.html
│   ├── placements.html
│   ├── profile.html
│   ├── reset_password.html
│   │
│   └── admin/
│       ├── dashboard.html
│       ├── users.html
│       ├── documents.html
│       ├── notices.html
│       ├── placements.html
│       └── faqs.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── uploads/
│       ├── documents/
│       └── avatars/
│
├── sample_documents/
│   ├── hostel_rules.txt
│   ├── syllabus_mca.txt
│   └── placement_records.txt
│
└── vector_db/
```

---

## 🗄️ Database Design

The system uses MySQL for structured data management and ChromaDB for semantic information retrieval.

### MySQL Database

Database Name: `campus_support_db`

| Table | Description |
|---|---|
| users | Student account information |
| admins | Administrator accounts |
| documents | AI knowledge base documents |
| uploaded_files | Uploaded file records |
| notices | College announcements |
| courses | Academic course information |
| placements | Placement opportunities |
| faq | Frequently asked questions |
| chat_history | Student chatbot conversations |
| academic_calendar | Academic events |
| password_reset_tokens | Password recovery records |

### ChromaDB

- Persistent vector storage.
- Document embeddings.
- Semantic similarity search.
- Document chunk retrieval.
- Metadata storage.

---

## 🚀 Installation and Setup

### Prerequisites

Ensure the following software is installed:

- Python 3.12 or compatible version
- MySQL Server
- Git
- pip
- Google Gemini API key (optional)

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Driven-Campus-Information-and-Student-Support-System.git

cd AI-Driven-Campus-Information-and-Student-Support-System
```

### Step 2: Create a Virtual Environment

```bash
python3 -m venv .venv
```

Activate on macOS or Linux:

```bash
source .venv/bin/activate
```

Activate on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure MySQL Database

Start MySQL and log in:

```bash
mysql -u root -p
```

Import the database schema:

```sql
SOURCE schema.sql;
```

Import sample data:

```sql
SOURCE sample_data.sql;
```

Exit MySQL:

```sql
EXIT;
```

### Step 5: Configure Environment Variables

Create a `.env` file using the provided `.env.example` template.

```bash
cp .env.example .env
```

Configure the following variables:

```env
SECRET_KEY=your_secure_random_secret_key
FLASK_ENV=development
PORT=5000

DB_HOST=127.0.0.1
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=campus_support_db
DB_PORT=3306

GEMINI_API_KEY=your_gemini_api_key
```

The Gemini API key is optional for local fallback functionality. Verify that the configured Gemini model is supported by your API account.

### Step 6: Run the Application

```bash
python app.py
```

Open the following URL in your browser:

```text
http://127.0.0.1:5000
```

If port 5000 is already occupied, change the `PORT` value in the `.env` file to an available port.

---

## 📖 Example Student Queries

The chatbot can assist with questions such as:

- What is the duration of the MCA course?
- What are the eligibility criteria for admission?
- What are the hostel rules and regulations?
- Which companies are visiting for placements?
- What is the MCA semester syllabus?
- What are the upcoming academic events?
- What are the available academic courses?
- What are the eligibility criteria for placement drives?

The availability and accuracy of answers depend on the information stored in the institutional knowledge base.

---

## 🔐 Security and Privacy

The application incorporates:

- Password hashing.
- Session-based authentication.
- Role-based access control.
- Separate student and administrator portals.
- File extension validation.
- Input sanitization utilities.
- Environment-based configuration.
- Password recovery mechanisms.

Before deploying the application publicly, configure secure credentials, disable development debugging, review access controls, and replace any sample accounts.

Sensitive information such as database passwords, API keys, and secret keys must not be committed to GitHub.

---

## 🌟 Project Highlights

- Integration of Generative AI with educational technology.
- Document-grounded AI chatbot using RAG.
- Dual database architecture using MySQL and ChromaDB.
- Semantic search using pretrained transformer models.
- Centralized institutional knowledge management.
- Local fallback mechanism.
- Dynamic document indexing without retraining the language model.
- Dedicated student and administrator interfaces.
- Full-stack AI-powered web application.

---

## 📊 Applications

- Universities and colleges.
- Educational institutions.
- Student help desks.
- Admission enquiry systems.
- Academic information portals.
- Placement assistance platforms.
- Institutional knowledge management.
- Digital campus support systems.

---

## ⚠️ Limitations

- Response quality depends on the uploaded institutional documents.
- Outdated documents may produce outdated responses.
- Generative AI responses depend on external API availability.
- Scanned documents may require additional OCR processing.
- Local fallback responses may be less conversational than LLM-generated responses.
- Large-scale deployment requires additional security and performance testing.

---

## 🔮 Future Enhancements

- Multilingual AI chatbot.
- Voice-based student assistance.
- Optical Character Recognition (OCR).
- Mobile application development.
- College ERP integration.
- Personalized academic recommendations.
- Automated examination and attendance updates.
- AI-powered career guidance.
- Student feedback and sentiment analysis.
- Chatbot response accuracy evaluation.
- Cloud deployment.
- Advanced administrative analytics.
- Real-time academic notifications.

---

## 🎓 Project Details

| Attribute | Description |
|---|---|
| Project Title | AI-Driven Campus Information and Student Support System |
| Project Domain | Artificial Intelligence and Machine Learning |
| Specialization | Generative AI and Natural Language Processing |
| Core Methodology | Retrieval-Augmented Generation |
| Application Domain | Educational Technology (EdTech) |
| Project Type | Full-Stack AI Web Application |
| Backend | Python Flask |
| Relational Database | MySQL |
| Vector Database | ChromaDB |
| Embedding Model | all-MiniLM-L6-v2 |
| Generative AI | Google Gemini |
| Target Users | Students and Administrators |

---

## 👨‍💻 Developer

**Darshan S**

- Master of Computer Applications (MCA)
- Bangalore Institute of Technology
- Bengaluru, Karnataka, India
- Artificial Intelligence and Machine Learning

---

## 📚 References

- [Python Documentation](https://docs.python.org/3/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [MySQL Documentation](https://dev.mysql.com/doc/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Sentence Transformers](https://www.sbert.net/)
- [Google Gemini API](https://ai.google.dev/)
- [Hugging Face - all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- [Bootstrap Documentation](https://getbootstrap.com/)

---

## 🤝 Contributions

Suggestions, feedback, and contributions are welcome.

If you find any issues or have ideas for improving the platform, feel free to open an issue or submit a pull request.

---

## 📜 Disclaimer

This project was developed for academic and educational purposes. AI-generated responses should be verified against official institutional sources before making important academic or administrative decisions.

---

## ⭐ Support

If you find this project useful, consider giving the repository a star.

**Empowering Education Through Artificial Intelligence.**
