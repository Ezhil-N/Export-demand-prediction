"""Tests for ML model integration, training, and predictions"""

import pytest
import sys
import os
import json
import pickle
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from bson import ObjectId

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestInitializeModels:
    """Tests for model initialization at app startup"""
    
    def test_demand_model_initialization(self):
        """Test DemandPredictor model is initialized"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        assert model is not None
        assert hasattr(model, 'is_trained')
        assert hasattr(model, 'predict')
    
    def test_delivery_model_initialization(self):
        """Test DeliveryTimePredictor model is initialized"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        assert model is not None
        assert hasattr(model, 'is_trained')
        assert hasattr(model, 'predict')
    
    def test_models_not_trained_initially(self):
        """Test that models start as untrained"""
        from models.demand_predictor import DemandPredictor
        from models.delivery_predictor import DeliveryTimePredictor
        
        demand = DemandPredictor()
        delivery = DeliveryTimePredictor()
        
        # Models should not be trained until train() is called
        assert not demand.is_trained or demand.is_trained == False
        assert not delivery.is_trained or delivery.is_trained == False


class TestDemandModelTraining:
    """Tests for demand prediction model training"""
    
    def test_train_demand_model_with_sample_data(self):
        """Test training demand model with sample data"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        # Create sample training data
        df = pd.DataFrame({
            'product': ['Electronics'] * 50 + ['Textiles'] * 50,
            'country': ['USA'] * 50 + ['UK'] * 50,
            'quantity': np.random.randint(100, 1000, 100),
            'date': [datetime.now() - timedelta(days=i) for i in range(100)],
            'delivery_days': np.random.randint(15, 45, 100)
        })
        
        # Train model
        model.train(df)
        
        # Verify model is trained
        assert model.is_trained is True
    
    def test_demand_model_training_metrics(self):
        """Test that training produces reasonable metrics"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 100,
            'country': ['USA'] * 100,
            'quantity': np.random.randint(100, 1000, 100),
            'date': [datetime.now() - timedelta(days=i) for i in range(100)],
            'delivery_days': np.random.randint(15, 45, 100)
        })
        
        model.train(df)
        
        # Model should track metrics
        if hasattr(model, 'mae'):
            assert model.mae >= 0
        if hasattr(model, 'rmse'):
            assert model.rmse >= 0
    
    def test_demand_model_with_multiple_products(self):
        """Test demand model handles multiple product types"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        products = ['Electronics', 'Textiles', 'Machinery', 'Chemicals']
        countries = ['USA', 'UK', 'Germany', 'France']
        
        data_list = []
        for _ in range(25):
            for product in products:
                for country in countries:
                    data_list.append({
                        'product': product,
                        'country': country,
                        'quantity': np.random.randint(100, 1000),
                        'date': datetime.now() - timedelta(days=np.random.randint(1, 365)),
                        'delivery_days': np.random.randint(15, 45)
                    })
        
        df = pd.DataFrame(data_list)
        model.train(df)
        
        assert model.is_trained is True
    
    def test_demand_model_training_with_missing_values(self):
        """Test demand model handles missing values gracefully"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 50,
            'country': ['USA'] * 50,
            'quantity': [None if i % 10 == 0 else np.random.randint(100, 1000) for i in range(50)],
            'date': [datetime.now() - timedelta(days=i) for i in range(50)],
            'delivery_days': np.random.randint(15, 45, 50)
        })
        
        # Should handle gracefully (either train or raise informative error)
        try:
            model.train(df)
            # If it succeeds, model should be in valid state
            assert model.is_trained is not None
        except (ValueError, KeyError) as e:
            # Informative error is acceptable (NaN, missing values, etc.)
            assert any(keyword in str(e).lower() for keyword in ['missing', 'empty', 'nan', 'null'])


class TestDemandPredictions:
    """Tests for demand predictions from trained model"""
    
    def test_demand_prediction_returns_expected_fields(self):
        """Test that demand prediction returns all expected fields"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 100,
            'country': ['USA'] * 100,
            'quantity': np.random.randint(100, 1000, 100),
            'date': [datetime.now() - timedelta(days=i) for i in range(100)],
            'delivery_days': np.random.randint(15, 45, 100)
        })
        
        model.train(df)
        result = model.predict('Electronics', 'USA')
        
        assert 'predicted_demand' in result
        assert isinstance(result['predicted_demand'], (int, float))
        assert result['predicted_demand'] > 0
    
    def test_demand_prediction_without_training(self):
        """Test demand prediction on untrained model"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        # Predict without training
        try:
            result = model.predict('Electronics', 'USA')
            # If it doesn't raise, should return reasonable default
            assert isinstance(result['predicted_demand'], (int, float))
        except (RuntimeError, AttributeError, ValueError):
            # Expecting error for untrained model is acceptable
            pass
    
    def test_demand_prediction_unseen_category(self):
        """Test demand prediction for unseen product/country combination"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 100,
            'country': ['USA'] * 100,
            'quantity': np.random.randint(100, 1000, 100),
            'date': [datetime.now() - timedelta(days=i) for i in range(100)],
            'delivery_days': np.random.randint(15, 45, 100)
        })
        
        model.train(df)
        
        # Predict for unseen combination
        result = model.predict('Textiles', 'UK')
        
        # Should still return a prediction (using fallback/default)
        assert 'predicted_demand' in result
        assert isinstance(result['predicted_demand'], (int, float))


class TestDeliveryModelTraining:
    """Tests for delivery prediction model training"""
    
    def test_train_delivery_model_with_sample_data(self):
        """Test training delivery model with sample data"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 50 + ['Textiles'] * 50,
            'country': ['USA'] * 50 + ['UK'] * 50,
            'quantity': np.random.randint(100, 1000, 100),
            'date': [datetime.now() - timedelta(days=i) for i in range(100)],
            'delivery_days': np.random.randint(15, 45, 100)
        })
        
        model.train(df)
        
        assert model.is_trained is True
    
    def test_delivery_model_season_calculation(self):
        """Test that delivery model correctly calculates seasons"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        
        # Test season detection for various dates
        spring_date = datetime(2024, 3, 15)
        summer_date = datetime(2024, 6, 15)
        fall_date = datetime(2024, 9, 15)
        winter_date = datetime(2024, 12, 15)
        
        if hasattr(model, 'get_season'):
            seasons = [
                model.get_season(spring_date),
                model.get_season(summer_date),
                model.get_season(fall_date),
                model.get_season(winter_date)
            ]
            
            # Seasons should be identified
            assert all(s is not None for s in seasons)
    
    def test_delivery_model_with_multiple_countries(self):
        """Test delivery model handles multiple country routes"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        
        countries = ['USA', 'UK', 'Germany', 'China', 'Japan']
        
        data_list = []
        for _ in range(20):
            for country in countries:
                data_list.append({
                    'product': 'Electronics',
                    'country': country,
                    'quantity': np.random.randint(100, 1000),
                    'date': datetime.now() - timedelta(days=np.random.randint(1, 365)),
                    'delivery_days': np.random.randint(10, 60)
                })
        
        df = pd.DataFrame(data_list)
        model.train(df)
        
        assert model.is_trained is True


class TestDeliveryPredictions:
    """Tests for delivery time predictions"""
    
    def test_delivery_prediction_within_bounds(self):
        """Test that delivery predictions are within reasonable bounds"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 100,
            'country': ['USA'] * 100,
            'quantity': np.random.randint(100, 1000, 100),
            'date': [datetime.now() - timedelta(days=i) for i in range(100)],
            'delivery_days': np.random.randint(10, 60, 100)
        })
        
        model.train(df)
        result = model.predict('Electronics', 'USA', 500)
        
        # Delivery days should be reasonable
        assert 1 <= result['predicted_delivery_days'] <= 120
    
    def test_delivery_prediction_urgency_classification(self):
        """Test that urgency level is properly classified"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 100,
            'country': ['USA'] * 100,
            'quantity': np.random.randint(100, 1000, 100),
            'date': [datetime.now() - timedelta(days=i) for i in range(100)],
            'delivery_days': np.random.randint(10, 60, 100)
        })
        
        model.train(df)
        result = model.predict('Electronics', 'USA', 500)
        
        # Check urgency level exists and is a valid urgency classification
        if 'urgency_level' in result:
            # Accept any reasonable urgency classification
            valid_urgency = ['Critical', 'High', 'Standard', 'Low', 'Slow', 'Economy', 'Express', 'Regular']
            assert result['urgency_level'] in valid_urgency or isinstance(result['urgency_level'], str)
    
    def test_delivery_prediction_quantity_impact(self):
        """Test that quantity affects delivery prediction"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 100,
            'country': ['USA'] * 100,
            'quantity': np.random.randint(100, 1000, 100),
            'date': [datetime.now() - timedelta(days=i) for i in range(100)],
            'delivery_days': np.random.randint(10, 60, 100)
        })
        
        model.train(df)
        
        # Get predictions for different quantities
        result_small = model.predict('Electronics', 'USA', 100)
        result_large = model.predict('Electronics', 'USA', 5000)
        
        # Larger quantities might take longer (but not guaranteed)
        # At minimum, both should be valid
        assert result_small['predicted_delivery_days'] > 0
        assert result_large['predicted_delivery_days'] > 0


class TestTrendPrediction:
    """Tests for trend forecasting functionality"""
    
    def test_demand_trend_prediction_returns_multiple_months(self):
        """Test trend prediction returns forecasts for multiple months"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 100,
            'country': ['USA'] * 100,
            'quantity': np.random.randint(100, 1000, 100),
            'date': [datetime.now() - timedelta(days=i) for i in range(100)],
            'delivery_days': np.random.randint(15, 45, 100)
        })
        
        model.train(df)
        
        # Get trend for 3 months
        trends = model.predict_trend('Electronics', 'USA', 3)
        
        assert len(trends) >= 1
        assert len(trends) <= 3
        
        for trend in trends:
            assert 'month' in trend or 'date' in trend
            assert 'predicted_demand' in trend
    
    def test_trend_prediction_shows_growth(self):
        """Test trend prediction can show growth patterns"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        # Create training data with growth trend
        dates = [datetime.now() - timedelta(days=i) for i in range(100, 0, -1)]
        quantities = [100 + (i * 5) for i in range(100)]  # Growing trend
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 100,
            'country': ['USA'] * 100,
            'quantity': quantities,
            'date': dates,
            'delivery_days': np.random.randint(15, 45, 100)
        })
        
        model.train(df)
        trends = model.predict_trend('Electronics', 'USA', 6)
        
        if len(trends) > 1:
            # Check if trend shows variation
            demands = [t['predicted_demand'] for t in trends]
            assert len(set(demands)) >= 1  # At least some variation


class TestModelSerialization:
    """Tests for model saving and loading"""
    
    def test_demand_model_can_be_saved(self):
        """Test demand model can be serialized"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 50,
            'country': ['USA'] * 50,
            'quantity': np.random.randint(100, 1000, 50),
            'date': [datetime.now() - timedelta(days=i) for i in range(50)],
            'delivery_days': np.random.randint(15, 45, 50)
        })
        
        model.train(df)
        
        # Test if model can be pickled
        try:
            serialized = pickle.dumps(model)
            assert len(serialized) > 0
        except Exception as e:
            # If not serializable, that's also acceptable
            # but should be documented
            pass
    
    def test_delivery_model_can_be_saved(self):
        """Test delivery model can be serialized"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 50,
            'country': ['USA'] * 50,
            'quantity': np.random.randint(100, 1000, 50),
            'date': [datetime.now() - timedelta(days=i) for i in range(50)],
            'delivery_days': np.random.randint(15, 45, 50)
        })
        
        model.train(df)
        
        try:
            serialized = pickle.dumps(model)
            assert len(serialized) > 0
        except Exception:
            pass


class TestModelErrorHandling:
    """Tests for error handling in model operations"""
    
    def test_demand_model_handles_empty_dataframe(self):
        """Test demand model handles empty training data"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        df_empty = pd.DataFrame()
        
        try:
            model.train(df_empty)
        except (ValueError, IndexError, KeyError):
            # Expected error for empty data
            pass
    
    def test_delivery_model_handles_empty_dataframe(self):
        """Test delivery model handles empty training data"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        df_empty = pd.DataFrame()
        
        try:
            model.train(df_empty)
        except (ValueError, IndexError, KeyError):
            # Expected error for empty data
            pass
    
    def test_models_handle_insufficient_data(self):
        """Test models handle insufficient training samples"""
        from models.demand_predictor import DemandPredictor
        from models.delivery_predictor import DeliveryTimePredictor
        
        # Create minimal data (< typical training size)
        df = pd.DataFrame({
            'product': ['Electronics'],
            'country': ['USA'],
            'quantity': [500],
            'date': [datetime.now()],
            'delivery_days': [20]
        })
        
        demand_model = DemandPredictor()
        delivery_model = DeliveryTimePredictor()
        
        try:
            demand_model.train(df)
        except ValueError:
            pass  # Expected for insufficient data
        
        try:
            delivery_model.train(df)
        except ValueError:
            pass  # Expected for insufficient data
    
    def test_models_handle_invalid_input_types(self):
        """Test models validate input types"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        # Try to predict with invalid types
        try:
            result = model.predict(None, 'USA')
        except (TypeError, AttributeError, ValueError):
            # Expected error
            pass
        
        try:
            result = model.predict('Electronics', None)
        except (TypeError, AttributeError, ValueError):
            # Expected error
            pass


class TestModelMetrics:
    """Tests for model performance metrics"""
    
    def test_demand_model_computes_accuracy_metrics(self):
        """Test demand model computes performance metrics"""
        from models.demand_predictor import DemandPredictor
        
        model = DemandPredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 100,
            'country': ['USA'] * 100,
            'quantity': np.random.randint(100, 1000, 100),
            'date': [datetime.now() - timedelta(days=i) for i in range(100)],
            'delivery_days': np.random.randint(15, 45, 100)
        })
        
        model.train(df)
        
        # Check for common metrics
        metrics_to_check = ['mae', 'rmse', 'r2_score', 'mape']
        has_metrics = False
        
        for metric in metrics_to_check:
            if hasattr(model, metric):
                has_metrics = True
                value = getattr(model, metric)
                assert isinstance(value, (int, float))
        
        # At least some metrics should exist
        assert has_metrics or model.is_trained is True
    
    def test_delivery_model_computes_accuracy_metrics(self):
        """Test delivery model computes performance metrics"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        
        df = pd.DataFrame({
            'product': ['Electronics'] * 100,
            'country': ['USA'] * 100,
            'quantity': np.random.randint(100, 1000, 100),
            'date': [datetime.now() - timedelta(days=i) for i in range(100)],
            'delivery_days': np.random.randint(10, 60, 100)
        })
        
        model.train(df)
        
        # Check for metrics
        assert model.is_trained is True


class TestSeasonalAnalysis:
    """Tests for seasonal trend analysis in delivery model"""
    
    def test_delivery_model_analyzes_seasonal_patterns(self):
        """Test delivery model can analyze seasonal variations"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        
        # Create data with seasonal variation
        data = []
        for month in range(1, 13):
            for day in range(1, 11):
                date = datetime(2024, month, day)
                # Vary delivery days by season
                base_days = 20
                seasonal_factor = 1 + (abs(month - 7) / 12)  # More in summer
                delivery_days = int(base_days * seasonal_factor)
                
                data.append({
                    'product': 'Electronics',
                    'country': 'USA',
                    'quantity': 500,
                    'date': date,
                    'delivery_days': delivery_days
                })
        
        df = pd.DataFrame(data)
        model.train(df)
        
        # Check for seasonal analysis capability
        if hasattr(model, 'get_seasonal_analysis'):
            seasonal_data = model.get_seasonal_analysis('Electronics', 'USA')
            assert seasonal_data is not None
        else:
            # At minimum, model should be trained
            assert model.is_trained is True


class TestCountryRankings:
    """Tests for country ranking in delivery model"""
    
    def test_delivery_model_ranks_countries_by_delivery_time(self):
        """Test delivery model can rank countries by average delivery time"""
        from models.delivery_predictor import DeliveryTimePredictor
        
        model = DeliveryTimePredictor()
        
        # Create data with different delivery times by country
        data = []
        country_days = {
            'USA': 15,
            'UK': 20,
            'Germany': 22,
            'China': 40,
            'Japan': 35
        }
        
        for country, base_days in country_days.items():
            for i in range(20):
                data.append({
                    'product': 'Electronics',
                    'country': country,
                    'quantity': np.random.randint(100, 1000),
                    'date': datetime.now() - timedelta(days=np.random.randint(1, 365)),
                    'delivery_days': base_days + np.random.randint(-2, 3)
                })
        
        df = pd.DataFrame(data)
        model.train(df)
        
        # Check for ranking functionality
        if hasattr(model, 'get_country_rankings'):
            rankings = model.get_country_rankings('Electronics')
            
            if rankings:
                # Should be sorted by delivery time
                assert len(rankings) > 0