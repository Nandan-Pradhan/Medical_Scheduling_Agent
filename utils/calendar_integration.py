import pandas as pd
import sqlite3
from datetime import datetime, timedelta
from flask import current_app

def get_db_connection():
    """Get a database connection"""
    return sqlite3.connect('instance/patients.db')

def generate_availability(doctor=None, location=None, date=None):
    """Generate availability based on doctor_schedules table"""
    conn = get_db_connection()
    
    query = '''
    SELECT date, time, duration, location, available, appointment_type 
    FROM doctor_schedules 
    WHERE available = 1
    '''
    
    params = []
    
    if doctor:
        query += ' AND doctor_name = ?'
        params.append(doctor)
    
    if location:
        query += ' AND location = ?'
        params.append(location)
    
    if date:
        query += ' AND date = ?'
        params.append(date)
    
    # Add ordering
    query += ' ORDER BY date, time'
    
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    
    # Organize by date and doctor-location
    availability = {}
    for _, row in df.iterrows():
        date_str = row['date']
        doctor_location = f"{doctor if doctor else 'Any Doctor'} - {row['location']}"
        
        if date_str not in availability:
            availability[date_str] = {}
        
        if doctor_location not in availability[date_str]:
            availability[date_str][doctor_location] = []
        
        availability[date_str][doctor_location].append(row['time'])
    
    return availability

def book_slot(doctor, location, date, time, duration):
    """Book a slot in the calendar"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Mark the slot as unavailable
    c.execute('''
    UPDATE doctor_schedules 
    SET available = 0 
    WHERE doctor_name = ? AND location = ? AND date = ? AND time = ?
    ''', (doctor, location, date, time))
    
    conn.commit()
    conn.close()
    
    return True

def get_available_doctors():
    """Get list of available doctors"""
    conn = get_db_connection()
    df = pd.read_sql_query('SELECT DISTINCT doctor_name FROM doctor_schedules WHERE available = 1', conn)
    conn.close()
    return df['doctor_name'].tolist()

def get_available_locations(doctor=None):
    """Get available locations for a doctor"""
    conn = get_db_connection()
    
    if doctor:
        df = pd.read_sql_query(
            'SELECT DISTINCT location FROM doctor_schedules WHERE doctor_name = ? AND available = 1', 
            conn, params=[doctor]
        )
    else:
        df = pd.read_sql_query('SELECT DISTINCT location FROM doctor_schedules WHERE available = 1', conn)
    
    conn.close()
    return df['location'].tolist()

def check_availability(doctor, location, date, time):
    """Check if a specific slot is available"""
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute('''
    SELECT available FROM doctor_schedules 
    WHERE doctor_name = ? AND location = ? AND date = ? AND time = ?
    ''', (doctor, location, date, time))
    
    result = c.fetchone()
    conn.close()
    
    return result and result[0] == 1