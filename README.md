# Microgrid Monitoring System

A comprehensive Flask-based web application for monitoring and managing distributed energy resources (microgrids) with real-time analytics, user authentication, and role-based access control.

## Features

- **User Authentication**: Secure login/register system with password hashing
- **Role-Based Access Control**: Separate admin and user dashboards
- **Real-Time Monitoring**: Live energy generation and consumption tracking
- **Microgrid Management**: Monitor multiple microgrids (Solar, Wind, Battery Storage)
- **Analytics & Reports**: Generate insights from historical data
- **Alert System**: Real-time alerts for system anomalies
- **Admin Controls**: Manage users, systems, and configurations
- **Energy Predictions**: ML-based consumption and cost predictions

## Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Charts**: Chart.js for data visualization
- **Database**: In-memory storage (can be extended to MySQL/PostgreSQL)
- **Authentication**: Werkzeug for password hashing

## Installation

### Prerequisites
- Python 3.8+
- Git
- pip (Python package manager)

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/MicrogridMonitor.git
cd MicrogridMonitor
```

2. **Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python app.py
```

5. **Access the application**
- Open your browser and go to `http://127.0.0.1:5000`

## Demo Credentials

To test the application:
- **Admin Account**: username: `admin`, password: `admin123`
- **User Account**: username: `user1`, password: `user123`

## Project Structure

```
.
├── app.py                      # Main Flask application
├── db_config.py               # Database configuration
├── sensor_simulator.py         # Sensor data simulation
├── requirements.txt            # Python dependencies
├── static/
│   ├── css/
│   │   └── style.css          # Custom stylesheets
│   └── script.js              # Frontend JavaScript
└── templates/
    ├── index.html
    ├── login.html
    ├── register.html
    ├── admin_dashboard.html
    ├── admin_reports.html
    ├── admin_analysis.html
    ├── admin_alerts.html
    ├── admin_settings.html
    ├── manage_users.html
    ├── manage_systems.html
    ├── user_dashboard.html
    ├── user_reports.html
    ├── user_alerts.html
    └── profile.html
```

## Key Features

### Admin Dashboard
- System health overview
- Total users and active systems count
- Energy generation charts
- Alert management
- User and system management

### User Dashboard
- Personal energy statistics
- Individual microgrid monitoring
- Energy consumption tracking
- Cost analysis
- Personalized alerts and reports

## Sample Data

The application includes pre-configured microgrids with sample data:
- **Solar Farm 1**: 35.5 kW output, 65.2 kWh consumption
- **Battery Storage 1**: 28.3 kW output, 72.5 kWh consumption
- **Wind Farm 1**: 52.1 kW output, 85.3 kWh consumption

## API Endpoints

- `GET /api/data` - Get real-time sensor data
- `GET /api/stats` - Get energy statistics
- `GET /api/microgrids` - List all microgrids
- `GET /api/microgrid/<id>/data` - Get microgrid-specific data
- `POST /api/predict` - Get consumption predictions

## Development

### Running in Debug Mode
The application runs with Flask debug mode enabled for development:
```bash
python app.py
```

### Database Schema
Currently using in-memory storage. To extend with MySQL:
1. Update `db_config.py` with database credentials
2. Modify `app.py` to use SQLAlchemy ORM

## Future Enhancements

- [ ] Database persistence (MySQL/PostgreSQL)
- [ ] Advanced ML models for prediction
- [ ] Mobile app integration
- [ ] IoT sensor integration
- [ ] Real-time WebSocket updates
- [ ] Cost optimization algorithms

## Security Considerations

- Passwords are hashed using Werkzeug
- Session-based authentication
- CSRF protection recommended for production
- Use environment variables for sensitive data
- Deploy with WSGI server (Gunicorn/uWSGI) in production

## Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss proposed changes.

## License

This project is open source and available under the MIT License.

## Support

For issues or questions, please create an issue in the GitHub repository.

## Author

Created for AI ECE Project

---

**Note**: This is a development version. For production deployment, use a production WSGI server and proper database backend.
