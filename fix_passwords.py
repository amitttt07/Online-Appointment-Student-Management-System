from werkzeug.security import generate_password_hash
import mysql.connector

# Update with YOUR MySQL password
DB_PASSWORD = 'Your password'

try:
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password=DB_PASSWORD,
        database='appointment_system'
    )
    cursor = conn.cursor()
    
    # Generate hashes
    admin_hash = generate_password_hash('admin123', method='scrypt')
    user_hash = generate_password_hash('user123', method='scrypt')
    
    # Update passwords
    cursor.execute("UPDATE users SET password_hash = %s WHERE username = 'admin'", (admin_hash,))
    cursor.execute("UPDATE users SET password_hash = %s WHERE username = 'john_doe'", (user_hash,))
    
    conn.commit()
    
    print("✅ Passwords updated successfully!")
    print("\n📋 You can now login with:")
    print("   Admin: admin / admin123")
    print("   User: john_doe / user123")
    
    cursor.close()
    conn.close()
    
except mysql.connector.Error as e:
    print(f"❌ Database error: {e}")
    print("Make sure to update DB_PASSWORD in the script!")
except Exception as e:
    print(f"❌ Error: {e}")