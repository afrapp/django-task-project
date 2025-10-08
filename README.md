# Task Management System (Django )
 ## 
 Overview
 The **Task Management System** is a full-stack web application designed to manage, track, and
 assign tasks efficiently.
 It provides an intuitive interface for creating, viewing, updating, and completing tasks, allowing team
 members and admins to stay organized and productive.--
## 
 Features- User authentication and role-based access control- Create, view, update, and delete tasks- Assign tasks to specific users- Track task progress with status updates (Pending, In Progress, Completed)- Add completion reports and worked hours- Filter and search tasks based on status, due date, or assignee- RESTful API built using Django REST Framework (DRF)- Responsive Angular frontend--
## 
 Tech Stack
 ### Backend- **Django 5.1.7**- **Django REST Framework (DRF) 3.15.0**- SQLite (default database)

## 
 Installation & Setup
 ### Backend (Django)
 1. **Create and activate a virtual environment:**
 ```bash
 python -m venv env
 env\Scripts\activate
 ```
 2. **Install dependencies:**
 ```bash
 pip install Django==5.1.7 djangorestframework==3.15.0
 ```
 3. **Run the development server:**
 ```bash
 python manage.py runserver
 ```
4. Access the API at: `http://127.0.0.1:8000/api/`--

## 
 API Endpoints
 | Method | Endpoint | Description |
 |--------|-----------|-------------|
 | GET | `/api/tasks/` | View all tasks |
 | POST | `/api/tasks/` | Create a new task |
 | GET | `/api/tasks//` | View task details |
 | PUT | `/api/tasks//` | Update a task (e.g., change status) |
 
## 
 Example Task JSON
 ```json
 {
 "id": 2,
 "title": "Prepare project documentation",
 "description": "Write the report for completed modules",
 "due_date": "2025-10-10",
 "status": "completed",
 "completion_report": "Finished all steps successfully",
 "worked_hours": "5.00",
 "created_at": "2025-10-07T14:47:05.404370Z",
 "updated_at": "2025-10-07T15:09:47.572367Z",
 "assigned_to": 4
 }
 ```
--
## 
 Usage- Admins can create and assign tasks to users.- Users can view their assigned tasks.- When a task is finished, users can mark it as **Completed** and add a **Completion Report** and
 **Worked Hours**.--
## 
 Future Enhancements- Task priority levels (High, Medium, Low)- Notification system for due dates- File attachments in tasks- Analytics dashboard--
## 
 Author
 **Afra P**
 Python Full-Stack Developer Trainee