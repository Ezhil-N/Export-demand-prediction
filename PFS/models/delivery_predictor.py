import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os
from datetime import datetime, timedelta

class DeliveryTimePredictor:
    def __init__(self):
        self.model = RandomForestRegressor(
            n_estimators=150,
            random_state=42,
            max_depth=12,
            min_samples_split=3
        )
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.is_trained = False
        
        # Country distance mapping (approximate shipping days as baseline)
        self.country_distances = {
            'USA': 20, 'Canada': 18, 'Mexico': 25,
            'UK': 15, 'France': 16, 'Germany': 17, 'Italy': 18, 'Spain': 19,
            'Netherlands': 16, 'Belgium': 16, 'Sweden': 18, 'Norway': 19,
            'China': 30, 'Japan': 25, 'South Korea': 28, 'Singapore': 32,
            'India': 35, 'Thailand': 30, 'Malaysia': 31, 'Indonesia': 33,
            'Australia': 35, 'New Zealand': 38,
            'Brazil': 28, 'Argentina': 30, 'Chile': 32, 'Colombia': 26,
            'South Africa': 25, 'Egypt': 22, 'Morocco': 20,
            'Russia': 22, 'Turkey': 20, 'UAE': 24, 'Saudi Arabia': 23
        }
        
    def prepare_features(self, df):
        """Prepare features for training or prediction"""
        df = df.copy()
        
        # Convert date to datetime if it's not already
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            
            # Extract date features
            df['year'] = df['date'].dt.year
            df['month'] = df['date'].dt.month
            df['quarter'] = df['date'].dt.quarter
            df['day_of_week'] = df['date'].dt.dayofweek
            df['is_weekend'] = (df['date'].dt.dayofweek >= 5).astype(int)
            df['is_month_end'] = (df['date'].dt.day > 25).astype(int)
            
            # Season features
            df['season'] = df['month'].apply(self._get_season)
        
        # Add country distance feature
        if 'country' in df.columns:
            df['country_distance'] = df['country'].map(self.country_distances).fillna(25)  # Default to 25 days
        
        # Quantity-based features
        if 'quantity' in df.columns:
            df['quantity_log'] = np.log1p(df['quantity'])  # Log transform to handle large values
            df['is_large_shipment'] = (df['quantity'] > df['quantity'].quantile(0.75)).astype(int)
        
        # Encode categorical variables
        categorical_columns = ['product', 'country']
        for col in categorical_columns:
            if col in df.columns:
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                    df[col + '_encoded'] = self.label_encoders[col].fit_transform(df[col].astype(str))
                else:
                    # Handle unseen categories
                    known_categories = self.label_encoders[col].classes_
                    df[col] = df[col].astype(str)
                    unknown_mask = ~df[col].isin(known_categories)
                    
                    if unknown_mask.any():
                        # Assign unknown categories to the most frequent category
                        most_frequent = known_categories[0]
                        df.loc[unknown_mask, col] = most_frequent
                    
                    df[col + '_encoded'] = self.label_encoders[col].transform(df[col])
        
        # Create interaction features
        if 'product_encoded' in df.columns and 'country_encoded' in df.columns:
            df['product_country_interaction'] = df['product_encoded'] * df['country_encoded']
        
        if 'quantity_log' in df.columns and 'country_distance' in df.columns:
            df['quantity_distance_interaction'] = df['quantity_log'] * df['country_distance']
        
        # Define feature columns for training/prediction
        feature_cols = [col for col in df.columns if col.endswith('_encoded') or 
                       col in ['year', 'month', 'quarter', 'day_of_week', 'is_weekend', 
                              'is_month_end', 'season', 'country_distance', 'quantity_log',
                              'is_large_shipment', 'product_country_interaction',
                              'quantity_distance_interaction']]
        
        return df[feature_cols], feature_cols
    
    def _get_season(self, month):
        """Convert month to season (Northern Hemisphere)"""
        if month in [12, 1, 2]:
            return 0  # Winter
        elif month in [3, 4, 5]:
            return 1  # Spring
        elif month in [6, 7, 8]:
            return 2  # Summer
        else:
            return 3  # Fall
    
    def train(self, data):
        """Train the delivery time prediction model"""
        print("Training delivery time prediction model...")
        
        # Prepare features and target
        X, feature_columns = self.prepare_features(data)
        y = data['delivery_days']  # Target variable
        
        self.feature_columns = feature_columns
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Evaluate model
        y_pred = self.model.predict(X_test_scaled)
        
        mae = mean_absolute_error(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_test, y_pred)
        
        print(f"Model Performance:")
        print(f"MAE: {mae:.2f} days")
        print(f"RMSE: {rmse:.2f} days")
        print(f"R² Score: {r2:.3f}")
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': feature_columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print(f"\nTop 5 Most Important Features:")
        print(feature_importance.head())
        
        return {
            'mae': mae,
            'rmse': rmse,
            'r2_score': r2,
            'feature_importance': feature_importance.to_dict('records')
        }
    
    def predict(self, product, country, quantity=None, ship_date=None):
        """Predict delivery time for a specific shipment"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        if ship_date is None:
            ship_date = datetime.now()
        
        if quantity is None:
            quantity = 500  # Default quantity
        
        try:
            # Create prediction dataframe
            pred_data = pd.DataFrame({
                'product': [str(product)],
                'country': [str(country)],
                'quantity': [int(quantity)],
                'date': [ship_date]
            })
            
            # Prepare features
            X_pred, _ = self.prepare_features(pred_data)
            
            # Ensure all feature columns are present with proper alignment
            missing_cols = set(self.feature_columns) - set(X_pred.columns)
            for col in missing_cols:
                X_pred[col] = 0
            
            # Reorder columns to match training order
            X_pred = X_pred.reindex(columns=self.feature_columns, fill_value=0)
            
            # Scale features
            X_pred_scaled = self.scaler.transform(X_pred)
            
            # Make prediction
            prediction = self.model.predict(X_pred_scaled)[0]
            
            # Ensure prediction is reasonable (between 5 and 60 days)
            prediction = max(5, min(60, int(round(prediction))))
            
            # Calculate prediction confidence
            base_distance = self.country_distances.get(country, 25)
            confidence = max(0.6, min(0.95, 1 - abs(prediction - base_distance) / base_distance * 0.3))
            
        except Exception as e:
            print(f"Delivery prediction error for {product}->{country}: {e}")
            # Fallback to distance-based prediction
            prediction = self.country_distances.get(country, 25) + np.random.randint(-5, 6)
            prediction = max(5, min(60, prediction))
            confidence = 0.65
        
        # Determine delivery urgency
        if prediction <= 10:
            urgency = "Express"
        elif prediction <= 20:
            urgency = "Standard"
        elif prediction <= 35:
            urgency = "Economy"
        else:
            urgency = "Slow"
        
        return {
            'predicted_delivery_days': prediction,
            'confidence': confidence,
            'urgency_level': urgency,
            'product': product,
            'country': country,
            'quantity': quantity,
            'ship_date': ship_date.strftime('%Y-%m-%d'),
            'estimated_arrival': (ship_date + timedelta(days=prediction)).strftime('%Y-%m-%d')
        }
    
    def predict_seasonal_trends(self, product, country, quantity=500):
        """Predict delivery times across different seasons"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        current_year = datetime.now().year
        seasonal_predictions = []
        
        # Predict for each season
        seasons = [
            ('Winter', datetime(current_year, 1, 15)),
            ('Spring', datetime(current_year, 4, 15)),
            ('Summer', datetime(current_year, 7, 15)),
            ('Fall', datetime(current_year, 10, 15))
        ]
        
        for season_name, season_date in seasons:
            pred = self.predict(product, country, quantity, season_date)
            seasonal_predictions.append({
                'season': season_name,
                'predicted_delivery_days': pred['predicted_delivery_days'],
                'urgency_level': pred['urgency_level']
            })
        
        return seasonal_predictions
    
    def get_country_rankings(self, product, quantity=500):
        """Rank countries by predicted delivery time"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        rankings = []
        
        for country in self.country_distances.keys():
            try:
                pred = self.predict(product, country, quantity)
                rankings.append({
                    'country': country,
                    'predicted_delivery_days': pred['predicted_delivery_days'],
                    'urgency_level': pred['urgency_level']
                })
            except Exception:
                continue  # Skip if prediction fails for this country
        
        # Sort by delivery time
        rankings.sort(key=lambda x: x['predicted_delivery_days'])
        
        return rankings[:10]  # Return top 10 fastest countries
    
    def save_model(self, filepath):
        """Save the trained model"""
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        model_data = {
            'model': self.model,
            'label_encoders': self.label_encoders,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'is_trained': self.is_trained,
            'country_distances': self.country_distances
        }
        
        joblib.dump(model_data, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath):
        """Load a pre-trained model"""
        if not os.path.exists(filepath):
            print(f"Model file not found: {filepath}")
            return False
            
        try:
            model_data = joblib.load(filepath)
            
            # Validate required keys
            required_keys = ['model', 'label_encoders', 'scaler', 'feature_columns', 'is_trained']
            missing_keys = [key for key in required_keys if key not in model_data]
            
            if missing_keys:
                print(f"Model file missing required keys: {missing_keys}")
                return False
            
            self.model = model_data['model']
            self.label_encoders = model_data['label_encoders']
            self.scaler = model_data['scaler']
            self.feature_columns = model_data['feature_columns']
            self.is_trained = model_data['is_trained']
            
            # Load country distances if available
            if 'country_distances' in model_data:
                self.country_distances = model_data['country_distances']
            
            print(f"Delivery model loaded successfully from {filepath}")
            print(f"Feature columns: {len(self.feature_columns)}")
            return True
            
        except Exception as e:
            print(f"Failed to load delivery model from {filepath}: {str(e)}")
            print(f"Error type: {type(e).__name__}")
            return False

# Example usage and testing
if __name__ == "__main__":
    # Create sample data for testing
    np.random.seed(42)
    sample_data = []
    
    products = ['Electronics', 'Textiles', 'Machinery', 'Chemicals', 'Food Products']
    countries = ['USA', 'UK', 'Germany', 'France', 'Canada', 'Australia', 'China', 'Japan']
    
    predictor = DeliveryTimePredictor()
    
    for _ in range(1000):
        product = np.random.choice(products)
        country = np.random.choice(countries)
        date = datetime(2020, 1, 1) + timedelta(days=np.random.randint(0, 1460))  # 4 years
        quantity = np.random.randint(50, 2000)
        
        # Simulate delivery times based on distance, season, and other factors
        base_days = predictor.country_distances.get(country, 25)
        
        # Seasonal variation
        seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * date.month / 12)
        
        # Product complexity factor
        product_factor = {'Electronics': 1.1, 'Textiles': 0.9, 'Machinery': 1.3, 
                         'Chemicals': 1.15, 'Food Products': 0.85}[product]
        
        # Quantity factor (larger shipments might take longer)
        quantity_factor = 1 + (quantity / 2000) * 0.2
        
        # Weekend factor
        weekend_factor = 1.1 if date.weekday() >= 5 else 1.0
        
        delivery_days = int(base_days * seasonal_factor * product_factor * quantity_factor * weekend_factor * np.random.uniform(0.8, 1.2))
        delivery_days = max(5, min(50, delivery_days))  # Clamp between 5 and 50 days
        
        sample_data.append({
            'product': product,
            'country': country,
            'date': date,
            'quantity': quantity,
            'delivery_days': delivery_days
        })
    
    df = pd.DataFrame(sample_data)
    
    # Train the model
    metrics = predictor.train(df)
    
    # Make a prediction
    result = predictor.predict('Electronics', 'USA', 1000)
    print(f"\nPrediction Result: {result}")
    
    # Get seasonal trends
    seasonal = predictor.predict_seasonal_trends('Electronics', 'USA')
    print(f"\nSeasonal Trends: {seasonal}")
    
    # Get country rankings
    rankings = predictor.get_country_rankings('Electronics')
    print(f"\nCountry Rankings (fastest delivery): {rankings[:5]}")
    
    # Save the model
    predictor.save_model('delivery_model.pkl')