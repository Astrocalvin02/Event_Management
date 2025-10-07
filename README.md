# 🎟️ EventMaster Pro — Event Management System

![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square\&logo=python\&logoColor=white)
![Flask](https://img.shields.io/badge/-Flask-000000?style=flat-square\&logo=flask\&logoColor=white)
![SQLite](https://img.shields.io/badge/-SQLite-003B57?style=flat-square\&logo=sqlite\&logoColor=white)
![HTML](https://img.shields.io/badge/-HTML5-E34F26?style=flat-square\&logo=html5\&logoColor=white)
![CSS](https://img.shields.io/badge/-CSS3-1572B6?style=flat-square\&logo=css3\&logoColor=white)
![JavaScript](https://img.shields.io/badge/-JavaScript-F7DF1E?style=flat-square\&logo=javascript\&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

✨ **A complete event management system built in Python + Flask — organize, manage, and explore events effortlessly with a clean web interface and database integration.**

> 💡 Create, Manage, and Attend — all within one platform!

---

## 🚀 Table of Contents

* [Overview](#-overview)
* [🎯 Features](#-features)
* [🧠 Tech Stack](#-tech-stack)
* [⚙️ Setup Instructions](#️-setup-instructions)
* [📂 Project Structure](#-project-structure)
* [🌐 Usage Guide](#-usage-guide)
* [💾 Database Schema](#-database-schema)
* [🧩 Development Notes](#-development-notes)
* [🗺️ Roadmap](#️-roadmap)
* [🤝 Contributing](#-contributing)
* [📜 License](#-license)
* [👨‍💻 Authors & Acknowledgements](#-authors--acknowledgements)

---

## 🧩 Overview

**EventMaster Pro** is a web-based application designed to simplify event organization and participation. Users can **create**, **view**, **update**, and **register** for events with ease. Built using **Flask (Python)** as the backend framework and **HTML/CSS/JS** for the frontend, this project demonstrates full-stack integration with an **SQLite** database for data persistence.

It’s ideal for managing workshops, conferences, hackathons, or any type of event that requires user registration and event tracking.

---

## 🎯 Features

✅ User registration and login system
✅ Admin dashboard to create, update, and delete events
✅ Participants can browse and register for events
✅ Search and filter functionality for quick event lookup
✅ SQLite-backed persistent data storage
✅ Responsive web design (HTML, CSS, JS)
✅ Secure input validation and session management

---

## 🧠 Tech Stack

| Layer          | Technologies          |
| -------------- | --------------------- |
| **Backend**    | Python, Flask         |
| **Frontend**   | HTML, CSS, JavaScript |
| **Database**   | SQLite                |
| **Templating** | Jinja2                |
| **Auth**       | Flask sessions        |

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/yourusername/EventMaster-Pro.git
cd EventMaster-Pro
```

### 2️⃣ Set Up the Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # (Linux/Mac)
venv\Scripts\activate      # (Windows)
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Initialize Database

```bash
python init_db.py
```

### 5️⃣ Run the Application

```bash
python app.py
```

Then open [http://localhost:5000](http://localhost:5000) in your browser 🌐

---

## 📂 Project Structure

```
EventMaster-Pro/
├── app.py                 # Main Flask app
├── init_db.py             # Database initialization script
├── static/                # CSS, JS, and image assets
│   ├── css/
│   ├── js/
│   └── images/
├── templates/             # HTML templates (Jinja2)
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── event_detail.html
├── database/              # SQLite DB file
│   └── events.db
├── requirements.txt       # Python dependencies
└── README.md
```

---

## 🌐 Usage Guide

👤 **For Users:**

* Register or log in
* Browse upcoming events
* Click **Register** to join an event
* View your registered events on your dashboard

🛠️ **For Admins:**

* Log in as admin to create, edit, or delete events
* View all registered participants

---

## 💾 Database Schema

**Users Table:**

| id | username | email | password |
| -- | -------- | ----- | -------- |

**Events Table:**

| id | title | description | date | location | organizer |
| -- | ----- | ----------- | ---- | -------- | --------- |

**Registrations Table:**

| id | user_id | event_id |
| -- | ------- | -------- |

---

## 🧩 Development Notes

🧱 **Recommended improvements:**

* Switch from SQLite → PostgreSQL or MySQL for production
* Add email notifications for registrations
* Add profile pictures and event posters
* Use Flask Blueprints for cleaner structure
* Add unit tests using `pytest`
* Dockerize for easier deployment

---

## 🗺️ Roadmap

🚧 Planned Enhancements:

* ✅ Admin analytics dashboard
* ✅ User event reminders
* 📱 Full mobile responsiveness
* 🧩 Role-based permissions
* 📧 Email notification system

---

## 🤝 Contributing

1. Fork this repository
2. Create a new branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request 🎉

---

## 📜 License

🪪 Distributed under the **MIT License**. See `LICENSE` for details.

---

## 👨‍💻 Authors & Acknowledgements

👨‍💻 **Astro** — Project Lead & Developer
💡 **Inspiration:** Eventbrite, Google Calendar, and real-world event systems
📚 **Frameworks Used:** Flask, SQLite, HTML, CSS, JS

---

✨ *Plan smart. Manage better. Celebrate success with EventMaster Pro!* 🎉
