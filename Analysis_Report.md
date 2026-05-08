# Comparative Analysis & Research Report: CNN vs Transfer Learning

**Date:** April 2026
**Project:** CropSense

## 1. Abstract
*To be filled post-training.* 
This section will summarize the goal of classifying 15 classes of plant diseases and briefly state which model performed best overall based on the testing.

## 2. Methodology
- **Dataset**: The PlantVillage dataset. Class imbalance was mitigated via data augmentation logic embedded directly into the TensorFlow model graphs.
- **Architectures**: 
  - A custom 3-block Convolutional Neural Network (Baseline).
  - Transfer learning leveraging MobileNetV2, ResNet50, and EfficientNetB0 initialized with `imagenet` weights.
- **Optimization**: Adam optimizer (lr=0.001) with early stopping monitoring validation loss.

## 3. Performance Results
*To be populated using the outputs from Phase 5 (`03_evaluation.ipynb`) and Phase 6 (`04_visualization.ipynb`).*

| Model Architecture | Accuracy | F1-Score (Macro) | Precision | Recall | Combined Rank |
|--------------------|----------|------------------|-----------|--------|---------------|
| Baseline CNN       | TBD      | TBD              | TBD       | TBD    | TBD           |
| MobileNetV2        | TBD      | TBD              | TBD       | TBD    | TBD           |
| ResNet50           | TBD      | TBD              | TBD       | TBD    | TBD           |
| EfficientNetB0     | TBD      | TBD              | TBD       | TBD    | TBD           |

## 4. Interpretation and Discussion
*Guidance for completing this section:*
- **Simplicity vs. Complexity**: Discuss how the baseline CNN compared to the highly complex ResNet50. Did the baseline overfit quicker?
- **Efficiency**: MobileNetV2 usually trains faster and uses fewer parameters. Is its accuracy trade-off worth the efficiency for edge devices?
- **Generalization**: Which model had the least variance between training and validation loss curves?

## 5. Final Recommendation
Based on the recommendation engine output, the model chosen for the final web application deployment is **[INSERT RECOMMENDED MODEL HERE]**, owing to its superior combined metric score.

## 6. Future Work
- Deploying the model to mobile architectures (TFLite).
- Increasing dataset variance with field-captured images rather than controlled background images.
