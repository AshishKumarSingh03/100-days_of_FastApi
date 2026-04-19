"""
Day 074 Solution: Advanced API Machine Learning Integration
Demonstrates sophisticated ML integration and AI-powered features.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import asyncio

app = FastAPI(
    title="Advanced API Machine Learning Integration",
    description="Sophisticated ML integration and AI-powered features demonstration",
    version="1.0.0"
)

# Enums
class MLModelType(str, Enum):
    CLASSIFICATION = "classification"
    REGRESSION = "regression"
    CLUSTERING = "clustering"
    NLP = "nlp"
    COMPUTER_VISION = "computer_vision"
    RECOMMENDATION = "recommendation"

class ModelStatus(str, Enum):
    TRAINING = "training"
    READY = "ready"
    DEPLOYED = "deployed"
    FAILED = "failed"
    ARCHIVED = "archived"

class PredictionType(str, Enum):
    SINGLE = "single"
    BATCH = "batch"
    STREAMING = "streaming"

class FeatureType(str, Enum):
    NUMERICAL = "numerical"
    CATEGORICAL = "categorical"
    TEXT = "text"
    IMAGE = "image"
    TIME_SERIES = "time_series"

# Models
class MLModel(BaseModel):
    id: str
    name: str
    model_type: MLModelType
    version: str
    status: ModelStatus
    accuracy: Optional[float] = None
    features: List[str] = []
    hyperparameters: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.now)
    trained_at: Optional[datetime] = None
    deployed_at: Optional[datetime] = None

class Feature(BaseModel):
    id: str
    name: str
    feature_type: FeatureType
    description: str
    is_required: bool = True
    default_value: Optional[Any] = None
    validation_rules: Dict[str, Any] = {}

class Prediction(BaseModel):
    id: str
    model_id: str
    input_data: Dict[str, Any]
    prediction: Any
    confidence: Optional[float] = None
    prediction_time_ms: float
    created_at: datetime = Field(default_factory=datetime.now)

class TrainingJob(BaseModel):
    id: str
    model_id: str
    dataset_path: str
    parameters: Dict[str, Any] = {}
    status: ModelStatus
    progress: float = 0.0
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    metrics: Dict[str, float] = {}

class ModelEvaluation(BaseModel):
    id: str
    model_id: str
    test_dataset: str
    metrics: Dict[str, float]
    confusion_matrix: Optional[Dict[str, Any]] = None
    created_at: datetime = Field(default_factory=datetime.now)

# ML Integration Manager
class MLIntegrationManager:
    def __init__(self):
        self.models = {}
        self.features = {}
        self.predictions = {}
        self.training_jobs = {}
        self.evaluations = {}
        self.next_model_id = 1
        self.next_feature_id = 1
        self.next_prediction_id = 1
        self.next_training_id = 1
        self.next_evaluation_id = 1
        
        # Initialize default features
        self._initialize_default_features()
    
    def _initialize_default_features(self):
        """Initialize default ML features"""
        default_features = [
            {
                "name": "age",
                "feature_type": FeatureType.NUMERICAL,
                "description": "User age in years",
                "is_required": True,
                "validation_rules": {"min": 0, "max": 120}
            },
            {
                "name": "income",
                "feature_type": FeatureType.NUMERICAL,
                "description": "Annual income",
                "is_required": True,
                "validation_rules": {"min": 0}
            },
            {
                "name": "education",
                "feature_type": FeatureType.CATEGORICAL,
                "description": "Education level",
                "is_required": False,
                "validation_rules": {"values": ["high_school", "bachelor", "master", "phd"]}
            },
            {
                "name": "text_content",
                "feature_type": FeatureType.TEXT,
                "description": "Text content for NLP",
                "is_required": True,
                "validation_rules": {"max_length": 1000}
            }
        ]
        
        for feature_data in default_features:
            self.create_feature(**feature_data)
    
    def create_model(self, name: str, model_type: MLModelType, version: str,
                    features: List[str], hyperparameters: Dict[str, Any] = None) -> str:
        """Create a new ML model"""
        model_id = f"model_{self.next_model_id:06d}"
        self.next_model_id += 1
        
        model = MLModel(
            id=model_id,
            name=name,
            model_type=model_type,
            version=version,
            status=ModelStatus.READY,
            features=features,
            hyperparameters=hyperparameters or {}
        )
        
        self.models[model_id] = model
        return model_id
    
    def create_feature(self, name: str, feature_type: FeatureType, description: str,
                     is_required: bool = True, default_value: Any = None,
                     validation_rules: Dict[str, Any] = None) -> str:
        """Create a new feature"""
        feature_id = f"feature_{self.next_feature_id:06d}"
        self.next_feature_id += 1
        
        feature = Feature(
            id=feature_id,
            name=name,
            feature_type=feature_type,
            description=description,
            is_required=is_required,
            default_value=default_value,
            validation_rules=validation_rules or {}
        )
        
        self.features[feature_id] = feature
        return feature_id
    
    async def predict(self, model_id: str, input_data: Dict[str, Any],
                     prediction_type: PredictionType = PredictionType.SINGLE) -> Dict[str, Any]:
        """Make prediction using ML model"""
        model = self.models.get(model_id)
        if not model:
            raise ValueError("Model not found")
        
        start_time = datetime.now()
        
        # Validate input data
        validation_result = self._validate_input_data(model, input_data)
        if not validation_result["is_valid"]:
            return {
                "error": "Input validation failed",
                "validation_errors": validation_result["errors"]
            }
        
        # Simulate ML prediction based on model type
        prediction = await self._simulate_prediction(model, input_data)
        
        end_time = datetime.now()
        prediction_time_ms = (end_time - start_time).total_seconds() * 1000
        
        # Store prediction
        prediction_id = f"pred_{self.next_prediction_id:06d}"
        self.next_prediction_id += 1
        
        prediction_record = Prediction(
            id=prediction_id,
            model_id=model_id,
            input_data=input_data,
            prediction=prediction["result"],
            confidence=prediction.get("confidence"),
            prediction_time_ms=prediction_time_ms
        )
        
        self.predictions[prediction_id] = prediction_record
        
        return {
            "prediction_id": prediction_id,
            "prediction": prediction["result"],
            "confidence": prediction.get("confidence"),
            "prediction_time_ms": prediction_time_ms,
            "model_info": {
                "name": model.name,
                "type": model.model_type.value,
                "version": model.version
            }
        }
    
    async def predict_batch(self, model_id: str, input_data_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Make batch predictions"""
        results = []
        
        for input_data in input_data_list:
            result = await self.predict(model_id, input_data)
            results.append(result)
        
        return results
    
    def _validate_input_data(self, model: MLModel, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate input data against model features"""
        errors = []
        
        for feature_name in model.features:
            feature = next((f for f in self.features.values() if f.name == feature_name), None)
            
            if not feature:
                continue
            
            # Check if required feature is missing
            if feature.is_required and feature_name not in input_data:
                errors.append(f"Required feature '{feature_name}' is missing")
                continue
            
            # Validate feature value if present
            if feature_name in input_data:
                value = input_data[feature_name]
                validation_error = self._validate_feature_value(feature, value)
                if validation_error:
                    errors.append(validation_error)
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }
    
    def _validate_feature_value(self, feature: Feature, value: Any) -> Optional[str]:
        """Validate individual feature value"""
        rules = feature.validation_rules
        
        if feature.feature_type == FeatureType.NUMERICAL:
            try:
                num_value = float(value)
                
                if "min" in rules and num_value < rules["min"]:
                    return f"Value {num_value} is below minimum {rules['min']}"
                
                if "max" in rules and num_value > rules["max"]:
                    return f"Value {num_value} is above maximum {rules['max']}"
            
            except (ValueError, TypeError):
                return f"Value '{value}' is not a valid number"
        
        elif feature.feature_type == FeatureType.CATEGORICAL:
            if "values" in rules and value not in rules["values"]:
                return f"Value '{value}' is not in allowed values: {rules['values']}"
        
        elif feature.feature_type == FeatureType.TEXT:
            if isinstance(value, str):
                if "max_length" in rules and len(value) > rules["max_length"]:
                    return f"Text length {len(value)} exceeds maximum {rules['max_length']}"
        
        return None
    
    async def _simulate_prediction(self, model: MLModel, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate ML prediction based on model type"""
        await asyncio.sleep(0.1)  # Simulate processing time
        
        if model.model_type == MLModelType.CLASSIFICATION:
            # Simulate binary classification
            score = 0.0
            
            if "age" in input_data:
                age = float(input_data["age"])
                score += (age / 100) * 0.3
            
            if "income" in input_data:
                income = float(input_data["income"])
                score += min(income / 100000, 1.0) * 0.4
            
            if "education" in input_data:
                education_scores = {"high_school": 0.1, "bachelor": 0.2, "master": 0.3, "phd": 0.4}
                score += education_scores.get(input_data["education"], 0.1)
            
            probability = min(score, 1.0)
            prediction = "approved" if probability > 0.5 else "rejected"
            
            return {
                "result": prediction,
                "confidence": abs(probability - 0.5) * 2,
                "probability": probability
            }
        
        elif model.model_type == MLModelType.REGRESSION:
            # Simulate regression
            base_value = 1000.0
            
            if "age" in input_data:
                base_value += float(input_data["age"]) * 10
            
            if "income" in input_data:
                base_value += float(input_data["income"]) * 0.05
            
            # Add some randomness
            import random
            noise = random.uniform(-100, 100)
            
            return {
                "result": base_value + noise,
                "confidence": 0.85
            }
        
        elif model.model_type == MLModelType.NLP:
            # Simulate NLP prediction
            text = input_data.get("text_content", "")
            
            # Simple sentiment analysis
            positive_words = ["good", "great", "excellent", "amazing", "wonderful"]
            negative_words = ["bad", "terrible", "awful", "horrible", "disappointing"]
            
            text_lower = text.lower()
            positive_count = sum(1 for word in positive_words if word in text_lower)
            negative_count = sum(1 for word in negative_words if word in text_lower)
            
            if positive_count > negative_count:
                sentiment = "positive"
                confidence = min(positive_count / (positive_count + negative_count + 1), 1.0)
            elif negative_count > positive_count:
                sentiment = "negative"
                confidence = min(negative_count / (positive_count + negative_count + 1), 1.0)
            else:
                sentiment = "neutral"
                confidence = 0.5
            
            return {
                "result": {
                    "sentiment": sentiment,
                    "positive_words": positive_count,
                    "negative_words": negative_count,
                    "text_length": len(text)
                },
                "confidence": confidence
            }
        
        elif model.model_type == MLModelType.RECOMMENDATION:
            # Simulate recommendation
            user_id = input_data.get("user_id", "default")
            
            # Mock recommendations based on user preferences
            recommendations = [
                {"item_id": "item_1", "score": 0.95, "category": "electronics"},
                {"item_id": "item_2", "score": 0.87, "category": "books"},
                {"item_id": "item_3", "score": 0.82, "category": "clothing"}
            ]
            
            return {
                "result": recommendations[:5],  # Top 5 recommendations
                "confidence": 0.78
            }
        
        else:
            # Default prediction
            return {
                "result": "default_prediction",
                "confidence": 0.5
            }
    
    def create_training_job(self, model_id: str, dataset_path: str,
                         parameters: Dict[str, Any] = None) -> str:
        """Create a training job"""
        training_id = f"training_{self.next_training_id:06d}"
        self.next_training_id += 1
        
        training_job = TrainingJob(
            id=training_id,
            model_id=model_id,
            dataset_path=dataset_path,
            parameters=parameters or {},
            status=ModelStatus.TRAINING
        )
        
        self.training_jobs[training_id] = training_job
        
        # Simulate training progress
        asyncio.create_task(self._simulate_training(training_id))
        
        return training_id
    
    async def _simulate_training(self, training_id: str):
        """Simulate model training"""
        training_job = self.training_jobs.get(training_id)
        if not training_job:
            return
        
        # Simulate training progress
        progress_steps = [0.1, 0.25, 0.5, 0.75, 0.9, 1.0]
        
        for progress in progress_steps:
            await asyncio.sleep(1)  # Simulate training time
            training_job.progress = progress
        
        # Update model status
        model = self.models.get(training_job.model_id)
        if model:
            model.status = ModelStatus.READY
            model.trained_at = datetime.now()
            model.accuracy = 0.87  # Simulated accuracy
        
        # Complete training job
        training_job.status = ModelStatus.READY
        training_job.completed_at = datetime.now()
        training_job.progress = 1.0
        training_job.metrics = {
            "accuracy": 0.87,
            "precision": 0.85,
            "recall": 0.89,
            "f1_score": 0.87
        }
    
    def create_model_evaluation(self, model_id: str, test_dataset: str) -> str:
        """Create model evaluation"""
        evaluation_id = f"eval_{self.next_evaluation_id:06d}"
        self.next_evaluation_id += 1
        
        # Simulate evaluation metrics
        metrics = {
            "accuracy": 0.89,
            "precision": 0.87,
            "recall": 0.91,
            "f1_score": 0.89,
            "auc_roc": 0.92
        }
        
        confusion_matrix = {
            "true_positive": 450,
            "true_negative": 380,
            "false_positive": 70,
            "false_negative": 100
        }
        
        evaluation = ModelEvaluation(
            id=evaluation_id,
            model_id=model_id,
            test_dataset=test_dataset,
            metrics=metrics,
            confusion_matrix=confusion_matrix
        )
        
        self.evaluations[evaluation_id] = evaluation
        return evaluation_id
    
    def get_model_performance_metrics(self, model_id: str) -> Dict[str, Any]:
        """Get comprehensive model performance metrics"""
        model = self.models.get(model_id)
        if not model:
            return {}
        
        # Get predictions for this model
        model_predictions = [
            pred for pred in self.predictions.values()
            if pred.model_id == model_id
        ]
        
        # Get evaluations for this model
        model_evaluations = [
            eval for eval in self.evaluations.values()
            if eval.model_id == model_id
        ]
        
        # Calculate statistics
        total_predictions = len(model_predictions)
        avg_confidence = sum(pred.confidence or 0 for pred in model_predictions) / total_predictions if total_predictions > 0 else 0
        avg_prediction_time = sum(pred.prediction_time_ms for pred in model_predictions) / total_predictions if total_predictions > 0 else 0
        
        return {
            "model_info": {
                "id": model.id,
                "name": model.name,
                "type": model.model_type.value,
                "version": model.version,
                "status": model.status.value,
                "accuracy": model.accuracy
            },
            "prediction_statistics": {
                "total_predictions": total_predictions,
                "average_confidence": avg_confidence,
                "average_prediction_time_ms": avg_prediction_time
            },
            "evaluations": [eval.dict() for eval in model_evaluations],
            "latest_evaluation": model_evaluations[-1].dict() if model_evaluations else None
        }
    
    def get_ml_statistics(self) -> Dict[str, Any]:
        """Get ML integration statistics"""
        total_models = len(self.models)
        total_features = len(self.features)
        total_predictions = len(self.predictions)
        total_training_jobs = len(self.training_jobs)
        total_evaluations = len(self.evaluations)
        
        # Model type distribution
        model_type_counts = {}
        for model in self.models.values():
            model_type = model.model_type.value
            model_type_counts[model_type] = model_type_counts.get(model_type, 0) + 1
        
        # Model status distribution
        status_counts = {}
        for model in self.models.values():
            status = model.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Feature type distribution
        feature_type_counts = {}
        for feature in self.features.values():
            feature_type = feature.feature_type.value
            feature_type_counts[feature_type] = feature_type_counts.get(feature_type, 0) + 1
        
        return {
            "total_models": total_models,
            "total_features": total_features,
            "total_predictions": total_predictions,
            "total_training_jobs": total_training_jobs,
            "total_evaluations": total_evaluations,
            "model_type_distribution": model_type_counts,
            "model_status_distribution": status_counts,
            "feature_type_distribution": feature_type_counts,
            "average_model_accuracy": sum(m.accuracy or 0 for m in self.models.values()) / total_models if total_models > 0 else 0
        }

# Initialize ML manager
ml_manager = MLIntegrationManager()

# Create sample models
classification_model_id = ml_manager.create_model(
    "Loan Approval Classifier",
    MLModelType.CLASSIFICATION,
    "1.0.0",
    ["age", "income", "education"],
    {"algorithm": "random_forest", "n_estimators": 100}
)

nlp_model_id = ml_manager.create_model(
    "Sentiment Analyzer",
    MLModelType.NLP,
    "1.0.0",
    ["text_content"],
    {"model": "bert", "max_length": 512}
)

recommendation_model_id = ml_manager.create_model(
    "Product Recommender",
    MLModelType.RECOMMENDATION,
    "1.0.0",
    ["user_id", "category"],
    {"algorithm": "collaborative_filtering", "neighbors": 50}
)

# API Endpoints
@app.post("/ml/models")
async def create_model(name: str, model_type: MLModelType, version: str,
                    features: List[str], hyperparameters: Dict[str, Any] = None):
    """Create a new ML model"""
    model_id = ml_manager.create_model(name, model_type, version, features, hyperparameters)
    return {"model_id": model_id, "message": "Model created successfully"}

@app.get("/ml/models")
async def list_models():
    """List all ML models"""
    return {"models": [model.dict() for model in ml_manager.models.values()]}

@app.post("/ml/models/{model_id}/predict")
async def make_prediction(model_id: str, input_data: Dict[str, Any],
                     prediction_type: PredictionType = PredictionType.SINGLE):
    """Make prediction using ML model"""
    result = await ml_manager.predict(model_id, input_data, prediction_type)
    return result

@app.post("/ml/models/{model_id}/predict-batch")
async def make_batch_prediction(model_id: str, input_data_list: List[Dict[str, Any]]):
    """Make batch predictions"""
    results = await ml_manager.predict_batch(model_id, input_data_list)
    return {"predictions": results, "total": len(results)}

@app.post("/ml/models/{model_id}/train")
async def train_model(model_id: str, dataset_path: str,
                   parameters: Dict[str, Any] = None):
    """Train ML model"""
    training_id = ml_manager.create_training_job(model_id, dataset_path, parameters)
    return {"training_id": training_id, "message": "Training job started"}

@app.get("/ml/training/{training_id}")
async def get_training_status(training_id: str):
    """Get training job status"""
    training_job = ml_manager.training_jobs.get(training_id)
    if not training_job:
        raise HTTPException(status_code=404, detail="Training job not found")
    
    return training_job.dict()

@app.post("/ml/models/{model_id}/evaluate")
async def evaluate_model(model_id: str, test_dataset: str):
    """Evaluate ML model"""
    evaluation_id = ml_manager.create_model_evaluation(model_id, test_dataset)
    return {"evaluation_id": evaluation_id, "message": "Model evaluation started"}

@app.get("/ml/models/{model_id}/performance")
async def get_model_performance(model_id: str):
    """Get model performance metrics"""
    metrics = ml_manager.get_model_performance_metrics(model_id)
    return metrics

@app.get("/ml/statistics")
async def get_ml_statistics():
    """Get ML integration statistics"""
    return ml_manager.get_ml_statistics()

# Demo endpoints
@app.post("/demo/classification-demo")
async def classification_demo():
    """Demonstrate classification model"""
    
    test_data = [
        {"age": 25, "income": 50000, "education": "bachelor"},
        {"age": 35, "income": 75000, "education": "master"},
        {"age": 45, "income": 120000, "education": "phd"},
        {"age": 28, "income": 35000, "education": "high_school"}
    ]
    
    predictions = []
    for data in test_data:
        result = await ml_manager.predict(classification_model_id, data)
        predictions.append({
            "input": data,
            "prediction": result["prediction"],
            "confidence": result["confidence"]
        })
    
    return {
        "message": "Classification demonstration completed",
        "model_id": classification_model_id,
        "predictions": predictions,
        "model_performance": ml_manager.get_model_performance_metrics(classification_model_id)
    }

@app.post("/demo/nlp-demo")
async def nlp_demo():
    """Demonstrate NLP model"""
    
    test_texts = [
        "This product is amazing! I love it so much.",
        "The service was terrible and very disappointing.",
        "It's okay, nothing special but not bad either.",
        "Excellent quality and fast delivery!",
        "Worst purchase I've ever made."
    ]
    
    predictions = []
    for text in test_texts:
        result = await ml_manager.predict(nlp_model_id, {"text_content": text})
        predictions.append({
            "text": text,
            "sentiment": result["prediction"]["sentiment"],
            "confidence": result["confidence"],
            "analysis": result["prediction"]
        })
    
    return {
        "message": "NLP demonstration completed",
        "model_id": nlp_model_id,
        "predictions": predictions,
        "model_performance": ml_manager.get_model_performance_metrics(nlp_model_id)
    }

@app.post("/demo/recommendation-demo")
async def recommendation_demo():
    """Demonstrate recommendation model"""
    
    test_users = [
        {"user_id": "user_123", "category": "electronics"},
        {"user_id": "user_456", "category": "books"},
        {"user_id": "user_789", "category": "clothing"}
    ]
    
    recommendations = []
    for user_data in test_users:
        result = await ml_manager.predict(recommendation_model_id, user_data)
        recommendations.append({
            "user": user_data,
            "recommendations": result["prediction"],
            "confidence": result["confidence"]
        })
    
    return {
        "message": "Recommendation demonstration completed",
        "model_id": recommendation_model_id,
        "recommendations": recommendations,
        "model_performance": ml_manager.get_model_performance_metrics(recommendation_model_id)
    }

@app.post("/demo/model-training-workflow")
async def model_training_workflow():
    """Demonstrate complete model training workflow"""
    
    # Create a new model
    new_model_id = ml_manager.create_model(
        "Demo Model",
        MLModelType.CLASSIFICATION,
        "1.0.0",
        ["age", "income"],
        {"algorithm": "decision_tree"}
    )
    
    # Start training
    training_id = ml_manager.create_training_job(
        new_model_id,
        "/datasets/training_data.csv",
        {"epochs": 100, "learning_rate": 0.01}
    )
    
    # Wait for training to complete (simulated)
    await asyncio.sleep(3)
    
    # Evaluate model
    evaluation_id = ml_manager.create_model_evaluation(
        new_model_id,
        "/datasets/test_data.csv"
    )
    
    # Get final model info
    model_performance = ml_manager.get_model_performance_metrics(new_model_id)
    
    return {
        "message": "Model training workflow completed",
        "model_id": new_model_id,
        "training_id": training_id,
        "evaluation_id": evaluation_id,
        "model_performance": model_performance
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Advanced API Machine Learning Integration",
        "model_types": [t.value for t in MLModelType],
        "model_statuses": [s.value for s in ModelStatus],
        "prediction_types": [t.value for t in PredictionType],
        "feature_types": [t.value for t in FeatureType],
        "endpoints": {
            "models": {
                "create": "POST /ml/models",
                "list": "GET /ml/models",
                "predict": "POST /ml/models/{model_id}/predict",
                "predict_batch": "POST /ml/models/{model_id}/predict-batch",
                "train": "POST /ml/models/{model_id}/train",
                "evaluate": "POST /ml/models/{model_id}/evaluate",
                "performance": "GET /ml/models/{model_id}/performance"
            },
            "training": {
                "status": "GET /ml/training/{training_id}"
            },
            "statistics": "GET /ml/statistics"
        },
        "demo": {
            "classification": "/demo/classification-demo",
            "nlp": "/demo/nlp-demo",
            "recommendation": "/demo/recommendation-demo",
            "training_workflow": "/demo/model-training-workflow"
        },
        "features": [
            "Multiple ML model types",
            "Feature validation",
            "Single and batch predictions",
            "Model training and evaluation",
            "Performance monitoring",
            "Real-time predictions",
            "Model versioning",
            "Comprehensive metrics"
        ],
        "ml_concepts": {
            "classification": "Predict discrete categories",
            "regression": "Predict continuous values",
            "nlp": "Natural language processing",
            "recommendation": "Suggest relevant items",
            "clustering": "Group similar data points",
            "computer_vision": "Image and video analysis"
        },
        "model_lifecycle": {
            "creation": "Define model architecture",
            "training": "Learn from data",
            "evaluation": "Test performance",
            "deployment": "Make available for predictions",
            "monitoring": "Track performance over time",
            "retraining": "Update with new data"
        },
        "prediction_types": {
            "single": "Predict one instance",
            "batch": "Predict multiple instances",
            "streaming": "Real-time continuous predictions"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
