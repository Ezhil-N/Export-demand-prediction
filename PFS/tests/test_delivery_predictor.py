"""Unit tests for DeliveryTimePredictor model"""

import pytest
import os
import tempfile
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from models.delivery_predictor import DeliveryTimePredictor


class TestDeliveryPredictorInit:
    """Test DeliveryTimePredictor initialization"""
    
    def test_init_creates_untrained_model(self):
        """Test that initialization creates an untrained model"""
        predictor = DeliveryTimePredictor()
        assert predictor.model is not None
        assert predictor.is_trained is False
        assert predictor.label_encoders == {}
        assert predictor.feature_columns == []
        assert predictor.scaler is not None
    
    def test_init_random_forest_params(self):
        """Test RandomForestRegressor is configured correctly"""
        predictor = DeliveryTimePredictor()
        assert predictor.model.n_estimators == 150
        assert predictor.model.max_depth == 12
        assert predictor.model.min_samples_split == 3
        assert predictor.model.random_state == 42
    
    def test_init_country_distances_populated(self):
        """Test that country distances mapping is populated"""
        predictor = DeliveryTimePredictor()
        assert len(predictor.country_distances) > 0
        assert 'USA' in predictor.country_distances
        assert 'China' in predictor.country_distances
        assert all(isinstance(v, int) for v in predictor.country_distances.values())


class TestDeliveryPredictorSeasonMethod:
    """Test season calculation method"""
    
    def test_get_season_winter(self):
        """Test winter season detection"""
        predictor = DeliveryTimePredictor()
        assert predictor._get_season(12) == 0  # Winter
        assert predictor._get_season(1) == 0   # Winter
        assert predictor._get_season(2) == 0   # Winter
    
    def test_get_season_spring(self):
        """Test spring season detection"""
        predictor = DeliveryTimePredictor()
        assert predictor._get_season(3) == 1   # Spring
        assert predictor._get_season(4) == 1   # Spring
        assert predictor._get_season(5) == 1   # Spring
    
    def test_get_season_summer(self):
        """Test summer season detection"""
        predictor = DeliveryTimePredictor()
        assert predictor._get_season(6) == 2   # Summer
        assert predictor._get_season(7) == 2   # Summer
        assert predictor._get_season(8) == 2   # Summer
    
    def test_get_season_fall(self):
        """Test fall season detection"""
        predictor = DeliveryTimePredictor()
        assert predictor._get_season(9) == 3   # Fall
        assert predictor._get_season(10) == 3  # Fall
        assert predictor._get_season(11) == 3  # Fall


class TestDeliveryPredictorFeaturePreparation:
    """Test feature preparation methods"""
    
    def test_prepare_features_basic_columns(self, sample_training_data):
        """Test that prepare_features handles basic columns correctly"""
        predictor = DeliveryTimePredictor()
        X, feature_cols = predictor.prepare_features(sample_training_data)
        
        assert X is not None
        assert len(feature_cols) > 0
        assert isinstance(X, pd.DataFrame)
        assert len(X) == len(sample_training_data)
    
    def test_prepare_features_date_extraction(self, sample_training_data):
        """Test date feature extraction"""
        predictor = DeliveryTimePredictor()
        X, feature_cols = predictor.prepare_features(sample_training_data)
        
        # Check for date-based features
        date_features = ['year', 'month', 'quarter', 'day_of_week', 'is_weekend', 'is_month_end', 'season']
        assert any(feat in feature_cols for feat in date_features)
    
    def test_prepare_features_country_distance(self, sample_training_data):
        """Test country distance feature"""
        predictor = DeliveryTimePredictor()
        X, feature_cols = predictor.prepare_features(sample_training_data)
        
        assert 'country_distance' in feature_cols
    
    def test_prepare_features_quantity_features(self, sample_training_data):
        """Test quantity-based feature extraction"""
        predictor = DeliveryTimePredictor()
        X, feature_cols = predictor.prepare_features(sample_training_data)
        
        # Check for quantity features
        quantity_features = ['quantity_log', 'is_large_shipment']
        assert any(feat in feature_cols for feat in quantity_features)
    
    def test_prepare_features_interaction_features(self, sample_training_data):
        """Test interaction feature creation"""
        predictor = DeliveryTimePredictor()
        X, feature_cols = predictor.prepare_features(sample_training_data)
        
        interaction_features = [f for f in feature_cols if 'interaction' in f]
        assert len(interaction_features) > 0


class TestDeliveryPredictorTraining:
    """Test model training"""
    
    def test_train_marks_model_as_trained(self, sample_training_data):
        """Test that training marks model as trained"""
        predictor = DeliveryTimePredictor()
        assert predictor.is_trained is False
        
        metrics = predictor.train(sample_training_data)
        assert predictor.is_trained is True
    
    def test_train_returns_metrics(self, sample_training_data):
        """Test that training returns evaluation metrics"""
        predictor = DeliveryTimePredictor()
        metrics = predictor.train(sample_training_data)
        
        assert 'mae' in metrics
        assert 'rmse' in metrics
        assert 'r2_score' in metrics
        assert 'feature_importance' in metrics
        
        assert metrics['mae'] > 0
        assert metrics['rmse'] > 0
        assert -1 <= metrics['r2_score'] <= 1
    
    def test_train_sets_feature_columns(self, sample_training_data):
        """Test that training sets feature columns"""
        predictor = DeliveryTimePredictor()
        assert predictor.feature_columns == []
        
        predictor.train(sample_training_data)
        assert len(predictor.feature_columns) > 0
    
    def test_train_requires_target_column(self, sample_training_data):
        """Test that training requires delivery_days column"""
        predictor = DeliveryTimePredictor()
        
        # Create data without delivery_days column
        bad_data = sample_training_data.drop('delivery_days', axis=1)
        
        with pytest.raises(KeyError):
            predictor.train(bad_data)


class TestDeliveryPredictorPrediction:
    """Test prediction methods"""
    
    def test_predict_requires_trained_model(self):
        """Test that predict requires a trained model"""
        predictor = DeliveryTimePredictor()
        
        with pytest.raises(ValueError, match="Model must be trained"):
            predictor.predict('Electronics', 'USA')
    
    def test_predict_returns_dict(self, sample_training_data):
        """Test that predict returns a dictionary"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('Electronics', 'USA')
        assert isinstance(result, dict)
    
    def test_predict_result_structure(self, sample_training_data):
        """Test that prediction result has required fields"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('Electronics', 'USA')
        
        assert 'predicted_delivery_days' in result
        assert 'confidence' in result
        assert 'urgency_level' in result
        assert 'product' in result
        assert 'country' in result
        assert 'quantity' in result
        assert 'ship_date' in result
        assert 'estimated_arrival' in result
    
    def test_predict_delivery_days_in_range(self, sample_training_data):
        """Test that predicted delivery days are within valid range"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('Electronics', 'USA')
        
        assert 1 <= result['predicted_delivery_days'] <= 60
    
    def test_predict_confidence_in_range(self, sample_training_data):
        """Test that confidence is in valid range"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('Electronics', 'USA')
        
        assert 0 <= result['confidence'] <= 1
    
    def test_predict_urgency_level_valid(self, sample_training_data):
        """Test that urgency level is one of valid options"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        valid_urgencies = ['Express', 'Standard', 'Economy', 'Slow']
        
        result = predictor.predict('Electronics', 'USA')
        assert result['urgency_level'] in valid_urgencies
    
    def test_predict_urgency_matches_delivery_time(self, sample_training_data):
        """Test that urgency level matches delivery time"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('Electronics', 'USA')
        days = result['predicted_delivery_days']
        urgency = result['urgency_level']
        
        if days <= 10:
            assert urgency == 'Express'
        elif days <= 20:
            assert urgency == 'Standard'
        elif days <= 35:
            assert urgency == 'Economy'
        else:
            assert urgency == 'Slow'
    
    def test_predict_with_custom_quantity(self, sample_training_data):
        """Test prediction with custom quantity"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('Electronics', 'USA', quantity=2000)
        assert result['quantity'] == 2000
    
    def test_predict_with_custom_date(self, sample_training_data):
        """Test prediction with custom ship date"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        future_date = datetime.now() + timedelta(days=30)
        result = predictor.predict('Electronics', 'USA', ship_date=future_date)
        
        assert result['ship_date'] == future_date.strftime('%Y-%m-%d')


class TestDeliveryPredictorSeasonalTrends:
    """Test seasonal trend prediction"""
    
    def test_predict_seasonal_trends_requires_trained_model(self):
        """Test that seasonal trends require trained model"""
        predictor = DeliveryTimePredictor()
        
        with pytest.raises(ValueError, match="Model must be trained"):
            predictor.predict_seasonal_trends('Electronics', 'USA')
    
    def test_predict_seasonal_trends_returns_list(self, sample_training_data):
        """Test that seasonal trends returns a list"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        trends = predictor.predict_seasonal_trends('Electronics', 'USA')
        assert isinstance(trends, list)
    
    def test_predict_seasonal_trends_four_seasons(self, sample_training_data):
        """Test that seasonal trends returns predictions for 4 seasons"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        trends = predictor.predict_seasonal_trends('Electronics', 'USA')
        assert len(trends) == 4
    
    def test_predict_seasonal_trends_structure(self, sample_training_data):
        """Test seasonal trends result structure"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        trends = predictor.predict_seasonal_trends('Electronics', 'USA')
        
        for trend in trends:
            assert 'season' in trend
            assert 'predicted_delivery_days' in trend
            assert 'urgency_level' in trend
            assert trend['season'] in ['Winter', 'Spring', 'Summer', 'Fall']


class TestDeliveryPredictorCountryRankings:
    """Test country ranking functionality"""
    
    def test_get_country_rankings_requires_trained_model(self):
        """Test that country rankings require trained model"""
        predictor = DeliveryTimePredictor()
        
        with pytest.raises(ValueError, match="Model must be trained"):
            predictor.get_country_rankings('Electronics')
    
    def test_get_country_rankings_returns_list(self, sample_training_data):
        """Test that country rankings returns a list"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        rankings = predictor.get_country_rankings('Electronics')
        assert isinstance(rankings, list)
    
    def test_get_country_rankings_top_10(self, sample_training_data):
        """Test that country rankings returns top 10"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        rankings = predictor.get_country_rankings('Electronics')
        assert len(rankings) <= 10
    
    def test_get_country_rankings_sorted(self, sample_training_data):
        """Test that rankings are sorted by delivery time"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        rankings = predictor.get_country_rankings('Electronics')
        
        # Check if sorted in ascending order
        delivery_times = [r['predicted_delivery_days'] for r in rankings]
        assert delivery_times == sorted(delivery_times)
    
    def test_get_country_rankings_result_structure(self, sample_training_data):
        """Test country ranking result structure"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        rankings = predictor.get_country_rankings('Electronics')
        
        for ranking in rankings:
            assert 'country' in ranking
            assert 'predicted_delivery_days' in ranking
            assert 'urgency_level' in ranking


class TestDeliveryPredictorModelSerialization:
    """Test model save and load functionality"""
    
    def test_save_requires_trained_model(self):
        """Test that save requires a trained model"""
        predictor = DeliveryTimePredictor()
        
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.pkl')
            
            with pytest.raises(ValueError, match="Model must be trained"):
                predictor.save_model(filepath)
    
    def test_save_creates_file(self, sample_training_data):
        """Test that save creates a model file"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.pkl')
            predictor.save_model(filepath)
            
            assert os.path.exists(filepath)
            assert os.path.getsize(filepath) > 0
    
    def test_load_nonexistent_file_returns_false(self):
        """Test that loading nonexistent file returns False"""
        predictor = DeliveryTimePredictor()
        result = predictor.load_model('/nonexistent/path/model.pkl')
        
        assert result is False
    
    def test_load_saves_model_state(self, sample_training_data):
        """Test that loading restores model state"""
        predictor1 = DeliveryTimePredictor()
        predictor1.train(sample_training_data)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.pkl')
            predictor1.save_model(filepath)
            
            predictor2 = DeliveryTimePredictor()
            assert predictor2.is_trained is False
            
            result = predictor2.load_model(filepath)
            assert result is True
            assert predictor2.is_trained is True
            assert len(predictor2.feature_columns) > 0
    
    def test_load_restores_country_distances(self, sample_training_data):
        """Test that loading restores country distances"""
        predictor1 = DeliveryTimePredictor()
        predictor1.train(sample_training_data)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'model.pkl')
            predictor1.save_model(filepath)
            
            predictor2 = DeliveryTimePredictor()
            predictor2.load_model(filepath)
            
            assert predictor2.country_distances == predictor1.country_distances


class TestDeliveryPredictorEdgeCases:
    """Test edge cases and error handling"""
    
    def test_predict_with_unseen_product(self, sample_training_data):
        """Test prediction with unseen product category"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('UnknownProduct', 'USA')
        assert 1 <= result['predicted_delivery_days'] <= 60
    
    def test_predict_with_unseen_country(self, sample_training_data):
        """Test prediction with unseen country category"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('Electronics', 'UnknownCountry')
        # Should use default distance for unknown country
        assert 1 <= result['predicted_delivery_days'] <= 60
    
    def test_predict_with_zero_quantity(self, sample_training_data):
        """Test prediction with zero quantity"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        result = predictor.predict('Electronics', 'USA', quantity=0)
        assert 1 <= result['predicted_delivery_days'] <= 60
    
    def test_get_country_rankings_handles_errors(self, sample_training_data):
        """Test that country rankings handles errors gracefully"""
        predictor = DeliveryTimePredictor()
        predictor.train(sample_training_data)
        
        # Should not raise error even with challenging inputs
        rankings = predictor.get_country_rankings('UnknownProduct', quantity=0)
        assert isinstance(rankings, list)