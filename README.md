# StudentSkillSwap – Peer Learning Platform

🔗 **Live Website:** https://studentskillswap.onrender.com

## 📌 Project Overview

StudentSkillSwap is a web-based peer learning platform that allows students to share their skills, learn from other students, and exchange knowledge.

Students can register, log in, add skills they can teach or want to learn, explore skills shared by others, and send learning requests.

## 🎯 Objectives

- Encourage peer-to-peer learning among students.
- Create a platform to share knowledge and skills.
- Help students discover learning opportunities.
- Make skill exchange simple and accessible.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| HTML | Web page structure |
| CSS | Styling and responsive design |
| Python | Backend programming |
| Flask | Web framework |
| Supabase PostgreSQL | Database |
| GitHub | Source code management |
| Render | Website deployment |

## ✨ Features

- User Registration and Login
- Secure Password Hashing
- Student Dashboard
- Add Teach and Learn Skills
- Explore Skills from Other Students
- Search and Browse Skills
- Send Learning Requests
- Accept and Reject Requests
- Incoming and Outgoing Requests
- Mobile Responsive Interface

## 🗄️ Database

The application uses Supabase PostgreSQL.

Main database tables:

- **users** – Stores student account details.
- **skills** – Stores skills added by students.
- **requests** – Stores learning requests and their status.

## 🏗️ Project Structure

```text
StudentSkillSwap/
│
├── app.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── static/
│   └── style.css
│
└── templates/
    ├── base.html
    ├── index.html
    ├── register.html
    ├── login.html
    ├── dashboard.html
    └── skills.html
```

## ⚙️ Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/spandanaregula/StudentSkillSwap.git
```

2. Open the project folder:

```bash
cd StudentSkillSwap
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Create a `.env` file and configure:

```env
DATABASE_URL=your_supabase_database_url
SECRET_KEY=your_secret_key
```

7. Run the application:

```bash
python app.py
```

8. Open in your browser:

```text
http://127.0.0.1:5000
```

## 🚀 Deployment

The application is deployed using Render and connected to the GitHub repository.

**Live URL:** https://studentskillswap.onrender.com

## 🔐 Security

- Passwords are stored using password hashing.
- Database credentials are stored in environment variables.
- Secret configuration files are excluded from GitHub using `.gitignore`.

## 🔮 Future Enhancements

- Student profile management
- Real-time chat between students
- Skill ratings and reviews
- Email notifications
- AI-based skill recommendations

## 👩‍💻 Project Status

**Status:** Successfully Developed and Deployed

StudentSkillSwap – Learn Together, Grow Together! 🎓