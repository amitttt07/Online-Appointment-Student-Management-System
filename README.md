# Online Appointment / Student Management System

A complete full-stack web application with database integration, user authentication, and role-based access control.

## 🚀 Features

### Authentication & Security
- ✅ User registration with validation
- ✅ Secure login with password hashing (scrypt)
- ✅ Session-based authentication
- ✅ Role-based access control (Admin/User)
- ✅ Password change functionality
- ✅ Activity logging

### User Features
- ✅ Personal dashboard with statistics
- ✅ Create, view, update, delete appointments
- ✅ Profile management
- ✅ Appointment status tracking
- ✅ Modern, responsive UI

### Admin Features
- ✅ Admin dashboard with system statistics
- ✅ Manage all users and appointments
- ✅ Approve/reject/complete appointments
- ✅ View activity logs
- ✅ Activate/deactivate users

## 📋 Prerequisites

- Python 3.8 or higher
- MySQL 5.7 or higher
- Web browser (Chrome, Firefox, Safari, Edge)

## 🛠️ Installation & Setup

### 1. Clone/Download the Project
```bash
# Create project directory
mkdir appointment-system
cd appointment-system
```

### 2. Set Up MySQL Database
```bash
# Login to MySQL
mysql -u root -p

# Run the schema file
source database/schema.sql

# Or manually execute:
# 1. Create database: CREATE DATABASE appointment_system;
# 2. Import schema from schema.sql file
```

### 3. Install Python Dependencies
```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure Database Connection
Edit `config.py` and update database credentials:
```python
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = 'your_password'
DB_NAME = 'appointment_system'
```

### 5. Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

## 👥 Default Login Credentials

### Admin Account
- **Username:** admin
- **Password:** admin123

### Test User Account
- **Username:** john_doe
- **Password:** user123

**⚠️ IMPORTANT:** Change these passwords immediately in production!

## 📁 Project Structure

```
appointment-system/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── database/
│   └── schema.sql       # Database schema
├── static/
│   ├── css/
│   │   └── style.css    # Modern CSS styling
│   └── js/
│       └── main.js      # Frontend JavaScript
├── templates/
│   ├── base.html        # Base template
│   ├── login.html       # Login page
│   ├── register.html    # Registration page
│   ├── dashboard.html   # User dashboard
│   ├── profile.html     # Profile management
│   ├── appointments.html # Appointments view
│   └── admin.html       # Admin panel
└── README.md            # This file
```

## 🎯 How It Works

### Architecture Overview

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   Browser   │◄────►│    Flask    │◄────►│    MySQL    │
│  (Frontend) │      │  (Backend)  │      │  (Database) │
└─────────────┘      └─────────────┘      └─────────────┘
```

### Request Flow

1. **User Action**: User interacts with the web interface (login, create appointment, etc.)
2. **Frontend Processing**: JavaScript validates input and sends request to Flask
3. **Backend Processing**: Flask receives request, validates data, executes business logic
4. **Database Operation**: Flask executes SQL queries using prepared statements
5. **Response**: Flask renders template or returns JSON, browser displays result

### Security Practices

#### 1. Password Security
- Passwords hashed using `scrypt` algorithm
- Never stored in plain text
- Minimum length requirement enforced

```python
# Password hashing
password_hash = generate_password_hash(password, method='scrypt')

# Password verification
check_password_hash(stored_hash, input_password)
```

#### 2. SQL Injection Prevention
- All queries use parameterized statements
- No string concatenation in SQL

```python
# Safe query execution
query = "SELECT * FROM users WHERE username = %s"
execute_query(query, (username,))
```

#### 3. Session Management
- Secure session cookies with HTTPOnly flag
- Session timeout after 2 hours of inactivity
- Session cleared on logout

#### 4. Role-Based Access Control
```python
@admin_required
def admin_only_function():
    # Only accessible to admin users
    pass
```

## 📊 Database Schema

### Users Table
- Stores user account information
- Passwords hashed with scrypt
- Role-based access (admin/user)

### Appointments Table
- Links to users via foreign key
- Status tracking (pending/approved/rejected/completed)
- Admin notes for feedback

### Activity Log Table
- Tracks all user actions
- Records IP addresses
- Useful for auditing

## 🎨 UI/UX Features

### Modern Design
- Clean, professional interface
- Gradient backgrounds and cards
- Smooth animations and transitions
- Responsive layout (mobile-friendly)

### Color Scheme
- Primary: Indigo (#4F46E5)
- Success: Green (#10B981)
- Warning: Orange (#F59E0B)
- Danger: Red (#EF4444)

### User Experience
- Intuitive navigation with sidebar
- Clear status badges
- Real-time form validation
- Success/error notifications
- Confirmation dialogs for destructive actions

## 🔄 User Workflow

### For Regular Users

1. **Register** → Create account with username, email, password
2. **Login** → Access personal dashboard
3. **Create Appointment** → Submit appointment request
4. **Track Status** → Monitor pending/approved/rejected status
5. **Update Profile** → Manage personal information

### For Administrators

1. **Login** → Access admin dashboard
2. **View Statistics** → Monitor system overview
3. **Manage Appointments** → Approve/reject/complete requests
4. **Manage Users** → Activate/deactivate accounts
5. **Review Activity** → Monitor system usage

## 🚀 Why This Demonstrates Full-Stack Skills

### Frontend Skills
- ✅ Responsive HTML5/CSS3 layout
- ✅ Modern CSS (Flexbox, Grid, animations)
- ✅ Interactive JavaScript (DOM manipulation, AJAX concepts)
- ✅ Form validation and user feedback
- ✅ Professional UI/UX design

### Backend Skills
- ✅ Python web framework (Flask)
- ✅ RESTful routing and request handling
- ✅ Session management and authentication
- ✅ Password hashing and security
- ✅ Business logic implementation
- ✅ Error handling

### Database Skills
- ✅ Database design and normalization
- ✅ SQL queries (CRUD operations)
- ✅ Foreign key relationships
- ✅ Prepared statements (SQL injection prevention)
- ✅ Transaction management

### Security Skills
- ✅ Authentication and authorization
- ✅ Password hashing (scrypt)
- ✅ SQL injection prevention
- ✅ XSS protection (template escaping)
- ✅ Session security

### Best Practices
- ✅ MVC architecture pattern
- ✅ DRY principle (Don't Repeat Yourself)
- ✅ Separation of concerns
- ✅ Code organization and structure
- ✅ Environment configuration
- ✅ Error logging

## 🔧 Configuration Options

### Session Settings
```python
PERMANENT_SESSION_LIFETIME = timedelta(hours=2)  # Session timeout
SESSION_COOKIE_HTTPONLY = True  # Prevent XSS
```

### Security Settings
```python
PASSWORD_MIN_LENGTH = 6  # Minimum password length
PASSWORD_HASH_METHOD = 'scrypt'  # Hashing algorithm
```

### Database Settings
```python
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = ''
DB_NAME = 'appointment_system'
```

## 🐛 Troubleshooting

### Database Connection Error
```
Error: Can't connect to MySQL server
Solution: Check MySQL is running and credentials in config.py are correct
```

### Import Error
```
Error: No module named 'flask'
Solution: Install dependencies: pip install -r requirements.txt
```

### Template Not Found
```
Error: TemplateNotFound
Solution: Ensure templates/ folder exists with all HTML files
```

### Port Already in Use
```
Error: Address already in use
Solution: Change port in app.py: app.run(port=5001)
```

## 📈 Future Enhancements

- [ ] Email notifications for appointment status
- [ ] Calendar view for appointments
- [ ] File upload for documents
- [ ] Advanced search and filtering
- [ ] Export data to CSV/PDF
- [ ] Two-factor authentication
- [ ] API endpoints for mobile app
- [ ] Real-time notifications with WebSockets

## 📝 License

This project is created for educational purposes.

## 👨‍💻 Development

Created as a demonstration of full-stack web development skills including:
- Frontend design and implementation
- Backend API development
- Database design and integration
- Security best practices
- Professional UI/UX

---

**Need Help?** Check the troubleshooting section or review the inline code comments for detailed explanations.