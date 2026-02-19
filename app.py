from flask import Flask, render_template, jsonify, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from sensor_simulator import get_sensor_data
from datetime import datetime, timedelta
from functools import wraps
import traceback

app = Flask(__name__)
app.secret_key = 'microgrid-system-2025-secret'

# In-memory user storage
users_db = {
    'admin': {
        'password': generate_password_hash('admin123'),
        'role': 'admin',
        'email': 'admin@microgrid.com',
        'full_name': 'Administrator',
        'microgrids': ['solar_farm_1', 'battery_storage_1', 'wind_farm_1']
    },
    'user1': {
        'password': generate_password_hash('user123'),
        'role': 'user',
        'email': 'user@microgrid.com',
        'full_name': 'John Doe',
        'microgrids': ['solar_farm_1', 'battery_storage_1']
    },
    'user2': {
        'password': generate_password_hash('user123'),
        'role': 'user',
        'email': 'jane@microgrid.com',
        'full_name': 'Jane Smith',
        'microgrids': ['wind_farm_1']
    }
}

# Microgrid database
microgrids_db = {
    'solar_farm_1': {
        'name': 'Rooftop Solar Array',
        'type': 'Solar',
        'capacity': 50,
        'location': 'Building A',
        'status': 'Active',
        'current_output': 35.5,
        'cost_per_kwh': 0.15,  # Generate power, credit is negative
        'today_consumption': 65.2,
        'today_cost': 9.78,
        'peak_demand': 45.2
    },
    'battery_storage_1': {
        'name': 'Battery Storage System',
        'type': 'Battery',
        'capacity': 100,
        'location': 'Warehouse',
        'status': 'Active',
        'current_output': 28.3,
        'cost_per_kwh': 0.08,  # Storage costs less
        'today_consumption': 72.5,
        'today_cost': 5.80,
        'peak_demand': 55.8
    },
    'wind_farm_1': {
        'name': 'Wind Turbine',
        'type': 'Wind',
        'capacity': 75,
        'location': 'Field A',
        'status': 'Active',
        'current_output': 52.1,
        'cost_per_kwh': 0.12,  # Generate power, credit is negative
        'today_consumption': 85.3,
        'today_cost': 10.24,
        'peak_demand': 68.4
    }
}

# In-memory sensor data storage
sensor_data_history = []
microgrid_history = {}

# Energy consumption history (for trend analysis)
energy_consumption_history = {}

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    if 'user' in session:
        return {'username': session['user'], 'role': session.get('role', 'user')}
    return None

@app.route('/')
def index():
    if 'user' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('user_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username in users_db and check_password_hash(users_db[username]['password'], password):
            session['user'] = username
            session['role'] = users_db[username]['role']
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        email = request.form.get('email', '').strip()
        terms = request.form.get('terms')
        
        # Validation
        if not all([username, password, confirm_password, first_name, last_name, email]):
            return render_template('register.html', error='All fields are required')
        
        if len(username) < 3:
            return render_template('register.html', error='Username must be at least 3 characters')
        
        if len(password) < 6:
            return render_template('register.html', error='Password must be at least 6 characters')
        
        if password != confirm_password:
            return render_template('register.html', error='Passwords do not match')
        
        if not terms:
            return render_template('register.html', error='You must agree to the terms')
        
        if username in users_db:
            return render_template('register.html', error='Username already exists')
        
        # Check if email already exists
        for user_info in users_db.values():
            if user_info['email'].lower() == email.lower():
                return render_template('register.html', error='Email already registered')
        
        # Create new user
        full_name = f"{first_name} {last_name}"
        users_db[username] = {
            'password': generate_password_hash(password),
            'role': 'user',
            'email': email,
            'full_name': full_name,
            'microgrids': []
        }
        return render_template('register.html', success=True)
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/user/dashboard')
@login_required
def user_dashboard():
    user = get_current_user()
    if user['role'] != 'user':
        return redirect(url_for('index'))
    
    user_data = users_db[user['username']]
    microgrids = [microgrids_db[mg_id] for mg_id in user_data['microgrids'] if mg_id in microgrids_db]
    
    return render_template('user_dashboard.html', user=user, microgrids=microgrids)

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    user = get_current_user()
    if user['role'] != 'admin':
        return redirect(url_for('index'))
    total_users = len([u for u in users_db.keys() if users_db[u]['role'] == 'user'])
    return render_template('admin_dashboard.html', 
                         user=user, 
                         total_users=total_users,
                         total_systems=3,
                         active_alerts=2)

@app.route('/admin/reports')
@login_required
def admin_reports():
    user = get_current_user()
    if user['role'] != 'admin':
        return redirect(url_for('index'))
    
    # Get all users and their microgrids
    all_users_data = []
    total_capacity = 0
    
    for username, user_info in users_db.items():
        if user_info['role'] == 'user':
            user_microgrids = [microgrids_db[mg_id] for mg_id in user_info['microgrids'] if mg_id in microgrids_db]
            user_capacity = sum(mg['capacity'] for mg in user_microgrids)
            total_capacity += user_capacity
            
            all_users_data.append({
                'username': username,
                'full_name': user_info.get('full_name', ''),
                'email': user_info.get('email', ''),
                'microgrids_count': len(user_microgrids),
                'total_capacity': user_capacity,
                'microgrids': user_microgrids
            })
    
    # Get all microgrids statistics
    all_microgrids = []
    for mg_id, mg_data in microgrids_db.items():
        # Find which user owns this microgrid
        owner = 'Unassigned'
        for username, user_info in users_db.items():
            if mg_id in user_info.get('microgrids', []):
                owner = user_info.get('full_name', username)
                break
        
        all_microgrids.append({
            'id': mg_id,
            'name': mg_data['name'],
            'type': mg_data['type'],
            'capacity': mg_data['capacity'],
            'status': mg_data['status'],
            'owner': owner
        })
    
    return render_template('admin_reports.html', 
                         user=user,
                         all_users_data=all_users_data,
                         all_microgrids=all_microgrids,
                         total_users=len(all_users_data),
                         total_capacity=total_capacity,
                         total_systems=len(all_microgrids))

@app.route('/user/profile')
@login_required
def user_profile():
    user = get_current_user()
    user_info = users_db.get(user['username'], {})
    return render_template('profile.html', 
                         user=user,
                         email=user_info.get('email', ''),
                         full_name=user_info.get('full_name', ''))

@app.route('/admin/users')
@login_required
def manage_users():
    user = get_current_user()
    if user['role'] != 'admin':
        return redirect(url_for('index'))
    users_list = []
    for username, info in users_db.items():
        users_list.append({
            'username': username,
            'email': info.get('email', ''),
            'role': info['role'],
            'full_name': info.get('full_name', '')
        })
    return render_template('manage_users.html', users=users_list, current_user=user)

@app.route('/admin/systems')
@login_required
def manage_systems():
    user = get_current_user()
    if user['role'] != 'admin':
        return redirect(url_for('index'))
    systems = [
        {'id': 1, 'name': 'Rooftop Solar Array', 'status': 'Active', 'capacity': 50},
        {'id': 2, 'name': 'Battery Storage', 'status': 'Active', 'capacity': 100},
        {'id': 3, 'name': 'Wind Turbine', 'status': 'Inactive', 'capacity': 75}
    ]
    return render_template('manage_systems.html', systems=systems, current_user=user)

@app.route('/admin/alerts')
@login_required
def admin_alerts():
    user = get_current_user()
    if user['role'] != 'admin':
        return redirect(url_for('index'))
    
    # Sample alerts for all systems
    alerts = [
        {'id': 1, 'type': 'error', 'system': 'Solar Farm 1', 'message': 'Output dropped by 25%', 'time': 'a few minutes ago'},
        {'id': 2, 'type': 'warning', 'system': 'Battery Storage 1', 'message': 'Charging cycle delayed', 'time': '30 minutes ago'},
        {'id': 3, 'type': 'success', 'system': 'Wind Turbine 1', 'message': 'Performance optimized', 'time': '1 hour ago'},
        {'id': 4, 'type': 'info', 'system': 'Solar Farm 1', 'message': 'Maintenance scheduled', 'time': '2 hours ago'},
    ]
    
    return render_template('admin_alerts.html', user=user, alerts=alerts)

@app.route('/admin/settings')
@login_required
def admin_settings():
    user = get_current_user()
    if user['role'] != 'admin':
        return redirect(url_for('index'))
    
    return render_template('admin_settings.html', user=user)

@app.route('/admin/analysis')
@login_required
def admin_analysis():
    user = get_current_user()
    if user['role'] != 'admin':
        return redirect(url_for('index'))
    
    # Get all users and their energy consumption data
    all_users_data = []
    total_consumption = 0
    total_cost = 0
    
    for username, user_info in users_db.items():
        if user_info['role'] == 'user':
            user_microgrids = [microgrids_db[mg_id] for mg_id in user_info['microgrids'] if mg_id in microgrids_db]
            
            # Calculate consumption for this user
            user_consumption = 0
            user_cost = 0
            for mg_id in user_info['microgrids']:
                history = energy_consumption_history.get(mg_id, [])
                user_consumption += sum(h['consumption'] for h in history)
                user_cost += sum(h['cost'] for h in history)
            
            total_consumption += user_consumption
            total_cost += user_cost
            
            all_users_data.append({
                'username': username,
                'full_name': user_info.get('full_name', ''),
                'microgrids_count': len(user_microgrids),
                'consumption': user_consumption,
                'cost': user_cost
            })
    
    return render_template('admin_analysis.html', 
                         user=user,
                         all_users_data=all_users_data,
                         total_consumption=total_consumption,
                         total_cost=total_cost)

@app.route('/user/reports')
@login_required
def user_reports():
    user = get_current_user()
    if user['role'] != 'user':
        return redirect(url_for('index'))
    
    user_data = users_db[user['username']]
    microgrids = [microgrids_db[mg_id] for mg_id in user_data['microgrids'] if mg_id in microgrids_db]
    
    return render_template('user_reports.html', user=user, microgrids=microgrids)

@app.route('/user/alerts')
@login_required
def user_alerts():
    user = get_current_user()
    if user['role'] != 'user':
        return redirect(url_for('index'))
    
    # Sample alerts
    alerts = [
        {'id': 1, 'type': 'warning', 'system': 'Solar Farm 1', 'message': 'Output dropped by 15%', 'time': 'a few minutes ago'},
        {'id': 2, 'type': 'info', 'system': 'Battery Storage 1', 'message': 'Charging cycle completed', 'time': '30 minutes ago'},
        {'id': 3, 'type': 'success', 'system': 'Wind Turbine 1', 'message': 'Operating at optimal efficiency', 'time': '1 hour ago'},
        {'id': 4, 'type': 'error', 'system': 'Solar Farm 1', 'message': 'Sensor malfunction detected', 'time': '2 hours ago'},
    ]
    
    return render_template('user_alerts.html', user=user, alerts=alerts)

@app.route('/api/data')
@login_required
def api_data():
    """Return current sensor data"""
    sensor = get_sensor_data()
    sensor_data_history.append({
        'timestamp': datetime.now().isoformat(),
        'data': sensor
    })
    
    # Keep only last 100 records
    if len(sensor_data_history) > 100:
        sensor_data_history.pop(0)
    
    try:
        # Try to save to database
        from db_config import get_connection
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO energy_data (voltage, current, battery, power) VALUES (%s, %s, %s, %s)",
            (sensor["voltage"], sensor["current"], sensor["battery"], sensor["power"])
        )
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Database error: {e}")
    
    return jsonify(sensor)

@app.route('/api/data/history')
@login_required
def api_data_history():
    """Return sensor data history"""
    return jsonify(sensor_data_history[-24:])  # Last 24 records

@app.route('/api/predict')
@login_required
def api_predict():
    """Predict next power value using linear regression"""
    try:
        if len(sensor_data_history) < 5:
            return jsonify({"predicted_power": 0})
        
        powers = [item['data']['power'] for item in sensor_data_history[-10:]]
        prediction = simple_linear_regression(powers)
        
        return jsonify({"predicted_power": round(float(prediction), 2)})
    except Exception as e:
        print(f"Prediction error: {e}")
        traceback.print_exc()
        return jsonify({"predicted_power": 0})

@app.route('/api/stats')
@login_required
def api_stats():
    """Return dashboard statistics"""
    if not sensor_data_history:
        return jsonify({
            "avg_power": 0,
            "max_power": 0,
            "min_power": 0,
            "avg_battery": 0
        })
    
    recent_data = [item['data'] for item in sensor_data_history[-24:]]
    powers = [item['power'] for item in recent_data]
    batteries = [item['battery'] for item in recent_data]
    
    return jsonify({
        "avg_power": round(sum(powers) / len(powers) if powers else 0, 2),
        "max_power": max(powers) if powers else 0,
        "min_power": min(powers) if powers else 0,
        "avg_battery": round(sum(batteries) / len(batteries) if batteries else 0, 2),
        "current_voltage": recent_data[-1]['voltage'] if recent_data else 0,
        "current_current": recent_data[-1]['current'] if recent_data else 0
    })

@app.route('/api/admin/stats')
@login_required
def api_admin_stats():
    """Return admin dashboard statistics"""
    user = get_current_user()
    if user['role'] != 'admin':
        return {"error": "Unauthorized"}, 403
    
    if not sensor_data_history:
        return jsonify({
            "total_energy": 0,
            "active_systems": 0,
            "system_health": 0,
            "alerts": []
        })
    
    # Calculate statistics from all sensor data
    all_powers = [item['data']['power'] for item in sensor_data_history]
    total_energy = sum(all_powers) / 1000  # Convert to kWh (simplified)
    
    alerts = [
        {"severity": "warning", "message": "Battery at 45%", "system": "Battery Storage"},
        {"severity": "info", "message": "Scheduled maintenance", "system": "Solar Array"}
    ]
    
    return jsonify({
        "total_energy": round(total_energy, 2),
        "active_systems": 2,
        "system_health": 94,
        "alerts": alerts
    })

@app.route('/api/microgrids')
@login_required
def api_microgrids():
    """Return microgrids for current user"""
    user = get_current_user()
    user_data = users_db[user['username']]
    microgrids = []
    
    for mg_id in user_data['microgrids']:
        if mg_id in microgrids_db:
            mg = microgrids_db[mg_id].copy()
            mg['id'] = mg_id
            # Generate random power output
            import random
            mg['current_output'] = round(random.uniform(5, mg['capacity'] * 0.8), 2)
            microgrids.append(mg)
    
    total_power = sum(mg['current_output'] for mg in microgrids)
    total_capacity = sum(mg['capacity'] for mg in microgrids)
    
    return jsonify({
        'microgrids': microgrids,
        'total_power': round(total_power, 2),
        'total_capacity': total_capacity
    })

@app.route('/api/microgrid/<microgrid_id>/data')
@login_required
def api_microgrid_data(microgrid_id):
    """Return data for specific microgrid"""
    user = get_current_user()
    user_data = users_db[user['username']]
    
    if microgrid_id not in user_data['microgrids']:
        return {'error': 'Unauthorized'}, 403
    
    if microgrid_id not in microgrids_db:
        return {'error': 'Microgrid not found'}, 404
    
    import random
    mg = microgrids_db[microgrid_id]
    
    if microgrid_id not in microgrid_history:
        microgrid_history[microgrid_id] = []
    
    # Generate power output
    power_output = round(random.uniform(5, mg['capacity'] * 0.8), 2)
    
    # Calculate consumption (in kWh) - normalized per data point
    consumption = power_output / 60  # Convert power (kW) to hourly consumption
    cost = round(consumption * mg['cost_per_kwh'], 4)
    
    # Update microgrid totals
    mg['today_consumption'] += consumption
    mg['today_cost'] += cost
    mg['peak_demand'] = max(mg['peak_demand'], power_output)
    
    data_point = {
        'timestamp': datetime.now().isoformat(),
        'power': power_output,
        'consumption': round(consumption, 3),  # kWh
        'cost': cost,
        'efficiency': round(random.uniform(85, 98), 1),
        'voltage': round(random.uniform(210, 240), 2),
        'current': round(random.uniform(5, 15), 2)
    }
    
    microgrid_history[microgrid_id].append(data_point)
    
    # Keep only last 50 records
    if len(microgrid_history[microgrid_id]) > 50:
        microgrid_history[microgrid_id].pop(0)
    
    # Track consumption history for trends
    if microgrid_id not in energy_consumption_history:
        energy_consumption_history[microgrid_id] = []
    
    energy_consumption_history[microgrid_id].append({
        'timestamp': data_point['timestamp'],
        'consumption': data_point['consumption'],
        'cost': data_point['cost'],
        'power': power_output
    })
    
    # Keep last 100 records for trend analysis
    if len(energy_consumption_history[microgrid_id]) > 100:
        energy_consumption_history[microgrid_id].pop(0)
    
    return jsonify(data_point)

@app.route('/api/energy/consumption/<microgrid_id>')
@login_required
def api_energy_consumption(microgrid_id):
    """Return energy consumption data for specific microgrid"""
    user = get_current_user()
    user_data = users_db[user['username']]
    
    if microgrid_id not in user_data['microgrids']:
        return {'error': 'Unauthorized'}, 403
    
    if microgrid_id not in microgrids_db:
        return {'error': 'Microgrid not found'}, 404
    
    mg = microgrids_db[microgrid_id]
    history = energy_consumption_history.get(microgrid_id, [])
    
    # Calculate statistics
    total_consumption = sum(h['consumption'] for h in history)
    total_cost = sum(h['cost'] for h in history)
    avg_power = sum(h['power'] for h in history) / len(history) if history else 0
    avg_consumption = total_consumption / len(history) if history else 0
    
    # Get peak demand
    peak_demand = mg['peak_demand']
    
    # Calculate hourly trend (simulate 24 hours)
    hourly_data = []
    for i in range(24):
        # Simulate realistic hourly consumption pattern
        import random
        if 6 <= i <= 18:  # Daytime
            factor = 0.8 + random.uniform(0, 0.4)
        else:  # Nighttime
            factor = 0.3 + random.uniform(0, 0.2)
        
        hourly_consumption = (avg_consumption * factor)
        hourly_data.append({
            'hour': f'{i:02d}:00',
            'consumption': round(hourly_consumption, 3),
            'cost': round(hourly_consumption * mg['cost_per_kwh'], 2)
        })
    
    return jsonify({
        'microgrid_id': microgrid_id,
        'microgrid_name': mg['name'],
        'total_consumption': round(total_consumption, 2),
        'total_cost': round(total_cost, 2),
        'avg_power': round(avg_power, 2),
        'avg_consumption': round(avg_consumption, 3),
        'peak_demand': round(peak_demand, 2),
        'cost_per_kwh': mg['cost_per_kwh'],
        'hourly_trend': hourly_data,
        'history': history[-24:] if len(history) > 0 else []  # Last 24 data points
    })

@app.route('/api/energy/summary')
@login_required
def api_energy_summary():
    """Return total energy consumption summary for current user"""
    user = get_current_user()
    user_data = users_db[user['username']]
    
    total_consumption = 0
    total_cost = 0
    total_peak_demand = 0
    microgrids_summary = []
    
    for mg_id in user_data['microgrids']:
        if mg_id in microgrids_db:
            mg = microgrids_db[mg_id]
            history = energy_consumption_history.get(mg_id, [])
            
            consumption = sum(h['consumption'] for h in history)
            cost = sum(h['cost'] for h in history)
            
            total_consumption += consumption
            total_cost += cost
            total_peak_demand += mg['peak_demand']
            
            microgrids_summary.append({
                'id': mg_id,
                'name': mg['name'],
                'consumption': round(consumption, 2),
                'cost': round(cost, 2),
                'peak_demand': round(mg['peak_demand'], 2)
            })
    
    return jsonify({
        'total_consumption': round(total_consumption, 2),
        'total_cost': round(total_cost, 2),
        'total_peak_demand': round(total_peak_demand, 2),
        'microgrids': microgrids_summary
    })

@app.route('/api/admin/predict/consumption')
@login_required
def api_admin_predict_consumption():
    """Predict next 7 days energy consumption"""
    user = get_current_user()
    if user['role'] != 'admin':
        return {'error': 'Unauthorized'}, 403
    
    # Collect all consumption data
    all_consumption = []
    for mg_id in energy_consumption_history.keys():
        history = energy_consumption_history.get(mg_id, [])
        all_consumption.extend([h['consumption'] for h in history])
    
    if len(all_consumption) < 5:
        # Generate default predictions if not enough data
        predictions = [50 + i * 2.5 for i in range(7)]
    else:
        # Use linear regression for prediction
        recent_consumption = all_consumption[-10:] if len(all_consumption) >= 10 else all_consumption
        trend = simple_linear_regression(recent_consumption)
        avg = sum(all_consumption) / len(all_consumption)
        
        # Generate next 7 days predictions
        predictions = []
        for day in range(7):
            # Simulate realistic daily variation
            import random
            day_variation = random.uniform(0.9, 1.1)
            predicted = avg + (trend * day) + (random.uniform(-5, 5) * day_variation)
            predictions.append(max(0, round(predicted, 2)))
    
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    forecast_data = []
    for i, day in enumerate(days):
        forecast_data.append({
            'day': day,
            'consumption': predictions[i],
            'cost': round(predictions[i] * 0.12, 2)  # Average cost estimate
        })
    
    return jsonify({'forecast': forecast_data})

@app.route('/api/admin/predict/cost')
@login_required
def api_admin_predict_cost():
    """Predict next 30 days cost"""
    user = get_current_user()
    if user['role'] != 'admin':
        return {'error': 'Unauthorized'}, 403
    
    # Collect all cost data
    all_costs = []
    for mg_id in energy_consumption_history.keys():
        history = energy_consumption_history.get(mg_id, [])
        all_costs.extend([h['cost'] for h in history])
    
    if len(all_costs) < 5:
        # Generate default predictions if not enough data
        predictions = [100 + i for i in range(30)]
    else:
        # Use linear regression for cost prediction
        recent_costs = all_costs[-10:] if len(all_costs) >= 10 else all_costs
        trend = simple_linear_regression(recent_costs)
        avg = sum(all_costs) / len(all_costs)
        
        # Generate next 30 days predictions
        predictions = []
        for day in range(30):
            day_variation = 1.0 + (0.1 * (day % 7) / 7)  # Weekly pattern
            predicted = avg + (trend * day) + (5 * day_variation)
            predictions.append(max(0, round(predicted, 2)))
    
    # Monthly summary
    weekly_costs = []
    for week in range(4):
        week_sum = sum(predictions[week*7:(week+1)*7])
        weekly_costs.append({
            'week': f'Week {week + 1}',
            'cost': round(week_sum, 2)
        })
    
    total_predicted = round(sum(predictions), 2)
    
    return jsonify({
        'daily_forecast': predictions,
        'weekly_summary': weekly_costs,
        'total_predicted_cost': total_predicted,
        'average_daily_cost': round(total_predicted / 30, 2)
    })

def simple_linear_regression(powers):
    """Calculate linear regression without numpy/sklearn"""
    n = len(powers)
    x_values = list(range(n))
    
    mean_x = sum(x_values) / n
    mean_y = sum(powers) / n
    
    numerator = sum((x_values[i] - mean_x) * (powers[i] - mean_y) for i in range(n))
    denominator = sum((x_values[i] - mean_x) ** 2 for i in range(n))
    
    if denominator == 0:
        return mean_y
    
    slope = numerator / denominator
    intercept = mean_y - slope * mean_x
    
    next_x = n
    prediction = slope * next_x + intercept
    return prediction

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)
