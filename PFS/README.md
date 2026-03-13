# AI-Powered Export Demand & Delivery Time Prediction System

A sophisticated Flask web application that helps exporters predict product demand in target countries and estimate shipment delivery times using advanced machine learning models.

## 🚀 Features

### Core Functionality
- **User Authentication**: Secure login system for exporters and administrators
- **CSV Data Upload**: Easy upload and processing of historical export data (2010-2025)
- **AI-Powered Predictions**: 
  - Product demand forecasting for target countries
  - Shipment delivery time estimation
- **Interactive Dashboard**: Real-time analytics and visualizations
- **Admin Panel**: System management and user oversight

### Machine Learning Models
- **Demand Predictor**: Random Forest model analyzing seasonal patterns, country preferences, and historical trends
- **Delivery Time Predictor**: Advanced ML model considering geographic distance, seasonal variations, product complexity, and shipment size

### Visualization & Analytics
- Interactive charts using Chart.js
- Trend analysis and forecasting
- Country-wise performance metrics
- Seasonal variation insights

## 🛠️ Technology Stack

- **Backend**: Python Flask
- **Database**: MongoDB with PyMongo
- **ML/AI**: Scikit-learn, Pandas, NumPy
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Charts**: Chart.js
- **Authentication**: Flask-Login
- **File Processing**: CSV handling with pandas

## 📋 Prerequisites

- Python 3.8 or higher
- MongoDB 4.0 or higher
- pip (Python package installer)

## 🔧 Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd "PFS expo1"
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up MongoDB
- Install MongoDB locally or use MongoDB Atlas
- Create a database named `export_prediction_db`

### 5. Environment Configuration
- Copy `.env.example` to `.env`
- Update the configuration values:

```env
SECRET_KEY=your-super-secret-key-change-this-in-production
MONGO_URI=mongodb://localhost:27017/export_prediction_db
FLASK_ENV=development
FLASK_DEBUG=True
```

### 6. Create Required Directories
```bash
mkdir uploads logs
```

## 🚀 Running the Application

### Development Mode
```bash
python app.py
```

The application will be available at `http://localhost:5000`

### Production Mode
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 📊 Sample Data Format

Your CSV files should contain the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| product | Product name or code | Electronics |
| country | Target export country | USA |
| quantity | Export quantity (numeric) | 500 |
| date | Export date (YYYY-MM-DD) | 2024-01-15 |
| delivery_days | Actual delivery time in days | 25 |

### Sample CSV Content:
```csv
product,country,quantity,date,delivery_days
Electronics,USA,500,2024-01-15,25
Textiles,UK,1200,2024-01-20,18
Machinery,Germany,75,2024-01-25,32
Chemicals,France,300,2024-02-01,22
Food Products,Canada,800,2024-02-05,15
```

## 👥 User Roles

### Exporter
- Upload and manage export data
- Generate demand and delivery predictions
- View personal analytics dashboard
- Export prediction results

### Administrator
- Manage all users and data
- View system-wide statistics
- Access system management tools
- Monitor application health

## 🧠 Machine Learning Models

### Demand Prediction Model
- **Algorithm**: Random Forest Regressor
- **Features**: 
  - Product category
  - Target country
  - Seasonal patterns (month, quarter)
  - Historical trends
  - Product-country interactions

### Delivery Time Prediction Model
- **Algorithm**: Random Forest Regressor
- **Features**:
  - Geographic distance
  - Product complexity
  - Shipment quantity
  - Seasonal variations
  - Day of week effects
  - Historical delivery patterns

## 📱 API Endpoints

### Authentication
- `POST /login` - User login
- `POST /register` - User registration
- `GET /logout` - User logout

### Data Management
- `POST /upload` - Upload CSV data
- `GET /dashboard` - Dashboard data
- `POST /api/predict` - Generate predictions

### Admin
- `GET /admin` - Admin panel
- `GET /api/dashboard/stats` - System statistics

## 🎨 Features in Detail

### Dashboard
- Real-time statistics cards
- Interactive demand trend charts
- Delivery time distribution analysis
- Recent activity feed
- Quick action buttons

### Prediction Engine
- Single product-country predictions
- Multi-month trend forecasting
- Seasonal variation analysis
- Country ranking by delivery speed
- Confidence scores for all predictions

### Data Upload
- Drag-and-drop file interface
- Real-time CSV preview
- Data validation and error reporting
- Progress tracking
- Sample data download

## 🔒 Security Features

- Password hashing with Werkzeug
- Session management with Flask-Login
- CSRF protection
- File upload validation
- Input sanitization

## 📈 Performance Optimization

- Model caching for faster predictions
- Efficient data processing with pandas
- Responsive design for mobile devices
- Lazy loading for large datasets
- Background processing for file uploads

## 🧪 Testing the Models

To test the ML models independently:

```bash
# Test demand prediction model
cd models
python demand_predictor.py

# Test delivery time prediction model
python delivery_predictor.py
```

## 📝 Development Roadmap

### Phase 1 (Current)
- ✅ Basic Flask application
- ✅ User authentication
- ✅ CSV upload and processing
- ✅ ML model implementation
- ✅ Dashboard and visualizations

### Phase 2 (Planned)
- [ ] Real-time data integration
- [ ] Advanced model ensembling
- [ ] Email notifications
- [ ] Export scheduling
- [ ] Mobile app support

### Phase 3 (Future)
- [ ] Multi-language support
- [ ] Advanced analytics
- [ ] Third-party API integrations
- [ ] Automated model retraining
- [ ] Enterprise features

## 🐛 Troubleshooting

### Common Issues

1. **MongoDB Connection Error**
   - Check if MongoDB is running
   - Verify the connection URI in `.env`

2. **Model Training Errors**
   - Ensure CSV data has required columns
   - Check for missing or invalid data

3. **File Upload Issues**
   - Verify upload folder permissions
   - Check file size limits (16MB default)

### Logs
Application logs are stored in `logs/app.log`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙋‍♂️ Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the troubleshooting section

## 🎯 Use Cases

### For Export Companies
- Optimize inventory planning
- Reduce delivery delays
- Improve customer satisfaction
- Better resource allocation

### For Supply Chain Managers
- Predict bottlenecks
- Optimize shipping routes
- Plan seasonal demand
- Risk management

### For Business Analysts
- Market trend analysis
- Performance benchmarking
- ROI optimization
- Strategic planning

---

**Built with ❤️ for smarter export planning**"# Export-demand-prediction" 
