# AI-Powered Export Demand & Delivery Time Prediction System

## Project Overview
A Flask-based web application with MongoDB that helps exporters predict product demand in target countries and estimate shipment delivery times using machine learning models.

## Technology Stack
- **Backend**: Python Flask
- **Database**: MongoDB
- **ML/AI**: Scikit-learn, Pandas, NumPy
- **Frontend**: HTML, CSS, JavaScript, Chart.js (for graphs)
- **Authentication**: Flask-Login
- **File Processing**: CSV handling for historical data (2010-2025)

## Key Features
1. **User Authentication**: 
   - Exporters can log in and manage their data
   - Admin panel for system management

2. **Data Management**:
   - CSV upload functionality for historical export data
   - Data validation and processing
   - Historical data spanning 2010-2025

3. **ML Predictions**:
   - Product demand prediction for target countries
   - Shipment delivery time estimation
   - Model training and evaluation

4. **Dashboard & Visualization**:
   - Interactive graphs and charts
   - Prediction results display
   - Export planning insights

## Project Structure
- `/app` - Main Flask application
- `/models` - ML models and training scripts  
- `/static` - CSS, JS, images
- `/templates` - HTML templates
- `/data` - CSV files and processed data
- `/config` - Configuration files
- `/tests` - Unit tests

## Development Goals
- Help exporters plan better shipments
- Reduce delivery delays through better predictions
- Provide actionable insights through data visualization