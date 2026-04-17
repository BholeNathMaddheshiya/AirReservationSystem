# ✈️ Air Reservation System

A modern airline booking web application where users can search for flights, manage reservations, and travel seamlessly.

---

## 📸 Screenshots

Experience the core features visually:

### 🏠 Home Page
![Home Page](assets/images/home.jpeg)

### 📅 My Booking
![My Booking](assets/images/mybooking.jpeg)

### 👤 Profile Booking
![Profile Booking](assets/images/profilebooking.jpeg)

### 📊 Profile Dashboard
![Profile Dashboard](assets/images/profiledashboard.jpeg)

---

## 🚀 Project Overview

Air Reservation System is a robust and user-friendly web application designed to make flight booking convenient, efficient, and secure. With a seamless UI, travelers can easily search, book, and manage flight reservations. Administrators get tools to oversee flights and monitor reservations smoothly.

---

## ✨ Key Features

- **Flight Search:** Instantly search and filter flights according to your travel plans.
- **User Authentication:** Secure registration, login, and profile management.
- **Booking Management:** View, book, modify, or cancel your flight reservations.
- **My Bookings:** Visualize and manage all your booked flights.
- **Dashboard:** A consolidated user dashboard with easy access to all functionalities.
- **Profile Management:** Manage account information and track reservation history.
- **Responsive Design:** Works seamlessly across browsers and devices.

---

## 🛠️ Technology Stack

- **Frontend:** HTML (67.6%)
- **Backend:** Python (32.4%) using Django
- **Database:** MySQL (mysqlclient)
- **Image Handling:** Pillow
- **Other:** CSS, JavaScript for enhanced UX

---

## 🏗️ Project Structure

Below is a high-level overview of the main repository structure:
```
AirReservationSystem/
├── airline_reservation/         # Django project main directory
├── accounts/                    # User account management (authentication, profile)
├── reservations/                # Flight bookings, search, history
├── templates/                   # HTML templates
├── assets/
│   └── images/
│       ├── home.jpeg
│       ├── mybooking.jpeg
│       ├── profilebooking.jpeg
│       └── profiledashboard.jpeg
├── media/                       # Media files (if any uploads)
├── requirements.txt             # Python package requirements
├── manage.py                    # Django management script
├── seed_flights.py              # Sample data script
└── README.md
```

---

## ⚙️ Installation Guide

1. **Clone the repository:**
    ```bash
    git clone https://github.com/BholeNathMaddheshiya/AirReservationSystem.git
    cd AirReservationSystem
    ```

2. **Set up a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate    # On Windows use: venv\Scripts\activate
    ```

3. **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4. **Configure the database:**
    - Update your MySQL credentials/settings in `airline_reservation/settings.py` as needed.

5. **Run migrations and seed data:**
    ```bash
    python manage.py migrate
    python seed_flights.py      # (if provided, to populate initial flights)
    ```

6. **Start the development server:**
    ```bash
    python manage.py runserver
    ```

7. **Access the application:**
    Open your browser and visit [http://localhost:8000](http://localhost:8000)

---

## 🙌 Contributions

Contributions are welcome! Please open issues or submit pull requests for enhancements, bug fixes, or suggestions.

---

## 📄 License

This project is licensed under the MIT License.

---
