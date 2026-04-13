# 🧠 AI-Powered NL2SQL Chatbot (Vanna 2.0 + FastAPI + Ollama)

## 📌 Project Overview

This project is an AI-powered **Natural Language to SQL (NL2SQL) chatbot** built using **Vanna 2.0**, **FastAPI**, and a local LLM via **Ollama (tinyllama)**.

The system allows users to ask questions in plain English and automatically converts them into SQL queries, executes them on a SQLite database, and returns structured results along with optional visualizations.



## 🚀 Features

* ✅ Natural Language → SQL conversion
* ✅ Uses **Vanna 2.0 Agent (latest architecture)**
* ✅ Local LLM using **Ollama (no API cost)**
* ✅ SQLite database with realistic clinic data
* ✅ SQL validation (safe queries only)
* ✅ Automatic chart generation (Plotly)
* ✅ FastAPI REST API
* ✅ Agent memory with seeded examples
* ✅ Error handling and clean responses



## 🏗️ Architecture

User Question (English)
        ↓
FastAPI Backend (/chat)
        ↓
Vanna 2.0 Agent
(LLM + Memory + Tools)
        ↓
SQL Validation
        ↓
SQLite Database Execution
        ↓
Results + Chart Response


## 🛠️ Tech Stack

| Technology               | Purpose            |
| ------------------------ | ------------------ |
| Python 3.10+             | Backend            |
| Vanna 2.0                | NL2SQL Agent       |
| FastAPI                  | API Framework      |
| SQLite                   | Database           |
| Ollama (tinyllama)       | Local LLM          |




## 📂 Project Structure


project/
│
├── setup_database.py      
├── seed_memory.py         
├── vanna_setup.py         
├── main.py                
├── requirements.txt       
├── README.md              
├── RESULTS.md             
├── clinic.db              




## ⚙️ Setup Instructions

### 1️⃣ Clone the Repository

git clone <https://github.com/Venky-43/ChatBot>



### 2️⃣ Install Dependencies

pip install -r requirements.txt

### 3️⃣ Install and Run Ollama

Download and install Ollama from: https://ollama.com

Then run:


ollama pull tinyllama
ollama run tinyllama



### 4️⃣ Create Database


python setup_database.py


### 5️⃣ Seed Agent Memory

python seed_memory.py




### 6️⃣ Start the Server


uvicorn main:app --port 8000

## 🌐 API Endpoints

### 🔹 Health Check


GET /health


Response:


{
  "status": "ok"
}

### 🔹 Chat Endpoint

POST /chat


Request:


{
  "question": "How many patients do we have?"
}


Response:

{
  "message": "Success",
  "sql_query": "SELECT COUNT(*) FROM patients;",
  "columns": ["COUNT(*)"],
  "rows": [[200]],
  "row_count": 1,
  "chart": null,
  "chart_type": null
}



## 🧪 Example Queries

* How many patients do we have?
* List all doctors and their specializations
* Show revenue by status
* Which city has the most patients?
* Top 5 patients by spending
* Show unpaid invoices


## 🔐 SQL Safety

The system ensures:

* Only `SELECT` queries are allowed
* Blocks dangerous keywords (DROP, DELETE, UPDATE, etc.)
* Prevents database misuse


## 👨‍💻 Author

**Venkannababu Kothapalli**


## 🎯 Conclusion

This project demonstrates the ability to build a production-style NL2SQL system using modern AI tools, clean backend design, and robust error handling.

---
