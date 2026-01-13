from werkzeug.security import generate_password_hash
import mysql.connector
from config import Config

def create_default_users():
    """Create default admin and user accounts"""
    try:
        # Connect to database
        conn = mysql.connector.connect(**Config.get_db_config())
        cursor = conn.cursor()
        
        # Delete existing users if they exist
        cursor.execute("DELETE FROM users WHERE username IN ('admin', 'john_doe')")
        
        # Hash passwords
        admin_password = generate_password_hash('admin123', method='scrypt')
        user_password = generate_password_hash('user123', method='scrypt')
        
        # Create admin user
        admin_query = """
            INSERT INTO users (username, email, password_hash, full_name, phone, role)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(admin_query, (
            'admin',
            'admin@system.com',
            admin_password,
            'System Administrator',
            '+1234567890',
            'admin'
        ))
        
        # Create regular user
        user_query = """
            INSERT INTO users (username, email, password_hash, full_name, phone, role)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(user_query, (
            'john_doe',
            'john@example.com',
            user_password,
            'John Doe',
            '+1234567890',
            'user'
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("✅ Default users created successfully!")
        print("\n📋 Login Credentials:")
        print("=" * 50)
        print("Admin Account:")
        print("  Username: admin")
        print("  Password: admin123")
        print("\nUser Account:")
        print("  Username: john_doe")
        print("  Password: user123")
        print("=" * 50)
        
    except mysql.connector.Error as e:
        print(f"❌ Database error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    create_default_users()