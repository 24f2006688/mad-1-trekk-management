# Trekking Management Application

## Project Description

The Trekking Management Application is a web application developed using Flask as part of the Modern Application Development I (MAD-I) course. The main objective of this project is to simplify the management of trekking activities by providing separate functionalities for Admin, Trek Staff, and Trekkers.

Instead of maintaining trekking information manually, this application allows administrators to manage treks, staff members, and bookings through a centralized system. Trek staff can manage their assigned treks, while users can register, browse available treks, and make bookings.

---

## Objectives

The project aims to:

- Provide secure authentication for different user roles.
- Allow administrators to manage trekking activities efficiently.
- Enable trek staff to manage only their assigned treks.
- Allow users to browse and book available treks.
- Prevent overbooking and maintain trekking history.

---

## Technologies Used

### Backend

- Python
- Flask
- Flask-SQLAlchemy

### Frontend

- HTML
- CSS
- Jinja2 Templates

### Database

- SQLite

### Other Libraries

- Werkzeug (Password Hashing)

---

## Features Implemented

### Authentication

- User Registration
- Trek Staff Registration
- Admin Login
- Secure Password Hashing
- Role-Based Login
- Session Management

### Admin Module

- Dashboard
- Create Trek
- Edit Trek
- Delete Trek
- View Users
- View Staff
- Approve Staff Registration
- Assign Staff to Treks
- Search Users
- Blacklist Users and Staff
- View Bookings

### Database

The application currently contains the following models:

- User
- Trek
- Booking
- Staff Profile

---

## Project Structure

```text
trekking_management/

│── app.py
│── config.py
│── database.py
│── models.py
│── requirements.txt
│── README.md

├── instance/
│   └── trekking.db

├── routes/
│   ├── auth.py
│   ├── admin.py
│   ├── staff.py
│   └── user.py

├── templates/
│   ├── login.html
│   ├── register.html
│   │
│   ├── admin/
│   │   ├── dashboard.html
│   │   ├── treks.html
│   │   ├── add_trek.html
│   │   ├── edit_trek.html
│   │   ├── staff.html
│   │   ├── users.html
│   │   ├── bookings.html
│   │   └── assign_staff.html
│   │
│   ├── staff/
│   └── user/

├── static/
│   ├── css/
│   ├── js/
│   └── images/
```

---

## Database Design

The application uses SQLite as its database.

The main tables are:

- User
- Trek
- Booking
- StaffProfile

Relationships between the tables are managed using SQLAlchemy ORM.

---

## Installation

Clone the repository:

```bash
git clone <repository-url>
```

Move into the project directory:

```bash
cd MAD1_TREKK
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment:

Windows

```bash
.venv\Scripts\activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python app.py
```

Open the application in your browser:

```
http://127.0.0.1:5000
```

---

## Author

Ramachandran S

B.Tech Computer Science and Engineering

Hindustan Institute of Technology & Science