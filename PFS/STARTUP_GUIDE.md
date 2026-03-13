# 🚀 Quick Startup Guide - AI Export Prediction System

## Step-by-Step Setup

### 1. Test MongoDB Connection First
Before starting the application, let's make sure your MongoDB Atlas connection is working:

```bash
python test_mongodb.py
```

If you see "✅ MongoDB Atlas connection test passed!" - you're good to go!

### 2. Install Dependencies
Run the setup script to install all required packages:

```bash
python setup.py
```

### 3. Start the Application
Launch the system:

```bash
python run.py
```

The application will be available at: **http://localhost:5000**

## 📋 What to Do After Starting

### First Login
1. **Register a new account**:
   - Go to: http://localhost:5000
   - Click "Register"
   - Fill in your details (username, email, password, company)
   - Your first account will be an "Exporter" role

2. **Create an Admin Account** (optional):
   - Register normally first
   - Manually update the user role in MongoDB Atlas:
     - Go to your MongoDB Atlas dashboard
     - Browse collections → users
     - Find your user and change `"role": "exporter"` to `"role": "admin"`

### Test the System
1. **Upload Sample Data**:
   - Login and go to "Upload Data"
   - Download the sample CSV template
   - Upload it to test the system

2. **Make Predictions**:
   - Go to "Predictions" tab
   - Enter: Product = "Electronics", Country = "USA"
   - Click "Generate Prediction"

3. **View Dashboard**:
   - Check the dashboard for charts and analytics

## 🔧 Troubleshooting

### If MongoDB Connection Fails:

1. **Check IP Whitelist**:
   - Go to MongoDB Atlas dashboard
   - Network Access → Add your current IP
   - Or use "0.0.0.0/0" for allow all (development only)

2. **Verify Credentials**:
   - Username: `Ezhil`
   - Password: `Ezhil@2005` 
   - Check if these are correct in MongoDB Atlas

3. **Test Connection**:
   ```bash
   python test_mongodb.py
   ```

### If Application Won't Start:

1. **Check Dependencies**:
   ```bash
   python setup.py
   ```

2. **Check Port Availability**:
   - Make sure port 5000 is available
   - Close any other applications using this port

### If Predictions Don't Work:
- Upload some CSV data first (the models need historical data)
- Make sure your CSV has the required columns:
  - product, country, quantity, date, delivery_days

## 📊 Sample Data Format

Create a CSV file with this structure:

```csv
product,country,quantity,date,delivery_days
Electronics,USA,500,2024-01-15,25
Textiles,UK,1200,2024-01-20,18
Machinery,Germany,75,2024-01-25,32
Chemicals,France,300,2024-02-01,22
Food Products,Canada,800,2024-02-05,15
```

## 🎯 Key Features to Test

### For Exporters:
1. **Upload Historical Data** → Upload CSV files
2. **Generate Predictions** → Get demand forecasts and delivery estimates
3. **View Analytics** → Interactive dashboard with charts
4. **Export Results** → Download prediction results

### For Admins:
1. **User Management** → View and manage users
2. **System Stats** → Monitor application performance
3. **Data Overview** → See all uploaded data and predictions

## 🔍 Monitoring & Logs

- **Connection Status**: Visit http://localhost:5000/connection-status
- **Application Logs**: Check console output
- **MongoDB Logs**: Check MongoDB Atlas logs in their dashboard

## 🆘 Need Help?

If you encounter issues:

1. **Check MongoDB Atlas Dashboard**:
   - Make sure cluster is running
   - Verify IP whitelist includes your current IP
   - Check connection limits

2. **Run Connection Test**:
   ```bash
   python test_mongodb.py
   ```

3. **Check Environment File**:
   - Ensure `.env` file exists and has correct MongoDB URI
   - Verify no extra spaces or characters in connection string

4. **Restart Application**:
   - Stop with Ctrl+C
   - Run `python run.py` again

## ✅ Success Checklist

- [ ] MongoDB connection test passes
- [ ] Application starts without errors
- [ ] Can register and login
- [ ] Can upload CSV data
- [ ] Can generate predictions
- [ ] Dashboard shows charts and data
- [ ] Connection status shows "connected"

---

**🎉 Once everything is working, you'll have a fully functional AI-powered export prediction system!**

The system will help you:
- Predict product demand in different countries
- Estimate delivery times for shipments
- Analyze trends and patterns in your export data
- Make data-driven decisions for export planning