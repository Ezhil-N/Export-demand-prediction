"""Unit tests for DemandPredictor model"""

import pytest
import os
import tempfile
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from models.demand_predictor import DemandPredictor


class TestDemandPredictorInit:
    """Test DemandPredictor initialization"""
    
    def test_init_creates_untrained_model(self):
        """Test that initialization creates an untrained model"""
        predictor = DemandPredictor()
        assert predictor.model is not None
        assert predictor.is_trained is False
        assert predictor.label_encoders == {}
        assert predictor.feature_columns == []
        assert predictor.scaler is not None
    
    def test_init_random_forest_params(self):
        """Test RandomForestRegressor is configured correctly"""
        predictor = DemandPredictor()
        assert predictor.model.n_estimators == 100
        assert predictor.model.max_depth == 10
        assert predictor.model.min_samples_split == 5
        assert predictor.model.random_state == 42


class TestDemandPredictorFeaturePreparation:
    """Test feature preparation methods"""
    
    def test_prepare_features_basic_columns(self, sample_training_data):
        """Test that prepare_features handles basic columns correctly"""
        predictor = DemandPredictor()
        X, feature_cols = predictor.prepare_features(sample_training_data)
        
        assert X is not None
        assert len(feature_cols) > 0
        assert isinstance(X, pd.DataFrame)
        assert len(X) == len(sample_training_data)
    
    def test_prepare_features_date_extraction(self, sample_training_data):
        """Test date feature extraction"""
        predictor = DemandPredictor()
        X, feature_cols = predictor.prepare_features(sample_training_data)
        
        # Check for date-based features
        assert 'year' in feature_cols or 'month' in feature_cols
        date_features = ['year', 'month', 'quarter', 'day_of_year', 'is_year_end']
        assert any(feat in feature_cols for feat in date_features)
    
    def test_prepare_features_categorical_encoding(self, sample_training_data):
        """Test categorical variable encoding"""
        predictor = DemandPredictor()
        X, feature_cols = predictor.prepare_features(sample_training_data)
        
        # Check for encoded features
        assert 'product_encoded' in feature_cols or 'country_encoded' in feature_cols
        assert len(predictor.label_encoders) > 0
    
    def test_prepare_features_interaction_features(self, sample_training_data):
        """Test interaction feature creation"""
        predictor = DemandPredictor()
        X, feature_cols = predictor.prepare_features(sample_training_data)
        
        # Check for interaction features
        interaction_features = [f for f in feature_cols if 'interaction' in f]
        assert len(interaction_features) > 0
    
    def test_prepare_features_without_date_column(self):
        """Test prepare_features with missing date column"""
        predictor = DemandPredictor()
        df = pd.DataFrame({
            'product': ['Electronics', 'Textiles'],
            'country': ['USA', 'UK'],
            'quantity': [100, 200]
        })
        
        X, feature_cols = predictor.prepare_features(df)
        assert X is not None
        assert len(feature_cols) > 0


class TestDemandPredictorTraining:
    """Test model training"""
    
    def test_train_marks_model_as_trained(self, sample_training_data):
        """Test that training marks model as trained"""
        predictor = DemandPredictor()
        assert predictor.is_trained is False
        
        metrics = predictor.train(sample_training_data)
        assert predictor.is_trained is True
    
    def test_train_returns_metrics(self, sample_training_data):
        """Test that training returns evaluation metrics"""
        predictor = DemandPredictor()
        metrics = predictor.train(sample_training_data)
        
        assert 'mae' in metrics
        assert 'rmse' in metrics
        assert 'r2_score' in metrics
        assert 'feature_importance' in metrics
        
        # Check metric values are reasonable
        assert metrics['mae'] > 0
        assert metrics['rmse'] > 0
        assert -1 <= metrics['r2_score'] <= 1
    
    def test_train_sets_feature_columns(self, sample_training_data):
        """Test that training sets feature columns"""
        predictor = DemandPredictor()
        assert predictor.feature_columns == []
        
        predictor.train(sample_training_data)
        assert len(predictor.feature_columns) > 0
    
    def test_train_requires_target_column(self, sample_training_data):
        """Test that training requires quantity column"""
        predictor = DemandPredictor()
        
        # Create data without quantity column
        bad_data = sample_training_data.drop('quantity', axis=1)
        
        with pytest.raises(KeyError):
            predictor.train(bad_data)


class TestDemandPredictorPrediction:
    """Test prediction methods"""
    
    def test_predict_requires_trained_model(self):
        """Test that predict requires a trained model"""
        predictor = DemandPredictor()
        
        with pytest.raises(ValueError, match="Model must be trained"):
            predictor.predict('Electronics', 'USA')
    
    def test_predict_returns_dict(self, sample_training_data):
        """Test that predict returns a dictionary"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('Electronics', 'USA')
        assert isinstance(result, dict)
    
    def test_predict_result_structure(self, sample_training_data):
        """Test that prediction result has required fields"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('Electronics', 'USA')
        
        assert 'predicted_demand' in result
        assert 'confidence' in result
        assert 'product' in result
        assert 'country' in result
        assert 'prediction_date' in result
    
    def test_predict_result_values_are_reasonable(self, sample_training_data):
        """Test that prediction values are within reasonable ranges"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('Electronics', 'USA')
        
        assert result['predicted_demand'] >= 0
        assert 0 <= result['confidence'] <= 1
        assert isinstance(result['predicted_demand'], int)
    
    def test_predict_with_custom_date(self, sample_training_data):
        """Test prediction with custom reference date"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        future_date = datetime.now() + timedelta(days=30)
        result = predictor.predict('Electronics', 'USA', future_date)
        
        assert result['prediction_date'] == future_date.strftime('%Y-%m-%d')


class TestDemandPredictorTrendPrediction:
    """Test trend prediction method"""
    
    def test_predict_trend_requires_trained_model(self):
        """Test that trend prediction requires a trained model"""
        predictor = DemandPredictor()
        
        with pytest.raises(ValueError, match="Model must be trained"):
            predictor.predict_trend('Electronics', 'USA')
    
    def test_predict_trend_returns_list(self, sample_training_data):
        """Test that trend prediction returns a list"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        trend = predictor.predict_trend('Electronics', 'USA', months_ahead=6)
        assert isinstance(trend, list)
    
    def test_predict_trend_correct_months(self, sample_training_data):
        """Test that trend prediction returns correct number of months"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        months = 12
        trend = predictor.predict_trend('Electronics', 'USA', months_ahead=months)
        assert len(trend) == months
    
    def test_predict_trend_result_structure(self, sample_training_data):
        """Test trend prediction result structure"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        trend = predictor.predict_trend('Electronics', 'USA', months_ahead=3)
        
        for prediction in trend:
            assert 'month' in prediction
            assert 'predicted_demand' in prediction
            assert prediction['predicted_demand'] > 0


class TestDemandPredictorModelSerialization:
    """Test model save and load functionality"""
    
    def test_save_requires_trained_model(self):
        """Test that save requires a trained model"""
        predictor = DemandPredictor()
        
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.pkl')
            
            with pytest.raises(ValueError, match="Model must be trained"):
                predictor.save_model(filepath)
    
    def test_save_creates_file(self, sample_training_data):
        """Test that save creates a model file"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.pkl')
            predictor.save_model(filepath)
            
            assert os.path.exists(filepath)
            assert os.path.getsize(filepath) > 0
    
    def test_load_nonexistent_file_returns_false(self):
        """Test that loading nonexistent file returns False"""
        predictor = DemandPredictor()
        result = predictor.load_model('/nonexistent/path/model.pkl')
        
        assert result is False
    
    def test_load_saves_model_state(self, sample_training_data):
        """Test that loading restores model state"""
        predictor1 = DemandPredictor()
        predictor1.train(sample_training_data)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.pkl')
            predictor1.save_model(filepath)
            
            # Load into new predictor
            predictor2 = DemandPredictor()
            assert predictor2.is_trained is False
            
            result = predictor2.load_model(filepath)
            assert result is True
            assert predictor2.is_trained is True
            assert len(predictor2.feature_columns) > 0
    
    def test_loaded_model_can_predict(self, sample_training_data):
        """Test that loaded model can make predictions"""
        predictor1 = DemandPredictor()
        predictor1.train(sample_training_data)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.pkl')
            predictor1.save_model(filepath)
            
            predictor2 = DemandPredictor()
            predictor2.load_model(filepath)
            
            # Should not raise error
            result = predictor2.predict('Electronics', 'USA')
            assert result['predicted_demand'] >= 0


class TestDemandPredictorEdgeCases:
    """Test edge cases and error handling"""
    
    def test_predict_with_unseen_product(self, sample_training_data):
        """Test prediction with unseen product category"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        # Should handle unseen product gracefully
        result = predictor.predict('UnknownProduct', 'USA')
        assert result['predicted_demand'] >= 0
    
    def test_predict_with_unseen_country(self, sample_training_data):
        """Test prediction with unseen country category"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        # Should handle unseen country gracefully
        result = predictor.predict('Electronics', 'UnknownCountry')
        assert result['predicted_demand'] >= 0
    
    def test_predict_trend_handles_errors_gracefully(self, sample_training_data):
        """Test that trend prediction handles errors gracefully"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        # Should not raise error even with unseen data
        trend = predictor.predict_trend('UnknownProduct', 'UnknownCountry', months_ahead=3)
        assert len(trend) == 3
        assert all(pred['predicted_demand'] > 0 for pred in trend)
    
    def test_minimum_positive_prediction(self, sample_training_data):
        """Test that predictions are never negative"""
        predictor = DemandPredictor()
        predictor.train(sample_training_data)
        
        # Make multiple predictions
        for _ in range(10):
            result = predictor.predict('Electronics', 'USA')
            assert result['predicted_demand'] >= 0