# 🍱 Eco-Mess: College Canteen Food Wastage Predictor & Optimizer

A smart, AI-powered Streamlit application that predicts food wastage in college canteens and provides actionable recommendations to reduce waste, save costs, and lower carbon footprint.

## 🌟 Features

- **🔮 Smart Wastage Prediction** — Predict food wastage based on day, weather, meal type, attendance, and menu items using a trained Random Forest model.
- **📊 Interactive Analytics Dashboard** — Visualize wastage patterns across days, weather conditions, and meal types with beautiful charts.
- **🌍 Carbon Footprint Calculator** — Real-time CO₂ emission estimates based on predicted waste.
- **💡 AI-Driven Recommendations** — Context-aware suggestions for portion control, menu optimization, and waste reduction.
- **🍽️ Live Canteen UI** — Immersive canteen-themed interface with utensil components, warm color palette, and premium typography.

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/abhijeetandchoudhary-dev/harvest-zero-optimizer.git
cd harvest-zero-optimizer

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

## 📁 Project Structure

```
Food_Wastage_Prediction/
├── app.py                          # Main Streamlit application
├── foodwastagepredictionmodel.py   # Model training script
├── food_wastage.csv                # Training dataset
├── food_wastage_model.pkl          # Trained Random Forest model
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## 🛠️ Tech Stack

- **Frontend**: Streamlit with custom CSS
- **ML Model**: Random Forest (scikit-learn)
- **Data**: Pandas, NumPy
- **Visualization**: Matplotlib, Seaborn
- **Deployment**: Streamlit Cloud

## 👩‍💻 Developed By

**Sabilah Sathak** — B.Tech AI & Data Science

## 📜 License

This project is open source and available under the [MIT License](LICENSE).
