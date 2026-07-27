import sqlite3
import os

DATABASE = 'desk_assistant.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Projects & Designs Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            project_name TEXT NOT NULL,
            room_length REAL NOT NULL,
            room_width REAL NOT NULL,
            available_wall_space REAL NOT NULL,
            user_height REAL NOT NULL,
            preferred_desk_width REAL NOT NULL,
            preferred_desk_height REAL NOT NULL,
            budget REAL NOT NULL,
            material_preference TEXT NOT NULL,
            folding_mechanism TEXT NOT NULL,
            num_shelves INTEGER DEFAULT 0,
            num_drawers INTEGER DEFAULT 0,
            laptop_desktop TEXT NOT NULL,
            max_weight_capacity REAL NOT NULL,
            additional_notes TEXT,
            
            -- Engine Calculation Outputs
            recommended_desk_type TEXT,
            recommended_material TEXT,
            space_saved_pct REAL,
            material_cost REAL,
            hardware_cost REAL,
            labour_cost REAL,
            total_manufacturing_cost REAL,
            estimated_selling_price REAL,
            
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully.")