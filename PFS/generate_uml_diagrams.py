#!/usr/bin/env python3
"""
UML Diagram Generator for PFS Export Prediction System
Generates comprehensive UML diagrams using PlantUML syntax
"""

import os
from datetime import datetime

def generate_class_diagram():
    """Generate Class Diagram for the system"""
    return """
@startuml PFS_Class_Diagram
!theme plain
skinparam backgroundColor #FFFFFF
skinparam classBackgroundColor #F8FAFC
skinparam classBorderColor #3B82F6

title PFS Export Prediction System - Class Diagram

package "Flask Application" {
    class FlaskApp {
        +app: Flask
        +config: Config
        +mongo: MongoWrapper
        +login_manager: LoginManager
        --
        +run()
        +initialize_models()
        +create_upload_folder()
    }
}

package "Models" {
    class DemandPredictor {
        -model: RandomForestRegressor
        -label_encoders: dict
        -scaler: StandardScaler
        -feature_columns: list
        -is_trained: bool
        --
        +train(data: DataFrame): dict
        +predict(product: str, country: str): dict
        +predict_trend(product: str, country: str, months: int): list
        +save_model(filepath: str): void
        +load_model(filepath: str): bool
        -prepare_features(df: DataFrame): tuple
        -generate_fallback_trend(months: int): list
    }

    class DeliveryTimePredictor {
        -model: RandomForestRegressor
        -label_encoders: dict
        -scaler: StandardScaler
        -feature_columns: list
        -country_distances: dict
        -is_trained: bool
        --
        +train(data: DataFrame): dict
        +predict(product: str, country: str, quantity: int): dict
        +predict_seasonal_trends(product: str, country: str): list
        +get_country_rankings(product: str): list
        +save_model(filepath: str): void
        +load_model(filepath: str): bool
        -prepare_features(df: DataFrame): tuple
        -get_season(month: int): int
    }
}

package "Authentication" {
    class User {
        +id: str
        +username: str
        +email: str
        +role: str
        +company: str
        --
        +get_id(): str
        +is_authenticated(): bool
        +is_active(): bool
        +is_anonymous(): bool
    }

    class LoginManager {
        +login_view: str
        +login_message: str
        --
        +init_app(app: Flask): void
        +user_loader(callback): void
    }
}

package "Database" {
    class MongoWrapper {
        +client: MongoClient
        +db: Database
        --
        +users: Collection
        +exports: Collection
        +predictions: Collection
    }

    class ExportData {
        +user_id: ObjectId
        +product: str
        +country: str
        +quantity: int
        +date: datetime
        +delivery_days: int
        +upload_date: datetime
        +filename: str
    }

    class PredictionData {
        +user_id: ObjectId
        +product: str
        +country: str
        +quantity: int
        +predicted_demand: int
        +predicted_delivery_days: int
        +confidence: float
        +urgency_level: str
        +prediction_date: datetime
    }
}

package "Configuration" {
    class Config {
        +SECRET_KEY: str
        +MONGO_URI: str
        +UPLOAD_FOLDER: str
        +MAX_CONTENT_LENGTH: int
        --
        +debug_config(): void
    }
}

package "Chart Generation" {
    class ChartGenerator {
        --
        +generate_demand_forecast_trend(): str
        +generate_market_intelligence_graph(): str
        +generate_ml_analytics_dashboard(): str
    }
}

' Relationships
FlaskApp --> Config
FlaskApp --> MongoWrapper
FlaskApp --> DemandPredictor
FlaskApp --> DeliveryTimePredictor
FlaskApp --> LoginManager
FlaskApp --> ChartGenerator

MongoWrapper --> ExportData
MongoWrapper --> PredictionData
MongoWrapper --> User

LoginManager --> User

DemandPredictor --> ExportData
DeliveryTimePredictor --> ExportData

@enduml
"""

def generate_sequence_diagram():
    """Generate Sequence Diagram for prediction workflow"""
    return """
@startuml PFS_Sequence_Diagram
!theme plain
skinparam backgroundColor #FFFFFF

title PFS Export Prediction System - Prediction Workflow

actor User
participant "Flask App" as App
participant "Authentication" as Auth
participant "DemandPredictor" as DP
participant "DeliveryPredictor" as DelP
participant "MongoDB" as DB
participant "ChartGenerator" as Chart

User -> App: POST /api/predict
App -> Auth: Check authentication
Auth -> App: User authenticated

App -> DP: predict(product, country)
DP -> DP: prepare_features()
DP -> DP: model.predict()
DP -> App: prediction_result

App -> DelP: predict(product, country, quantity)
DelP -> DelP: prepare_features()
DelP -> DelP: model.predict()
DelP -> App: delivery_result

App -> DP: predict_trend(product, country, timeframe)
DP -> App: trend_data

App -> Chart: generate_market_intelligence_graph()
Chart -> App: chart_base64

App -> Chart: generate_ml_analytics_dashboard()
Chart -> App: dashboard_chart

App -> DB: store_prediction()
DB -> App: success

App -> User: JSON response with predictions and charts

@enduml
"""

def generate_upload_sequence():
    """Generate Sequence Diagram for file upload workflow"""
    return """
@startuml PFS_Upload_Sequence
!theme plain
skinparam backgroundColor #FFFFFF

title PFS Export Prediction System - File Upload Workflow

actor User
participant "Flask App" as App
participant "Authentication" as Auth
participant "File Handler" as FH
participant "Pandas" as PD
participant "MongoDB" as DB
participant "ML Models" as ML

User -> App: POST /upload (CSV file)
App -> Auth: Check authentication
Auth -> App: User authenticated

App -> FH: secure_filename()
FH -> App: safe_filename

App -> FH: save_file()
FH -> App: file_saved

App -> PD: read_csv()
PD -> App: dataframe

App -> App: validate_columns()
App -> App: validate_data_types()

App -> PD: to_datetime(date)
PD -> App: parsed_dates

App -> PD: to_numeric(quantity)
PD -> App: numeric_quantities

App -> App: add_metadata()

App -> DB: insert_many(records)
DB -> App: insertion_result

App -> ML: Optional model retraining
ML -> App: training_complete

App -> FH: cleanup_temp_file()
FH -> App: file_removed

App -> User: Success message with record count

@enduml
"""

def generate_component_diagram():
    """Generate Component Diagram showing system architecture"""
    return """
@startuml PFS_Component_Diagram
!theme plain
skinparam backgroundColor #FFFFFF
skinparam componentBackgroundColor #F8FAFC
skinparam componentBorderColor #3B82F6

title PFS Export Prediction System - Component Architecture

package "Frontend Layer" {
    [HTML Templates] as Templates
    [CSS Styles] as CSS
    [JavaScript] as JS
    [Chart.js] as ChartJS
}

package "Web Layer" {
    [Flask Application] as Flask
    [Route Handlers] as Routes
    [Authentication] as Auth
    [File Upload Handler] as Upload
}

package "Business Logic" {
    [Demand Predictor] as DP
    [Delivery Predictor] as DelP
    [Chart Generator] as Charts
    [Data Validator] as Validator
}

package "Data Layer" {
    [MongoDB Atlas] as MongoDB
    [Model Storage] as Models
    [File Storage] as Files
}

package "External Libraries" {
    [Scikit-learn] as SKL
    [Pandas] as Pandas
    [NumPy] as NumPy
    [Matplotlib] as MPL
    [Plotly] as Plotly
}

' Frontend connections
Templates --> Flask : HTTP Requests
CSS --> Templates : Styling
JS --> Templates : Interactivity
ChartJS --> JS : Data Visualization

' Web layer connections
Flask --> Routes : Request Routing
Routes --> Auth : User Authentication
Routes --> Upload : File Processing
Routes --> DP : Demand Predictions
Routes --> DelP : Delivery Predictions
Routes --> Charts : Chart Generation

' Business logic connections
DP --> SKL : ML Algorithms
DelP --> SKL : ML Algorithms
Charts --> MPL : Static Charts
Charts --> Plotly : Interactive Charts
Validator --> Pandas : Data Validation

' Data layer connections
Routes --> MongoDB : Data Storage
DP --> Models : Model Persistence
DelP --> Models : Model Persistence
Upload --> Files : File Storage

' External library usage
DP --> Pandas : Data Processing
DP --> NumPy : Numerical Operations
DelP --> Pandas : Data Processing
DelP --> NumPy : Numerical Operations

@enduml
"""

def generate_deployment_diagram():
    """Generate Deployment Diagram showing system deployment"""
    return """
@startuml PFS_Deployment_Diagram
!theme plain
skinparam backgroundColor #FFFFFF
skinparam nodeBackgroundColor #F8FAFC
skinparam nodeBorderColor #3B82F6

title PFS Export Prediction System - Deployment Architecture

node "Client Browser" {
    [Web Interface]
    [JavaScript Engine]
    [Chart Renderer]
}

node "Flask Server" {
    [Flask Application]
    [Gunicorn WSGI]
    [Static Files]
}

node "Application Server" {
    [Python Runtime]
    [ML Models]
    [File Storage]
    [Logs]
}

cloud "MongoDB Atlas" {
    database "export_prediction_db" {
        [users]
        [exports]
        [predictions]
    }
}

cloud "External Services" {
    [Email Service]
    [Weather API]
    [Shipping API]
}

' Connections
[Web Interface] --> [Flask Application] : HTTPS
[Flask Application] --> [Python Runtime] : Process Calls
[Python Runtime] --> [ML Models] : Model Loading
[Flask Application] --> export_prediction_db : MongoDB Connection
[Flask Application] --> [External Services] : API Calls

' Protocols
[Web Interface] : HTTP/HTTPS
[Flask Application] : TCP/IP
export_prediction_db : MongoDB Protocol
[External Services] : REST APIs

@enduml
"""

def generate_use_case_diagram():
    """Generate Use Case Diagram"""
    return """
@startuml PFS_UseCase_Diagram
!theme plain
skinparam backgroundColor #FFFFFF
skinparam actorBackgroundColor #F8FAFC
skinparam usecaseBackgroundColor #F8FAFC

title PFS Export Prediction System - Use Cases

left to right direction

actor "Exporter" as Exporter
actor "Admin" as Admin
actor "System" as System

rectangle "PFS Export Prediction System" {
    usecase "Register Account" as UC1
    usecase "Login" as UC2
    usecase "Upload CSV Data" as UC3
    usecase "Predict Demand" as UC4
    usecase "Predict Delivery Time" as UC5
    usecase "View Dashboard" as UC6
    usecase "Generate Reports" as UC7
    usecase "Manage Users" as UC8
    usecase "Monitor System" as UC9
    usecase "Train ML Models" as UC10
    usecase "Generate Charts" as UC11
    usecase "Validate Data" as UC12
}

' Exporter use cases
Exporter --> UC1
Exporter --> UC2
Exporter --> UC3
Exporter --> UC4
Exporter --> UC5
Exporter --> UC6
Exporter --> UC7

' Admin use cases
Admin --> UC2
Admin --> UC6
Admin --> UC8
Admin --> UC9

' System use cases
System --> UC10
System --> UC11
System --> UC12

' Relationships
UC3 ..> UC12 : includes
UC4 ..> UC10 : includes
UC5 ..> UC10 : includes
UC7 ..> UC11 : includes

@enduml
"""

def generate_activity_diagram():
    """Generate Activity Diagram for prediction process"""
    return """
@startuml PFS_Activity_Diagram
!theme plain
skinparam backgroundColor #FFFFFF

title PFS Export Prediction System - Prediction Process

start

:User enters prediction parameters;
:Product, Country, Quantity, Timeframe;

if (User authenticated?) then (yes)
    :Validate input parameters;
    
    if (Parameters valid?) then (yes)
        :Load trained ML models;
        
        if (Models available?) then (yes)
            fork
                :Generate demand prediction;
                :Calculate confidence score;
            fork again
                :Generate delivery prediction;
                :Determine urgency level;
            fork again
                :Generate trend forecast;
                :Create time series data;
            end fork
            
            :Combine prediction results;
            :Generate visualization charts;
            :Store prediction in database;
            :Return JSON response;
        else (no)
            :Use fallback predictions;
            :Generate mock data;
        endif
    else (no)
        :Return validation error;
    endif
else (no)
    :Redirect to login;
endif

stop

@enduml
"""

def generate_state_diagram():
    """Generate State Diagram for ML model lifecycle"""
    return """
@startuml PFS_State_Diagram
!theme plain
skinparam backgroundColor #FFFFFF
skinparam stateBackgroundColor #F8FAFC

title PFS Export Prediction System - ML Model State Lifecycle

[*] --> Uninitialized

Uninitialized --> Loading : load_model()
Uninitialized --> Training : train()

Loading --> Trained : success
Loading --> Failed : error
Loading --> Uninitialized : reset()

Training --> Trained : success
Training --> Failed : error
Training --> Uninitialized : reset()

Trained --> Predicting : predict()
Trained --> Saving : save_model()
Trained --> Retraining : retrain()

Predicting --> Trained : complete
Predicting --> Failed : error

Saving --> Trained : success
Saving --> Failed : error

Retraining --> Trained : success
Retraining --> Failed : error

Failed --> Uninitialized : reset()
Failed --> Loading : retry_load()
Failed --> Training : retry_train()

Trained : Model ready for predictions
Trained : Features prepared
Trained : Scalers fitted

@enduml
"""

def save_diagrams():
    """Save all UML diagrams to files"""
    diagrams = {
        'class_diagram.puml': generate_class_diagram(),
        'sequence_diagram.puml': generate_sequence_diagram(),
        'upload_sequence.puml': generate_upload_sequence(),
        'component_diagram.puml': generate_component_diagram(),
        'deployment_diagram.puml': generate_deployment_diagram(),
        'usecase_diagram.puml': generate_use_case_diagram(),
        'activity_diagram.puml': generate_activity_diagram(),
        'state_diagram.puml': generate_state_diagram()
    }
    
    # Create UML directory
    uml_dir = 'uml_diagrams'
    os.makedirs(uml_dir, exist_ok=True)
    
    print("=== PFS Export Prediction System - UML Diagram Generator ===")
    print(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    for filename, content in diagrams.items():
        filepath = os.path.join(uml_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"[OK] Generated: {filepath}")
    
    # Generate README for UML diagrams
    readme_content = generate_uml_readme()
    readme_path = os.path.join(uml_dir, 'README.md')
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print(f"[OK] Generated: {readme_path}")
    
    print()
    print("=== How to Use ===")
    print("1. Install PlantUML: https://plantuml.com/download")
    print("2. Generate images: java -jar plantuml.jar *.puml")
    print("3. Or use online: http://www.plantuml.com/plantuml/")
    print("4. Copy .puml content to online editor for instant visualization")

def generate_uml_readme():
    """Generate README for UML diagrams"""
    return f"""# PFS Export Prediction System - UML Diagrams

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overview
This directory contains comprehensive UML diagrams for the PFS Export Prediction System, documenting the system architecture, workflows, and component relationships.

## Diagrams

### 1. Class Diagram (`class_diagram.puml`)
- **Purpose**: Shows the static structure of the system
- **Content**: Classes, attributes, methods, and relationships
- **Key Components**: Flask app, ML models, authentication, database entities

### 2. Sequence Diagram (`sequence_diagram.puml`)
- **Purpose**: Illustrates the prediction workflow
- **Content**: Interaction between user, Flask app, ML models, and database
- **Flow**: Authentication → Prediction → Chart generation → Response

### 3. Upload Sequence (`upload_sequence.puml`)
- **Purpose**: Documents the file upload process
- **Content**: CSV upload, validation, processing, and storage
- **Flow**: File upload → Validation → Database storage → Cleanup

### 4. Component Diagram (`component_diagram.puml`)
- **Purpose**: Shows system architecture and component dependencies
- **Content**: Frontend, web layer, business logic, data layer
- **Dependencies**: External libraries and services

### 5. Deployment Diagram (`deployment_diagram.puml`)
- **Purpose**: Illustrates system deployment architecture
- **Content**: Client browser, Flask server, MongoDB Atlas
- **Infrastructure**: Servers, databases, external services

### 6. Use Case Diagram (`usecase_diagram.puml`)
- **Purpose**: Documents system functionality from user perspective
- **Actors**: Exporter, Admin, System
- **Use Cases**: Registration, prediction, data management

### 7. Activity Diagram (`activity_diagram.puml`)
- **Purpose**: Shows the prediction process workflow
- **Content**: Decision points, parallel processing, error handling
- **Flow**: Input validation → ML processing → Result generation

### 8. State Diagram (`state_diagram.puml`)
- **Purpose**: Documents ML model lifecycle states
- **States**: Uninitialized, Loading, Training, Trained, Predicting
- **Transitions**: State changes and error handling

## How to Generate Images

### Option 1: Local PlantUML
```bash
# Install PlantUML
wget http://sourceforge.net/projects/plantuml/files/plantuml.jar/download -O plantuml.jar

# Generate all diagrams
java -jar plantuml.jar *.puml

# Generate specific diagram
java -jar plantuml.jar class_diagram.puml
```

### Option 2: Online PlantUML
1. Visit: http://www.plantuml.com/plantuml/
2. Copy content from .puml files
3. Paste into the online editor
4. Download generated images

### Option 3: VS Code Extension
1. Install "PlantUML" extension
2. Open .puml files
3. Use Ctrl+Shift+P → "PlantUML: Preview Current Diagram"

## System Architecture Summary

### Frontend Layer
- HTML templates with Jinja2
- CSS styling with modern design
- JavaScript for interactivity
- Chart.js for data visualization

### Backend Layer
- Flask web framework
- RESTful API endpoints
- Authentication with Flask-Login
- File upload handling

### ML Layer
- Scikit-learn models
- Demand prediction (Random Forest)
- Delivery time prediction (Random Forest)
- Feature engineering and preprocessing

### Data Layer
- MongoDB Atlas (cloud database)
- Collections: users, exports, predictions
- File storage for uploads and models

### Integration
- Chart generation (Matplotlib, Plotly)
- Data validation (Pandas)
- Model persistence (Joblib)

## Key Features Documented

1. **User Authentication**: Registration, login, session management
2. **Data Upload**: CSV file processing and validation
3. **ML Predictions**: Demand and delivery time forecasting
4. **Visualization**: Interactive charts and dashboards
5. **Admin Functions**: User management and system monitoring
6. **Error Handling**: Graceful degradation and fallbacks

## Notes
- All diagrams use PlantUML syntax
- Diagrams are designed for both technical and business stakeholders
- Color scheme matches the application's modern design
- Comprehensive coverage of system functionality
"""

if __name__ == "__main__":
    save_diagrams()