import pandas as pd
import sqlite3
import os
import time
from datetime import datetime

def is_database_locked(db_path):
    """Check if database is locked by another process"""
    try:
        # Try to create a lock file
        lock_file = db_path + '.lock'
        with open(lock_file, 'w') as f:
            f.write('lock')
        os.remove(lock_file)
        return False
    except:
        return True

def wait_for_database_unlock(db_path, max_attempts=10):
    """Wait for database to be unlocked"""
    for attempt in range(max_attempts):
        if not is_database_locked(db_path):
            return True
        print(f"Database is locked, waiting... (attempt {attempt + 1}/{max_attempts})")
        time.sleep(2)
    return False

def fix_phone_number(phone):
    """Fix phone numbers that are in scientific notation"""
    if isinstance(phone, str) and 'E+' in phone:
        try:
            return str(int(float(phone)))
        except:
            return phone
    return str(phone) if pd.notna(phone) else ''

def parse_date(date_str):
    """Parse date from DD-MM-YYYY format to YYYY-MM-DD format"""
    if pd.isna(date_str) or date_str == '' or date_str == ' ':
        return None
    
    # Remove extra quotes and whitespace
    date_str = str(date_str).replace('"', '').replace("'", "").strip()
    
    if not date_str:
        return None
    
    # Try DD-MM-YYYY format (your actual format)
    try:
        date_obj = datetime.strptime(date_str, '%d-%m-%Y')
        return date_obj.strftime('%Y-%m-%d')
    except ValueError:
        pass
    
    # Try other common formats as fallback
    for fmt in ('%Y-%m-%d', '%m-%d-%Y', '%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d'):
        try:
            date_obj = datetime.strptime(date_str, fmt)
            return date_obj.strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    print(f"Warning: Could not parse date: {date_str}")
    return None

def create_database():
    # Create the instance directory if it doesn't exist
    os.makedirs('instance', exist_ok=True)
    
    db_path = 'instance/patients.db'
    
    # Wait for database to be unlocked
    if os.path.exists(db_path) and not wait_for_database_unlock(db_path):
        print("Database is still locked by another process. Please close all applications using the database.")
        return
    
    # Remove existing database file if it exists
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print("Removed existing database file.")
        except PermissionError:
            print("Cannot remove database file. It may be locked by another process.")
            print("Please close all applications and try again.")
            return
    
    # Also remove any temporary database files
    temp_files = [db_path + ext for ext in ['-journal', '-wal', '-shm']]
    for temp_file in temp_files:
        if os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except:
                pass
    
    # Connect to SQLite database (will create if it doesn't exist)
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        print("Successfully connected to database.")
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return
    
    # Create tables
    try:
        c.execute('''
        CREATE TABLE patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dob TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            doctor TEXT,
            location TEXT,
            patient_type TEXT DEFAULT 'new',
            insurance_carrier TEXT,
            member_id TEXT,
            group_number TEXT,
            last_visit TEXT,
            created_at TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        c.execute('''
        CREATE TABLE appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor TEXT,
            location TEXT,
            appointment_date TEXT,
            appointment_time TEXT,
            duration INTEGER,
            status TEXT DEFAULT 'scheduled',
            forms_sent INTEGER DEFAULT 0,
            forms_completed INTEGER DEFAULT 0,
            confirmation_sent INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients (id)
        )
        ''')
        
        c.execute('''
        CREATE TABLE doctor_schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_name TEXT,
            date TEXT,
            time TEXT,
            duration INTEGER,
            location TEXT,
            available INTEGER,
            appointment_type TEXT
        )
        ''')
        print("Database tables created successfully.")
    except Exception as e:
        print(f"Error creating tables: {e}")
        conn.close()
        return
    
    # Load and fix patient data
    print("Loading and fixing patient data...")
    csv_paths = ['data/sample_patients_1.csv', 'sample_patients_1.csv']
    patients_df = None
    
    for csv_path in csv_paths:
        try:
            patients_df = pd.read_csv(csv_path)
            print(f"Successfully loaded {len(patients_df)} patients from {csv_path}")
            break
        except Exception as e:
            print(f"Error loading {csv_path}: {e}")
    
    if patients_df is None:
        print("Could not load patient data from any path.")
        conn.close()
        return
    
    # Fix data issues
    patients_df['phone'] = patients_df['phone'].apply(fix_phone_number)
    patients_df['dob'] = patients_df['dob'].apply(parse_date)
    patients_df['last_visit'] = patients_df['last_visit'].apply(parse_date)
    patients_df['created_at'] = patients_df['created_at'].apply(parse_date)
    
    # Map doctor names to match the Excel file
    doctor_mapping = {
        'Dr. Amit Sharma': 'Dr. Smith',
        'Dr. Rajesh Kumar': 'Dr. Johnson', 
        'Dr. Arjun Patel': 'Dr. Williams',
        'Dr. Priya Nair': 'Dr. Brown',
        'Dr. Sneha Mehta': 'Dr. Brown'
    }
    
    patients_df['doctor'] = patients_df['primary_doctor'].map(doctor_mapping)
    
    # Insert patient data
    patient_count = 0
    for _, row in patients_df.iterrows():
        try:
            c.execute('''
            INSERT INTO patients 
            (name, dob, email, phone, doctor, location, patient_type, 
             insurance_carrier, member_id, group_number, last_visit, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                row['name'], row['dob'], row['email'], row['phone'],
                row['doctor'], row['preferred_location'], row['patient_type'],
                row['insurance_carrier'], row['member_id'], row['group_number'],
                row['last_visit'], row['created_at']
            ))
            patient_count += 1
        except Exception as e:
            print(f"Error inserting patient {row['name']}: {e}")
    
    # Load doctor schedules from Excel
    print("Loading doctor schedules...")
    excel_paths = ['data/doctor_schedules.xlsx', 'doctor_schedules.xlsx']
    excel_file = None
    
    for excel_path in excel_paths:
        try:
            excel_file = pd.ExcelFile(excel_path)
            print(f"Successfully loaded Excel file from {excel_path}")
            break
        except Exception as e:
            print(f"Error loading {excel_path}: {e}")
    
    if excel_file is None:
        print("Could not load Excel file from any path.")
        conn.commit()
        conn.close()
        return
    
    schedule_count = 0
    for sheet_name in excel_file.sheet_names:
        try:
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
        except Exception as e:
            print(f"Error loading sheet {sheet_name}: {e}")
            continue
        
        # Parse dates in the schedule
        df['date'] = df['date'].apply(lambda x: parse_date(str(x)) if pd.notna(x) else None)
        
        for _, row in df.iterrows():
            # Skip rows with invalid dates
            if pd.isna(row['date']):
                continue
                
            try:
                c.execute('''
                INSERT INTO doctor_schedules 
                (doctor_name, date, time, duration, location, available, appointment_type)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    sheet_name, 
                    row['date'], 
                    row['time'],
                    row['duration'],
                    row['location'],
                    1 if row['available'] else 0,
                    row['appointment_type']
                ))
                schedule_count += 1
            except Exception as e:
                print(f"Error inserting schedule for {sheet_name} on {row['date']}: {e}")
    
    conn.commit()
    
    # Verify data was inserted
    c.execute("SELECT COUNT(*) FROM patients")
    final_patient_count = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM doctor_schedules")
    final_schedule_count = c.fetchone()[0]
    
    print(f"Successfully loaded {final_patient_count} patients and {final_schedule_count} schedule entries")
    
    # Show sample data
    print("\nSample patient data:")
    c.execute("SELECT name, dob, doctor, location FROM patients LIMIT 5")
    for row in c.fetchall():
        print(f"Name: {row[0]}, DOB: {row[1]}, Doctor: {row[2]}, Location: {row[3]}")
    
    print("\nSample schedule data:")
    c.execute("SELECT doctor_name, date, time, location FROM doctor_schedules LIMIT 5")
    for row in c.fetchall():
        print(f"Doctor: {row[0]}, Date: {row[1]}, Time: {row[2]}, Location: {row[3]}")
    
    conn.close()
    print(f"\nDatabase created successfully at {db_path}")

if __name__ == '__main__':
    create_database()