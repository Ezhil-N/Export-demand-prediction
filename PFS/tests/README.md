# Unit Tests for PFS Export Prediction System

This directory contains comprehensive unit tests for the AI-Powered Export Demand & Delivery Time Prediction System.

## Overview

The test suite covers:
- **ML Models**: DemandPredictor and DeliveryTimePredictor classes
- **Flask Routes**: Authentication, dashboard, file upload, and prediction endpoints
- **Configuration**: Config classes and environment variable handling
- **Utilities**: Helper functions, data processing, and database operations

## Test Files

### 1. **conftest.py**
Central pytest configuration file containing:
- Fixtures for test data generation
- Flask app setup for testing
- Mock MongoDB configurations
- Sample user, export, and prediction data

### 2. **test_demand_predictor.py**
Tests for the DemandPredictor ML model:
- **Classes**:
  - `TestDemandPredictorInit`: Model initialization
  - `TestDemandPredictorFeaturePreparation`: Feature engineering
  - `TestDemandPredictorTraining`: Model training process
  - `TestDemandPredictorPrediction`: Single predictions
  - `TestDemandPredictorTrendPrediction`: Multi-month trend predictions
  - `TestDemandPredictorModelSerialization`: Model save/load
  - `TestDemandPredictorEdgeCases`: Error handling

- **Coverage**: ~50+ test cases covering happy paths, edge cases, and error scenarios

### 3. **test_delivery_predictor.py**
Tests for the DeliveryTimePredictor ML model:
- **Classes**:
  - `TestDeliveryPredictorInit`: Model initialization
  - `TestDeliveryPredictorSeasonMethod`: Season calculation
  - `TestDeliveryPredictorFeaturePreparation`: Feature engineering
  - `TestDeliveryPredictorTraining`: Model training
  - `TestDeliveryPredictorPrediction`: Single predictions
  - `TestDeliveryPredictorSeasonalTrends`: Seasonal predictions
  - `TestDeliveryPredictorCountryRankings`: Country-based rankings
  - `TestDeliveryPredictorModelSerialization`: Model save/load
  - `TestDeliveryPredictorEdgeCases`: Error handling

- **Coverage**: ~60+ test cases

### 4. **test_app_routes.py**
Tests for Flask application routes:
- **Classes**:
  - `TestIndexRoute`: Home page endpoint
  - `TestConnectionStatusRoute`: MongoDB connection status
  - `TestUserAuthentication`: User class and authentication
  - `TestLoadUserFunction`: Flask-Login user loader
  - `TestGenerateSampleTrainingData`: Training data generation
  - `TestMongoWrapperClass`: Database wrapper functionality
  - `TestCSVUploadValidation`: CSV file validation
  - `TestPredictionEndpoints`: Prediction API routes
  - `TestErrorHandling`: Error responses
  - `TestInitializeModels`: Model initialization
  - `TestConfigurationLoading`: Config loading in app
  - `TestLogoutRoute`: User logout
  - `TestDashboardRoute`: Dashboard access

### 5. **test_config.py**
Tests for configuration management:
- **Classes**:
  - `TestConfigClass`: Base Config class
  - `TestConfigDebugMethod`: Debug output
  - `TestDevelopmentConfig`: Development environment settings
  - `TestProductionConfig`: Production environment settings
  - `TestConfigDictionary`: Config registry
  - `TestEnvironmentVariables`: Environment variable handling
  - `TestUploadFolderPath`: Upload folder configuration
  - `TestConfigMaxContentLength`: File size limits
  - `TestConfigInheritance`: Config inheritance
  - `TestConfigValues`: Configuration values validation

### 6. **test_utilities.py**
Tests for utility functions and helpers:
- **Classes**:
  - `TestMongoWrapperClass`: Database wrapper functionality
  - `TestUserClass`: User model
  - `TestDataFrameUtils`: Pandas DataFrame operations
  - `TestObjectIdHandling`: MongoDB ObjectId handling
  - `TestPasswordHashing`: Password security functions
  - `TestSecureFilename`: File name sanitization
  - `TestDatetimeOperations`: DateTime handling
  - `TestNumpyOperations`: NumPy operations
  - `TestJSONOperations`: JSON serialization

## Installation & Setup

### Prerequisites
Ensure you have Python 3.8+ and the required dependencies:

```bash
# Install required packages
pip install pytest pytest-cov pytest-mock
pip install -r requirements.txt
```

### Running Tests

#### Run all tests:
```bash
pytest
```

#### Run tests with verbose output:
```bash
pytest -v
```

#### Run specific test file:
```bash
pytest tests/test_demand_predictor.py
```

#### Run specific test class:
```bash
pytest tests/test_demand_predictor.py::TestDemandPredictorTraining
```

#### Run specific test:
```bash
pytest tests/test_demand_predictor.py::TestDemandPredictorTraining::test_train_marks_model_as_trained
```

#### Run with coverage report:
```bash
pytest --cov=. --cov-report=html
```

Then open `htmlcov/index.html` in your browser.

#### Run tests matching a pattern:
```bash
pytest -k "demand_predictor" -v
```

#### Run tests marked with specific marker:
```bash
pytest -m "unit" -v
```

#### Run tests in parallel (requires pytest-xdist):
```bash
pytest -n auto
```

## Test Markers

Tests are marked with categories for selective execution:

- `@pytest.mark.unit` - Unit tests for individual components
- `@pytest.mark.integration` - Integration tests
- `@pytest.mark.models` - ML model tests
- `@pytest.mark.routes` - Flask route tests
- `@pytest.mark.config` - Configuration tests
- `@pytest.mark.utils` - Utility function tests
- `@pytest.mark.slow` - Long-running tests
- `@pytest.mark.requires_mongo` - Tests requiring MongoDB

## Test Fixtures

Common fixtures available in `conftest.py`:

### `sample_training_data`
Generates 500 sample rows of training data with:
- Products: Electronics, Textiles, Machinery, Chemicals, Food Products
- Countries: USA, UK, Germany, France, Canada, Australia, Japan, China
- Dates: Random dates in 2020-2022
- Quantities: 50-5000 units
- Delivery days: 7-45 days

### `sample_prediction_data`
Single row of prediction data for testing.

### `flask_app`
Mock Flask application for testing routes.

### `client`
Flask test client for making requests.

### `mock_mongo`
Mock MongoDB connection for testing database operations.

### `mock_user_data`
Sample user document structure.

### `mock_export_data`
Sample export document structure.

### `mock_prediction_data`
Sample prediction document structure.

## Writing New Tests

### Template for New Test Class:

```python
import pytest

class TestNewFeature:
    """Test description"""
    
    def test_feature_basic_functionality(self, fixture_name):
        """Test basic functionality"""
        # Arrange
        expected = some_value
        
        # Act
        result = function_under_test()
        
        # Assert
        assert result == expected
    
    def test_feature_error_handling(self):
        """Test error handling"""
        with pytest.raises(ValueError):
            function_under_test_with_invalid_input()
```

### Best Practices:

1. **Use Descriptive Names**: Test names should describe what is being tested
   - Good: `test_predict_with_unseen_product`
   - Bad: `test_predict`

2. **Follow AAA Pattern**:
   - **Arrange**: Set up test data
   - **Act**: Execute the code
   - **Assert**: Verify the results

3. **One Assertion Per Test**: Each test should verify one behavior
   - Exception: Multiple assertions that verify one concept

4. **Use Fixtures**: Leverage provided fixtures for common test data

5. **Test Edge Cases**: Don't just test happy paths
   - Test with None, empty strings, negative numbers, etc.

6. **Mock External Dependencies**: Mock MongoDB, file I/O, etc.

7. **Use Parametrization for Multiple Scenarios**:
   ```python
   @pytest.mark.parametrize("input,expected", [
       ("value1", "result1"),
       ("value2", "result2"),
   ])
   def test_multiple_scenarios(self, input, expected):
       assert function(input) == expected
   ```

## Test Coverage

To measure test coverage:

```bash
# Generate coverage report
pytest --cov=. --cov-report=term-missing

# Generate HTML coverage report
pytest --cov=. --cov-report=html
```

Current coverage targets:
- Models: 90%+
- Routes: 85%+
- Config: 95%+
- Utilities: 90%+

## Continuous Integration

These tests can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions
- name: Run Tests
  run: |
    pip install -r requirements.txt
    pytest tests/ -v --cov=. --cov-report=xml

- name: Upload Coverage
  uses: codecov/codecov-action@v3
```

## Troubleshooting

### Tests Fail with MongoDB Connection Error
- Tests use mocked MongoDB by default
- If you need a real MongoDB connection, set up test database
- Ensure `.env` has correct `MONGO_URI` for testing

### Tests Fail with Missing Fixtures
- Ensure `conftest.py` is in the `tests/` directory
- Restart IDE/terminal for pytest to discover fixtures

### Import Errors
- Verify `__init__.py` exists in `tests/` directory
- Check Python path is correctly set

### Slow Tests
- Use `-m "not slow"` to skip slow tests
- Install pytest-xdist for parallel execution

## Adding Tests for New Features

When adding new features:

1. Create test class in appropriate file:
   - Models → `test_demand_predictor.py` or `test_delivery_predictor.py`
   - Routes → `test_app_routes.py`
   - Config → `test_config.py`
   - Utils → `test_utilities.py`

2. Write tests BEFORE or alongside implementation (TDD)

3. Ensure tests cover:
   - Happy path (normal usage)
   - Edge cases (boundary conditions)
   - Error cases (invalid inputs, exceptions)

4. Update this README with new test descriptions

5. Run full test suite to ensure no regressions:
   ```bash
   pytest
   ```

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Unittest.mock Documentation](https://docs.python.org/3/library/unittest.mock.html)
- [Testing Flask Applications](https://flask.palletsprojects.com/testing/)
- [Test-Driven Development](https://en.wikipedia.org/wiki/Test-driven_development)

## Contact & Support

For issues or questions about tests:
1. Check test output for specific error messages
2. Review test documentation in source files
3. Consult the project's main README.md
4. Check GitHub Issues or project wiki

## License

Same as main project