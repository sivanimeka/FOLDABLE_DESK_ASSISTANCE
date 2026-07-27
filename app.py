from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import database
from utils.recommendation import generate_recommendation
from utils.cost_estimator import calculate_costs

app = Flask(__name__)
app.secret_key = 'foldable_desk_secret_key_change_in_production'

# Flask-Login Configuration
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id, username, email):
        self.id = id
        self.username = username
        self.email = email

@login_manager.user_loader
def load_user(user_id):
    conn = database.get_db()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    if user:
        return User(user['id'], user['username'], user['email'])
    return None

# --- AUTHENTICATION ROUTES ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        hashed_password = generate_password_hash(password)

        conn = database.get_db()
        try:
            conn.execute('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                         (username, email, hashed_password))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception:
            flash('Username or Email already exists.', 'danger')
        finally:
            conn.close()
            
    return render_template('auth/register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = database.get_db()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            user_obj = User(user['id'], user['username'], user['email'])
            login_user(user_obj)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('auth/login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))

# --- CORE APPLICATION ROUTES ---

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = database.get_db()
    projects = conn.execute('SELECT * FROM projects WHERE user_id = ? ORDER BY created_at DESC', 
                            (current_user.id,)).fetchall()
    
    total_designs = len(projects)
    total_estimated_cost = sum(p['total_manufacturing_cost'] for p in projects if p['total_manufacturing_cost'])
    
    conn.close()
    return render_template('dashboard.html', 
                           projects=projects, 
                           total_designs=total_designs, 
                           total_estimated_cost=total_estimated_cost)

@app.route('/create-design', methods=['GET', 'POST'])
@login_required
def create_design():
    if request.method == 'POST':
        data = request.form
        
        # Calculate Recommendations & Costs
        rec = generate_recommendation(data)
        costs = calculate_costs(data, rec['recommended_material'])

        conn = database.get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO projects (
                user_id, project_name, room_length, room_width, available_wall_space,
                user_height, preferred_desk_width, preferred_desk_height, budget,
                material_preference, folding_mechanism, num_shelves, num_drawers,
                laptop_desktop, max_weight_capacity, additional_notes,
                recommended_desk_type, recommended_material, space_saved_pct,
                material_cost, hardware_cost, labour_cost,
                total_manufacturing_cost, estimated_selling_price
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            current_user.id, data.get('project_name', 'My Study Desk'),
            data['room_length'], data['room_width'], data['available_wall_space'],
            data['user_height'], data['preferred_desk_width'], data['preferred_desk_height'],
            data['budget'], data['material_preference'], rec['folding_mechanism'],
            data['num_shelves'], data['num_drawers'], data['laptop_desktop'],
            data['max_weight_capacity'], data.get('additional_notes', ''),
            rec['desk_type'], rec['recommended_material'], rec['space_saved_pct'],
            costs['material_cost'], costs['hardware_cost'], costs['labour_cost'],
            costs['total_manufacturing_cost'], costs['estimated_selling_price']
        ))
        
        project_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return redirect(url_for('view_result', project_id=project_id))

    return render_template('create_design.html')

@app.route('/project/<int:project_id>')
@login_required
def view_result(project_id):
    conn = database.get_db()
    project = conn.execute('SELECT * FROM projects WHERE id = ? AND user_id = ?', 
                           (project_id, current_user.id)).fetchone()
    conn.close()
    
    if not project:
        flash('Project not found.', 'danger')
        return redirect(url_for('dashboard'))

    return render_template('result.html', project=project)

@app.route('/project/delete/<int:project_id>', methods=['POST'])
@login_required
def delete_project(project_id):
    conn = database.get_db()
    conn.execute('DELETE FROM projects WHERE id = ? AND user_id = ?', (project_id, current_user.id))
    conn.commit()
    conn.close()
    flash('Project deleted successfully.', 'success')
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    database.init_db()
    app.run(debug=True)