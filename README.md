# ShadowTrace - Real-Time Deepfake & Anomaly Hunter

A professional, production-ready web application for detecting deepfakes and anomalies in real-time. Built with React, FastAPI, and PostgreSQL.

## 🚀 Features

### Frontend
- **Dark Theme UI**: Professional black/white/navy color scheme
- **Real-time Dashboard**: Live threat monitoring with animated charts
- **Threat Radar Chart**: Interactive radar visualization of attack patterns
- **Explainable Alerts Panel**: Detailed anomaly reports with impact analysis
- **World Map Visualization**: Attack sources by country with real-time updates
- **Activity Logs Table**: Sortable, filterable user activity monitoring
- **Responsive Design**: Fully responsive across all devices
- **Smooth Animations**: Framer Motion powered transitions

### Backend
- **FastAPI REST API**: High-performance async API
- **JWT Authentication**: Secure user authentication and authorization
- **Real-time WebSockets**: Live data streaming for dashboard updates
- **Anomaly Detection**: ML-powered behavioral anomaly detection using Isolation Forest
- **Deepfake Detection**: AI-powered deepfake detection with detailed analysis
- **PostgreSQL Database**: Robust data persistence with proper relationships
- **Data Ingestion API**: Simulated real-time log processing

### Security Features
- **Multi-layer Authentication**: JWT tokens with secure password hashing
- **Role-based Access Control**: Admin and analyst user roles
- **Input Validation**: Comprehensive data validation and sanitization
- **CORS Protection**: Configured cross-origin resource sharing
- **SQL Injection Prevention**: SQLAlchemy ORM with parameterized queries

## 🛠️ Tech Stack

### Frontend
- **React 18** with TypeScript
- **TailwindCSS** for styling
- **shadcn/ui** for UI components
- **Recharts** for data visualization
- **Framer Motion** for animations
- **Lucide React** for icons

### Backend
- **FastAPI** for API framework
- **SQLAlchemy** for ORM
- **PostgreSQL** for database
- **Pydantic** for data validation
- **JWT** for authentication
- **WebSockets** for real-time communication
- **Scikit-learn** for ML models

### Infrastructure
- **Docker** for containerization
- **Docker Compose** for orchestration
- **PostgreSQL** for data persistence
- **Redis** for caching (optional)

## 📋 Prerequisites

- Node.js 18+ and npm
- Python 3.12+
- PostgreSQL 14+
- Docker and Docker Compose (optional)

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd deepf
   ```

2. **Start all services**
   ```bash
   docker-compose up --build
   ```

3. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Option 2: Manual Setup

#### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL**
   ```bash
   # Install PostgreSQL (if not already installed)
   # Create database
   createdb shadowtrace
   ```

5. **Seed the database**
   ```bash
   python seed_data.py
   ```

6. **Start the backend server**
   ```bash
   uvicorn main:app --reload
   ```

#### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the development server**
   ```bash
   npm start
   ```

## 🔐 Default Credentials

- **Admin User**: admin@shadowtrace.com / admin123
- **Analyst User**: analyst@shadowtrace.com / analyst123

## 📊 API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user info

### Dashboard
- `GET /api/dashboard/stats` - Dashboard statistics
- `GET /api/dashboard/alerts` - Get alerts with filtering
- `GET /api/dashboard/activity-logs` - Get activity logs
- `GET /api/dashboard/threat-radar` - Threat radar data
- `GET /api/dashboard/world-map` - World map data

### Deepfake Detection
- `POST /api/deepfake/analyze` - Analyze media for deepfakes
- `GET /api/deepfake/detections` - Get detection results
- `PUT /api/deepfake/detections/{id}/verify` - Verify detection

### Anomaly Detection
- `POST /api/anomaly/detect` - Run anomaly detection
- `GET /api/anomaly/alerts` - Get anomaly alerts
- `GET /api/anomaly/patterns` - Get anomaly patterns

### WebSocket
- `WS /api/ws/dashboard` - Real-time dashboard updates
- `WS /api/ws/alerts` - Real-time alert notifications
- `WS /api/ws/threat-radar` - Real-time threat radar data
- `WS /api/ws/activity-logs` - Real-time activity log streaming

## 🏗️ Project Structure

```
deepf/
├── frontend/                 # React frontend
│   ├── src/
│   │   ├── components/      # React components
│   │   │   ├── ui/         # shadcn/ui components
│   │   │   ├── dashboard/  # Dashboard components
│   │   │   └── charts/     # Chart components
│   │   ├── lib/            # Utility functions
│   │   └── App.tsx         # Main app component
│   ├── public/             # Static assets
│   └── package.json        # Frontend dependencies
├── backend/                 # FastAPI backend
│   ├── api/                # API routes
│   │   ├── routes/         # Route handlers
│   │   └── middleware/     # Custom middleware
│   ├── database/           # Database configuration
│   ├── models/             # SQLAlchemy models
│   ├── schemas/            # Pydantic schemas
│   ├── services/           # Business logic
│   ├── main.py             # FastAPI app
│   └── requirements.txt    # Backend dependencies
├── database/               # Database scripts
├── docker-compose.yml      # Docker orchestration
└── README.md              # This file
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/shadowtrace
SECRET_KEY=your-super-secret-key-here
DEBUG=True
```

### Database Configuration

The application uses PostgreSQL with the following default settings:
- Database: `shadowtrace`
- User: `postgres`
- Password: `password`
- Host: `localhost`
- Port: `5432`

## 🚀 Deployment

### Production Deployment

1. **Update environment variables** for production
2. **Use a production database** (not the default local PostgreSQL)
3. **Configure proper CORS settings**
4. **Set up SSL/TLS certificates**
5. **Use a reverse proxy** (nginx) for production

### Docker Production

```bash
# Build production images
docker-compose -f docker-compose.prod.yml up --build

# Run in background
docker-compose -f docker-compose.prod.yml up -d
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation at `/docs` endpoint

## 🔮 Future Enhancements

- [ ] Advanced ML models for deepfake detection
- [ ] Real-time video streaming analysis
- [ ] Mobile application
- [ ] Advanced reporting and analytics
- [ ] Integration with external threat intelligence feeds
- [ ] Multi-tenant architecture
- [ ] Advanced user management and permissions
- [ ] Automated response and remediation
