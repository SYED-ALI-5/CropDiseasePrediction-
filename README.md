# CropSense: Deep Learning Crop Disease Classification

This repository contains a full end-to-end implementation of an AI system designed to detect and classify crop diseases from leaf images. 

## Project Architecture & Workflow
The implementation strictly follows a 7-Phase architecture detailed in the project requirements:

1. **Phase 1: Data Preparation** (`notebooks/01_data_preparation.ipynb`)
   - Integration of the PlantVillage Dataset (15 classes across Peppers, Potatoes, Tomatoes).
   - Preprocessing pipelines (224x224 resizing, scaling).
   - Class distribution analysis.
2. **Phase 2: Data Augmentation** (`notebooks/01_data_preparation.ipynb`)
   - Dynamic geometric and lighting augmentations (`RandomFlip`, `RandomRotation`, `RandomContrast`) to mitigate dataset imbalances.
3. **Phase 3: Model Development** (`notebooks/02_training.ipynb`)
   - Custom Baseline CNN architecture.
   - Transfer Learning implementations utilizing MobileNetV2, ResNet50, and EfficientNetB0.
4. **Phase 4: Model Training** (`notebooks/02_training.ipynb`)
   - Execution of the `.fit` loop with Checkpointing and Early Stopping.
5. **Phase 5: Model Evaluation** (`notebooks/03_evaluation.ipynb`)
   - Quantitative reports (Accuracy, Precision, Recall, F1-Score).
   - Confusion matrix heatmaps for visual diagnostic assessment.
6. **Phase 6: Recommendation Engine** (`notebooks/04_visualization.ipynb`)
   - Automated ranking system identifying the top-performing model via combined F1 and Accuracy scores.
   - Outputting an interactive comparative visualization dashboard.
7. **Phase 7: Deliverables & Deployment** (`src/web_app.py`)
   - A lightweight Flask API connecting the "Recommended Model" to a beautiful UI template for real-time leaf image inference.

## Setup & Execution
1. Install dependencies: `pip install -r requirements.txt`
2. Download the Kaggle dataset into `archive/PlantVillage`.
3. Execute the Jupyter Notebooks sequentially (`01` through `04`). *Note: GPU acceleration recommended for `02_training.ipynb`.*
4. To launch the Web App UI: 
   ```
   cd app
   export FLASK_APP=__init__.py
   python -m flask run
   ```
   *Navigate to `http://127.0.0.1:5000` to interact with the dashboard and run predictions.*
