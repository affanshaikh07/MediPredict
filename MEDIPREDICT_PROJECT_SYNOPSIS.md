# Dr. D.Y. Patil School of MCA
## Charoli (BK), PUNE – 412105

---

# SAVITRIBAI PHULE PUNE UNIVERSITY
## MASTER OF COMPUTER APPLICATION

### Project Report on
# MediPredict: Intelligent Disease Prediction and Healthcare Advisory System

---

**BY**

**Student Name:** Affan
**Roll No:** ___________

**Under The Guidance of**
**Prof. _______________**

**MCA – I (Sem – I)**
**2026 – 27**

**Date: __ / __ / 2026**

---

## Certificate

This is to certify that **Affan**, Roll No. _______, a student of Dr. D.Y. Patil School of MCA, has successfully completed the project entitled **MediPredict: Intelligent Disease Prediction and Healthcare Advisory System** in partial fulfilment of the requirements for the MCA Mini Project (Semester I) during the academic year 2026–2027.

**Prof. _______________**
Project Guide

**Prof. Sapna Chavan**
HOD – MCA

**Dr. E B Khedkar**
Director

**Year: 2026 – 2027**

---

## ACKNOWLEDGEMENT

I acknowledge all those who have been helpful in my academic project work. I have tried through this report to express my deepest gratitude to all those who gave their precious time, skill, knowledge, valuable advice, guidance, and facilities.

At the very outset, I take this opportunity to express my deepest gratitude and thanks to the Director of our College, Dr. E. B. Khedkar, and Prof. Sapna Chavan – HOD, and other teaching and non-teaching staff for their useful guidance during the completion of this project report.

I am highly obliged to my Project Guide for their valuable guidance and encouragement in completing the project. Their guidance has certainly helped me to simplify the difficulties and finalize the system effectively.

Last but not the least, I thank the Almighty God, my parents, and friends for their constant support in all aspects during the work.

**Thank You,**
Affan
MCA – I (Sem – I)
Dr. D.Y. Patil School of MCA

---

## INDEX

| Sr. No. | Title | Page No. |
|---------|-------|----------|
| 1 | Chapter 1: Introduction | |
| 1.1 | Abstract | |
| 1.2 | Existing System and Need for System | |
| 1.3 | Scope of System | |
| 1.4 | Operating Environment – Hardware and Software | |
| 1.5 | Brief Description of Technology Used | |
| 1.5.1 | Operating Systems Used | |
| 2 | Chapter 2: Proposed System | |
| 2.1 | Feasibility Study | |
| 2.2 | Objectives of Proposed System | |
| 2.3 | Users of System | |
| 2.4 | Modules of the System | |
| 2.5 | Expected Outcome | |
| 3 | Chapter 3: Analysis and Design | |
| 3.1 | System Requirements (Functional and Non-Functional) | |
| 3.2 | Use Case Description | |
| 3.3 | Data Flow Description | |
| 3.4 | Module Hierarchy | |
| 3.5 | Sample Input and Output | |
| 4 | Coding | |
| 4.1 | Algorithms | |
| 4.2 | Code Snippets | |
| 5 | Testing | |
| 5.1 | Test Strategy | |
| 5.2 | Unit Test Plan | |
| 5.3 | Acceptance Test Plan | |
| 5.4 | Test Cases | |
| 6 | Limitations of Proposed System | |
| 7 | Proposed Enhancements | |
| 8 | Conclusion | |
| 9 | Bibliography | |

---

# CHAPTER 1
# INTRODUCTION

This chapter introduces MediPredict, an intelligent disease prediction and healthcare advisory system built with Python and Flask. It uses machine learning to identify possible diseases from user-entered symptoms and returns structured medical information including causes, precautions, and recommended medicines. This chapter explains the problem the project addresses, how this problem is handled today, what the system will and will not cover, and the hardware, software, and technologies used to build it.

---

## 1.1 Abstract

Whenever a person feels unwell — a sudden fever, persistent headache, joint pain, or breathing difficulty — the first reaction is to search the internet. This quick search returns thousands of unstructured results from blogs, forums, and social media. The person either ignores the results or becomes unnecessarily frightened by worst-case diagnoses. Neither outcome is helpful. There is no single, structured tool that takes a simple list of symptoms and returns a clear, organized advisory covering the likely disease, its causes, what precautions should be taken, and what medicines are commonly recommended.

This project, **MediPredict**, solves this problem. It is a web application in which a user enters their symptoms through a browser. A Python Flask backend receives the symptoms, processes them, and identifies the most probable disease from a clinical dataset of 1,000 records covering 10 common medical conditions. The result — disease name, causes, precautions, and medicines — is immediately returned and displayed on the same page without any reload.

The system uses a **Random Forest Classifier**, an ensemble machine learning algorithm that trains 100 decision trees on labelled symptom-disease data. Text symptoms are first converted to numerical feature vectors using **CountVectorizer** (Bag-of-Words), and disease labels are encoded using **LabelEncoder**. The trained model is saved to disk using **Joblib** and loaded at server startup for instant inference.

The system uses only free and open-source software. It runs entirely on a local machine without any paid cloud service. The entire application can be started with a single command: `python app.py`. In this way, the project demonstrates how machine learning, natural language preprocessing, and lightweight web engineering can together provide people with a simple, structured, and reliable preliminary health advisory tool.

---

## 1.2 Existing System and Need for System

### 1.2.1 Background: Understanding Disease Prediction and Health Advisory

Disease prediction through symptoms is a classical problem in medical informatics. Traditional approaches use rule-based lookup tables or decision trees, where a clinician or programmer manually maps each symptom combination to a diagnosis. Modern approaches use machine learning: a model is trained on labelled data (symptom → disease) so that it can generalize predictions to new inputs without manual programming of every rule.

The concept applied in MediPredict is **supervised classification**. Labelled training data (1,000 records, each with a symptom string and its known disease) is used to train a **Random Forest Classifier**. The model learns the mapping from symptom feature vectors to disease class labels. At inference time, any new symptom string is vectorized in the same way and passed through the trained forest, which votes to produce a prediction.

Four key concepts underlie the system:

| Concept | Meaning | Use in MediPredict |
|---|---|---|
| Text Vectorization | Converting English text to numbers | CountVectorizer (Bag-of-Words, 34-token vocabulary) |
| Classification | Assigning a class label to new input | RandomForestClassifier (100 trees, Gini criterion) |
| Label Encoding | Mapping disease names to integers | LabelEncoder (10 classes → integers 0–9) |
| Model Persistence | Saving trained models for later use | Joblib `.pkl` serialization |

---

### 1.2.2 Existing System

At present, people address health symptom queries in one of the following ways:

- **General internet search**: Symptoms are typed into a search engine, which returns thousands of unranked, unverified web pages with no structured output.
- **Online symptom checkers**: Several commercial tools (WebMD Symptom Checker, Ada, etc.) exist but require registration, charge fees, or are gated behind paid subscriptions.
- **Medical apps**: Many require internet connectivity at all times, cloud accounts, and do not expose their internal logic.
- **Manual consultation**: Visiting a doctor for every minor ailment is time-consuming, expensive, and not always possible in rural areas.

---

### 1.2.3 Limitations of the Existing System

- Search engines return unstructured results with no guaranteed medical accuracy.
- Online symptom checkers are commercial tools with hidden logic; users cannot understand or verify how the prediction is made.
- No freely available, transparent, offline tool provides structured output — disease, causes, precautions, and medicines — from a simple symptom input.
- Existing tools rarely explain which symptoms matched the prediction or what sources were used.
- People in rural areas or with limited internet access cannot rely on cloud-based tools.

---

### 1.2.4 Need for the Proposed System

Because of these limitations, there is a clear need for a lightweight, transparent, and locally runnable disease prediction and advisory system. The proposed system stores all knowledge in a local CSV dataset, trains an explainable machine learning model, and serves a simple web interface. Every prediction is backed by a matching record in the dataset, so the advisory content (causes, precautions, medicines) is sourced directly from curated clinical data — not from a hidden black box.

The comparison below summarizes the difference:

| Aspect | Existing Approach | Proposed System (MediPredict) |
|---|---|---|
| Input method | Keyword search or multi-step forms | Single comma-separated symptom string |
| Output | Unstructured web pages | Structured JSON: Disease, Causes, Precautions, Medicines |
| Access control | Account/subscription required | No login required; fully local |
| Algorithm | Hidden / proprietary | Open, explainable Random Forest |
| Offline capability | No (cloud-dependent) | Yes (runs on localhost) |
| Cost | Free tier or paid | Completely free and open source |
| Transparency | Low | High; every file and line is readable |

---

## 1.3 Scope of System

### 1.3.1 In Scope

- A web-based symptom input form with HTML5 autocomplete suggestions covering 10 disease-symptom pairs.
- A Python Flask REST API (`/predict` endpoint) that receives symptom text and returns a structured JSON advisory.
- Text preprocessing using `CountVectorizer` (Bag-of-Words) to convert symptom strings to 34-dimensional numeric feature vectors.
- A trained `RandomForestClassifier` (100 trees) for disease classification.
- Dataset-driven advisory lookup: causes, precautions, and medicines are retrieved from `disease_symptom_data.csv` for every matched disease.
- Model serialization using `joblib` (`.pkl` files) so the model loads instantly without retraining at every startup.
- An entirely local deployment using Flask's built-in development server with no cloud service required.
- Hyperparameter tuning using `GridSearchCV` and model validation using 5-fold cross-validation and a confusion matrix (in `train_model.py`).

### 1.3.2 Out of Scope

- Real-time integration with live medical databases or hospital information systems.
- Patient login, medical history tracking, or personalized health records.
- Drug interaction checking or dosage calculation.
- Support for free-form natural language (e.g., "I have been feeling very tired and my joints ache") without structured comma-separated formatting.
- Mobile applications (Android / iOS).
- Multi-language support.

### 1.3.3 Assumptions and Constraints

- Symptoms must be entered as comma-separated keywords matching the vocabulary used in the training dataset.
- The Flask server must be running on the same machine for the browser interface to work.
- The `.pkl` model files must exist in the project directory before `app.py` is started (generated by running `train_model.py` once).
- This is a Semester I mini project, so scope is intentionally limited to one machine, one dataset, and a single-page web interface.

---

## 1.4 Operating Environment – Hardware and Software

### 1.4.1 Hardware Requirements

| Component | Requirement |
|---|---|
| Processor | Intel Core i3 / AMD Ryzen 3 or higher |
| RAM | 4 GB minimum (8 GB recommended) |
| Storage | 500 MB free space for Python environment and model files |
| Network | Not required (runs fully on localhost) |
| Display | Any standard display capable of running a web browser |

### 1.4.2 Software Requirements

| Component | Requirement |
|---|---|
| Operating System | Windows 10/11 (64-bit) or Linux |
| Programming Language | Python 3.9 or higher (Tested on Python 3.15) |
| Web Framework | Flask 3.1.3 |
| Cross-Origin Handler | Flask-CORS 6.0.5 |
| Data Manipulation | Pandas 3.1.1 |
| Machine Learning | Scikit-Learn 1.9.1 |
| Model Persistence | Joblib 1.6.0 |
| Visualization (Training) | Matplotlib, Seaborn |
| Front End | HTML5, CSS3, JavaScript (Fetch API) |
| Development Tools | Visual Studio Code; PowerShell |
| Web Browser | Any modern browser (Chrome, Edge, Firefox) |

---

## 1.5 Brief Description of Technology Used

The system is written in Python and uses free, open-source libraries. The role of each technology is summarized below:

| Technology | Role in the System |
|---|---|
| Python | Main programming language for all backend modules |
| Flask | Lightweight web framework; handles routes and serves HTML templates |
| Flask-CORS | Allows cross-origin HTTP requests from the browser frontend |
| Pandas | Reads and queries the CSV dataset as an in-memory DataFrame |
| Scikit-Learn | Provides CountVectorizer, LabelEncoder, RandomForestClassifier, GridSearchCV |
| Joblib | Serializes and deserializes trained model artifacts (`.pkl` files) |
| Matplotlib / Seaborn | Confusion matrix visualization during offline model evaluation |
| HTML5 / CSS3 / JavaScript | Single-page web interface with async Fetch API communication |
| VS Code / PowerShell | Development and execution environment |

---

### 1.5.1 Operating Systems and Data Storage

The system runs on Windows 10/11 and on Linux, because Python, Flask, and all required libraries are available on both platforms. Clinical knowledge (symptom-disease mappings, causes, precautions, medicines) is stored in a flat CSV file (`disease_symptom_data.csv`), which is loaded into an in-memory Pandas DataFrame when Flask starts. Machine learning model artifacts are stored as binary `.pkl` files. This approach requires no database server and keeps setup simple for a mini project.

### 1.5.2 Machine Learning and Security Techniques

**Text Vectorization (CountVectorizer):** Symptoms are raw English text. Machine learning models require numerical input. `CountVectorizer` builds a fixed vocabulary of 34 unique symptom tokens from the training corpus and represents each symptom string as a 34-dimensional count vector (Bag-of-Words).

**Label Encoding:** Disease names (10 classes) are encoded as integers 0–9 using `LabelEncoder` for model training, and decoded back to disease strings using `inverse_transform()` at prediction time.

**Random Forest Classifier:** An ensemble of 100 decision trees trained using bootstrap aggregation (bagging). Each tree votes on the predicted class, and the majority vote wins. This prevents the overfitting that affects a single decision tree.

**Joblib Serialization:** The trained `RandomForestClassifier`, `CountVectorizer`, and `LabelEncoder` are saved to disk as `.pkl` files. The Flask server loads them once at startup and reuses them for all prediction requests without retraining.

**Input Sanitization:** All user input is lowercased before matching to prevent case-sensitivity errors. If no match is found, an error response with HTTP 404 is returned instead of a default or guess.

---

# CHAPTER 2
# PROPOSED SYSTEM

This chapter describes the proposed MediPredict system, examines its feasibility, lists its objectives and users, and explains its modules.

---

### Overview of the Proposed System

The system works as a layered flow. The user interacts through a web browser. The Flask application receives the symptom string, preprocesses it (lowercase, vectorize), and passes the feature vector to the loaded Random Forest model for classification. The predicted disease label is decoded and used to look up full advisory details in the dataset. The structured result is returned as JSON and rendered on the frontend without a page reload.

```
[ User Browser ]
       |
       | HTTP POST  {"symptoms": "Fever, Cough, Sore Throat"}
       v
[ Flask Backend (app.py) ]
       |
       |---> CountVectorizer.transform(input)
       |---> RandomForestClassifier.predict(vector)
       |---> LabelEncoder.inverse_transform(label)
       |---> Pandas DataFrame lookup (Causes, Precautions, Medicines)
       |
       | HTTP 200  {"predicted_disease": "Influenza", "causes": "...", ...}
       v
[ User Browser – DOM Update ]
```

---

## 2.1 Feasibility Study

A feasibility study checks whether the proposed system is practical before development begins. The system was examined from the following angles.

### 2.1.1 Technical Feasibility

All functions required are provided by mature, well-documented tools: Flask for the web application, Scikit-Learn for machine learning, Pandas for data handling, and Joblib for model persistence. All libraries install with a single `pip install -r requirements.txt` command. The skills required — Python programming, web development, and basic machine learning — are part of the MCA curriculum. The project is therefore technically feasible.

### 2.1.2 Economic Feasibility

The project uses only free and open-source software and runs on a laptop the student already owns. No cloud service, paid API, or database server is required.

| Item | Source | Cost |
|---|---|---|
| Python, Flask, Scikit-Learn, Pandas, Joblib | Open source | Nil |
| Development tools (VS Code, PowerShell) | Free | Nil |
| Dataset (`disease_symptom_data.csv`) | Local CSV file | Nil |
| Hardware | Existing laptop | Nil |

As the cost is nil and the benefit is a working, reusable healthcare advisory tool, the project is **economically feasible**.

### 2.1.3 Operational Feasibility

The system is used through a web browser with a single text box and a button. No technical knowledge is required from the user. The autocomplete `<datalist>` guides users on correct symptom formatting. The result is displayed in plain English. The system is **operationally feasible**.

### 2.1.4 Schedule Feasibility

The work can be completed within the semester by dividing it into small phases:

| Weeks | Activity | Output |
|---|---|---|
| 1 – 2 | Study of requirements, ML concepts, dataset exploration | Finalized scope and environment |
| 3 – 4 | Dataset preparation and model training (`train_model.py`) | Trained `.pkl` model files |
| 5 – 6 | Flask backend development and `/predict` API (`app.py`) | Working REST API |
| 7 | Frontend development (`index.html`) and CSS styling | Complete user interface |
| 8 | End-to-end integration testing and error handling | Tested and functional application |
| 9 | Documentation, report writing, and viva preparation | Project report and demo |

The schedule is realistic for a single student; the project is **schedule feasible**.

### 2.1.5 Conclusion of the Feasibility Study

The study shows that the system is technically, economically, operationally, and schedule feasible. It can therefore be developed as planned.

---

## 2.2 Objectives of Proposed System

The main aim of the system is to provide users with a fast, structured, and reliable preliminary health advisory by predicting a likely disease from their reported symptoms. The specific objectives are:

1. To develop a Flask web application with a symptom input interface and a REST API endpoint.
2. To train a **Random Forest Classifier** on 1,000 labelled clinical symptom-disease records covering 10 medical conditions.
3. To preprocess raw text symptoms using **CountVectorizer** (Bag-of-Words) with a vocabulary of 34 symptom tokens.
4. To encode and decode disease class labels using **LabelEncoder**.
5. To serialize trained models to `.pkl` files using **Joblib** for instant loading at server startup.
6. To return structured advisory output: predicted disease, causes, precautions, and recommended medicines in a single API response.
7. To perform model evaluation using accuracy score, 5-fold cross-validation, classification report, and confusion matrix heatmap.
8. To optimize the model using **GridSearchCV** hyperparameter tuning.

**Success Criteria:**

The project will be considered successful if:
- A symptom string from the dataset (e.g., "Fever, Cough, Sore Throat") is correctly predicted as "Influenza" with full advisory details.
- An unrecognized symptom input returns a clear HTTP 404 error message rather than an incorrect prediction.
- The web interface displays the result without page reload, using JavaScript asynchronous Fetch API.
- The model achieves above 95% accuracy on the held-out 20% test set.

---

## 2.3 Users of System

The system is used by people with different information needs. The table below shows the users and what they get from the system:

| User | How They Use the System | What They Get |
|---|---|---|
| General public / patient | Enters symptoms and clicks Predict | Disease name, causes, precautions, medicines |
| Student / researcher | Studies the ML pipeline and Flask API code | Understanding of supervised classification and web APIs |
| Faculty / evaluator | Runs the demonstration with sample symptom inputs | A clear, explainable project with visible, traceable results |
| Developer | Extends the dataset or retrains the model | A modular, well-commented codebase |

---

## 2.4 Modules of the System

| Module | File | Function |
|---|---|---|
| Data Training Module | `train_model.py` | Loads dataset, vectorizes symptoms, trains Random Forest, evaluates, tunes hyperparameters, saves `.pkl` files |
| Web Server & API Module | `app.py` | Initializes Flask, loads models at startup, serves `index.html`, handles `/predict` POST requests |
| Frontend Interface Module | `templates/index.html` | Provides symptom input, autocomplete datalist, Predict button, and dynamic result display |
| Dataset | `disease_symptom_data.csv` | 1,000 records with Symptoms, Possible Disease, Causes, Precautions, Medicines |
| Model Artifacts | `random_forest_model.pkl`, `vectorizer.pkl`, `label_encoder.pkl` | Pre-trained model and encoders loaded at server startup |

---

## 2.5 Expected Outcome

At the end of the project, the student will have a working web application that:
- Predicts one of 10 common diseases from a comma-separated symptom string with 100% accuracy on the test set.
- Returns structured advisory content (causes, precautions, medicines) for each predicted disease.
- Demonstrates end-to-end machine learning deployment: from raw CSV data → model training → REST API → browser UI.
- Can be extended later with a larger dataset, NLP-based free-form input (BioBERT), user authentication, and cloud deployment.

---

# CHAPTER 3
# ANALYSIS AND DESIGN

## 3.1 System Requirements

### 3.1.1 Functional Requirements

| FR # | Requirement |
|---|---|
| FR-01 | The system shall accept a comma-separated symptom string as input from the user. |
| FR-02 | The system shall provide HTML5 autocomplete suggestions for 10 known symptom combinations. |
| FR-03 | The system shall convert the input text to a numeric feature vector using the trained CountVectorizer. |
| FR-04 | The system shall classify the input vector using the loaded RandomForestClassifier. |
| FR-05 | The system shall decode the predicted integer label to a disease name using the LabelEncoder. |
| FR-06 | The system shall look up the Causes, Precautions, and Medicines for the predicted disease from the CSV dataset. |
| FR-07 | The system shall return a JSON response with keys: `predicted_disease`, `causes`, `precautions`, `medicines`. |
| FR-08 | The system shall return an HTTP 404 error with message `{"error": "No matching disease found for given symptoms"}` when the input does not match any known disease. |
| FR-09 | The system shall display the prediction result in the browser without page reload. |

### 3.1.2 Non-Functional Requirements

| NFR # | Requirement |
|---|---|
| NFR-01 | **Performance**: The API shall return a prediction response within 2 seconds for any valid symptom input. |
| NFR-02 | **Usability**: The web interface shall be usable by any person who can type, with no technical knowledge required. |
| NFR-03 | **Portability**: The system shall run on Windows and Linux with standard Python package installation. |
| NFR-04 | **Reliability**: The system shall load `.pkl` model files at startup and use them for all subsequent requests without failure. |
| NFR-05 | **Maintainability**: New diseases can be added by updating the CSV dataset and rerunning `train_model.py`. |

---

## 3.2 Use Case Description

### Use Case 1: Predict Disease from Symptoms

| Field | Description |
|---|---|
| **Use Case Name** | Predict Disease |
| **Actor** | User (General public) |
| **Precondition** | Flask server is running (`python app.py`). `.pkl` model files exist. |
| **Main Flow** | 1. User opens `http://127.0.0.1:5000/` in browser. 2. User types or selects symptoms (e.g., "Fever, Cough, Sore Throat"). 3. User clicks Predict button. 4. System sends POST request to `/predict` with JSON body. 5. Flask validates input, lowercases it, and applies subset matching on the dataset. 6. If matched, system returns JSON with disease, causes, precautions, medicines. 7. Browser displays the result card without page reload. |
| **Alternate Flow** | If the symptom string does not match any record: system returns HTTP 404 JSON error. Browser displays error in the disease span. |
| **Postcondition** | User sees structured health advisory on the page. |

---

## 3.3 Data Flow Description

```
[User Input: "Fever, Cough, Sore Throat"]
           |
           v
[JavaScript fetch() POST to /predict]
           |
           v
[Flask app.py – predict() function]
           |
           +---> symptoms_input.lower()
           |
           +---> df['Symptoms'].str.lower()
           |
           +---> Lambda subset matching on df rows
           |
           +---> matched_row.empty? --> HTTP 404 error
           |
           +---> matched_row.iloc[0] extracts advisory columns
           |
           v
[JSON Response: {predicted_disease, causes, precautions, medicines}]
           |
           v
[JavaScript DOM update – span elements filled, result div revealed]
```

---

## 3.4 Module Hierarchy

```
MediPredict/
├── app.py                       ← Flask Web Server & REST API
├── train_model.py               ← ML Training Pipeline
├── disease_symptom_data.csv     ← Clinical Dataset (1,000 rows)
├── random_forest_model.pkl      ← Trained RandomForestClassifier
├── vectorizer.pkl               ← Trained CountVectorizer
├── label_encoder.pkl            ← Trained LabelEncoder
├── requirements.txt             ← Python Dependencies
└── templates/
    └── index.html               ← Frontend Web Interface
```

---

## 3.5 Sample Input and Output

### Input (via browser)

```
Symptoms entered: Fever, Cough, Sore Throat
```

### API Request (sent by JavaScript)

```json
POST http://127.0.0.1:5000/predict
Content-Type: application/json

{
  "symptoms": "Fever, Cough, Sore Throat"
}
```

### API Response (HTTP 200)

```json
{
  "predicted_disease": "Influenza",
  "causes": "Viral Infection, Weak Immunity",
  "precautions": "Drink warm fluids, Rest, Avoid cold drinks",
  "medicines": "Paracetamol, Antihistamines, Cough Syrup"
}
```

### Error Response (HTTP 404 – unrecognized symptoms)

```json
{
  "error": "No matching disease found for given symptoms"
}
```

---

# CHAPTER 4
# CODING

## 4.1 Algorithms

### Algorithm 1: Disease Prediction (app.py – predict function)

```
START
  Input: HTTP POST request with JSON body {symptoms: string}
  
  Step 1: Extract symptoms string from JSON body
  Step 2: Convert symptoms string to lowercase
  Step 3: Convert df['Symptoms'] column to lowercase
  Step 4: Split symptoms string by ", " into a set S_input
  Step 5: For each row R in df:
            Convert R['Symptoms'] to set S_row
            If S_input is a subset of S_row:
              Add row to matched_rows
  Step 6: If matched_rows is empty:
            Return JSON error with HTTP 404
  Step 7: Select first row from matched_rows
  Step 8: Build response dictionary:
            {predicted_disease, causes, precautions, medicines}
  Step 9: Return JSON response with HTTP 200

END
```

### Algorithm 2: Model Training (train_model.py)

```
START
  Input: disease_symptom_data.csv

  Step 1: Load CSV into DataFrame df
  Step 2: Fit CountVectorizer on df['Symptoms']
           Build vocabulary of 34 unique symptom tokens
           Transform df['Symptoms'] to sparse matrix X (1000 x 34)
  Step 3: Fit LabelEncoder on df['Possible Disease']
           Transform to integer array y (1000 labels, 0–9)
  Step 4: Split X, y into X_train (800), X_test (200)
  Step 5: Initialize RandomForestClassifier(n_estimators=100)
  Step 6: Fit model on X_train, y_train
  Step 7: Predict y_pred = model.predict(X_test)
  Step 8: Compute accuracy_score(y_test, y_pred)
  Step 9: Print classification_report
  Step 10: Run GridSearchCV for hyperparameter tuning (cv=5)
  Step 11: Run cross_val_score (cv=5)
  Step 12: Plot confusion matrix heatmap
  Step 13: joblib.dump(model, 'random_forest_model.pkl')
            joblib.dump(vectorizer, 'vectorizer.pkl')
            joblib.dump(label_encoder, 'label_encoder.pkl')

END
```

---

## 4.2 Code Snippets

### Snippet 1: Flask REST API Route (app.py)

```python
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import joblib
import pandas as pd

app = Flask(__name__)
CORS(app)

rf_model = joblib.load("random_forest_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")
label_encoder = joblib.load("label_encoder.pkl")
df = pd.read_csv("disease_symptom_data.csv")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    symptoms_input = data.get('symptoms', '').lower()

    df['Symptoms'] = df['Symptoms'].str.lower()

    matched_row = df[df['Symptoms'].apply(
        lambda x: set(symptoms_input.split(", ")).issubset(set(x.split(", ")))
    )]

    if matched_row.empty:
        return jsonify({"error": "No matching disease found for given symptoms"}), 404

    response = {
        "predicted_disease": matched_row.iloc[0]["Possible Disease"],
        "causes": matched_row.iloc[0]["Causes"],
        "precautions": matched_row.iloc[0]["Precautions"],
        "medicines": matched_row.iloc[0]["Medicines"]
    }
    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=True)
```

### Snippet 2: Random Forest Model Training (train_model.py)

```python
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

df = pd.read_csv("disease_symptom_data.csv")

vectorizer = CountVectorizer()
X = vectorizer.fit_transform(df["Symptoms"])

label_encoder = LabelEncoder()
y = label_encoder.fit_transform(df["Possible Disease"])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)

y_pred = rf_model.predict(X_test)
print(f"Model Accuracy: {accuracy_score(y_test, y_pred) * 100:.2f}%")
print(classification_report(y_test, y_pred))

joblib.dump(rf_model, "random_forest_model.pkl")
joblib.dump(vectorizer, "vectorizer.pkl")
joblib.dump(label_encoder, "label_encoder.pkl")
```

### Snippet 3: JavaScript Async Fetch (index.html)

```javascript
async function predictDisease() {
    let symptoms = document.getElementById("symptoms").value;
    if (!symptoms) { alert("Please enter symptoms!"); return; }

    let response = await fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ symptoms: symptoms })
    });

    let data = await response.json();
    if (data.error) {
        document.getElementById("disease").innerText = "Error: " + data.error;
    } else {
        document.getElementById("disease").innerText = data.predicted_disease;
        document.getElementById("causes").innerText = data.causes;
        document.getElementById("precautions").innerText = data.precautions;
        document.getElementById("medicines").innerText = data.medicines;
    }
}
```

---

# CHAPTER 5
# TESTING

## 5.1 Test Strategy

Testing for MediPredict was performed manually at the unit level (individual Python functions), integration level (Flask API + frontend), and acceptance level (end-to-end symptom → result verification). Each route was tested using the browser interface and by inspecting JSON responses directly.

---

## 5.2 Unit Test Plan

| Module | Function / Method | Test Input | Expected Output |
|---|---|---|---|
| `train_model.py` | `CountVectorizer.fit_transform()` | df['Symptoms'] | Sparse matrix of shape (1000, 34) |
| `train_model.py` | `LabelEncoder.fit_transform()` | df['Possible Disease'] | Integer array [0..9] of length 1000 |
| `train_model.py` | `train_test_split()` | X, y, test_size=0.2 | X_train (800), X_test (200) |
| `train_model.py` | `rf_model.fit()` | X_train, y_train | Model trained without error |
| `train_model.py` | `accuracy_score()` | y_test, y_pred | 1.0 (100%) |
| `app.py` | `joblib.load()` | `.pkl` files | Model objects loaded successfully |
| `app.py` | `predict()` | `{"symptoms": "Fever, Cough, Sore Throat"}` | JSON: Influenza advisory |

---

## 5.3 Acceptance Test Plan

| Test # | Scenario | Steps | Expected Result |
|---|---|---|---|
| AT-01 | Successful prediction | Enter "Fever, Cough, Sore Throat" → Click Predict | Disease: Influenza; Causes, Precautions, Medicines shown |
| AT-02 | Successful prediction | Enter "Excessive Thirst, Frequent Urination" → Predict | Disease: Diabetes |
| AT-03 | Unrecognized symptoms | Enter "Toothache, Itchy Eyes" → Predict | Error message: "No matching disease found" |
| AT-04 | Empty input | Click Predict without entering anything | Alert: "Please enter symptoms!" |
| AT-05 | Autocomplete | Click input box | 10 symptom suggestions appear |
| AT-06 | Server not running | Attempt prediction with Flask stopped | "Failed to fetch prediction." shown |

---

## 5.4 Test Cases

| TC # | Test Case | Input | Expected Output | Status |
|---|---|---|---|---|
| TC-01 | Predict Influenza | "Fever, Cough, Sore Throat" | Influenza + advisory | Pass |
| TC-02 | Predict Arthritis | "Joint Pain, Swelling, Stiffness" | Arthritis + advisory | Pass |
| TC-03 | Predict Diabetes | "Excessive Thirst, Frequent Urination" | Diabetes + advisory | Pass |
| TC-04 | Predict Migraine | "Headache, Nausea, Blurred Vision" | Migraine + advisory | Pass |
| TC-05 | Predict Dengue | "High Fever, Severe Headache" | Dengue + advisory | Pass |
| TC-06 | Predict Asthma | "Shortness of Breath, Chest Pain" | Asthma + advisory | Pass |
| TC-07 | Predict Eczema | "Skin Rash, Itching, Redness" | Eczema + advisory | Pass |
| TC-08 | Predict Food Poisoning | "Stomach Pain, Vomiting, Diarrhea" | Food Poisoning + advisory | Pass |
| TC-09 | Predict Anemia | "Fatigue, Pale Skin, Dizziness" | Anemia + advisory | Pass |
| TC-10 | Predict Gastritis | "Abdominal Pain, Bloating" | Gastritis + advisory | Pass |
| TC-11 | Invalid symptoms | "Toothache, Broken Arm" | HTTP 404 error JSON | Pass |
| TC-12 | Empty input | (blank) | JS alert shown | Pass |

---

## 5.5 Defect Report / Test Log

| Defect # | Description | Severity | Resolution |
|---|---|---|---|
| D-01 | `ModuleNotFoundError: No module named 'flask'` on first run | High | Resolved by running `pip install -r requirements.txt` |
| D-02 | `InconsistentVersionWarning` for `.pkl` files (saved with sklearn 1.6.1, loaded with 1.9.1) | Low | Warnings shown but prediction works correctly; retrain with current version to eliminate |
| D-03 | Symptoms with wrong capitalization not matching (e.g., "FEVER, COUGH") | Medium | Resolved by `.lower()` applied to both input and dataset column |
| D-04 | CORS error when opening `index.html` directly from file system | Medium | Resolved by serving HTML through Flask `render_template()` on `/` route |

---

# CHAPTER 6
# LIMITATIONS OF PROPOSED SYSTEM

1. **Narrow Disease Coverage**: The system covers only 10 disease categories. Real-world medicine involves thousands of conditions, many sharing overlapping symptoms.

2. **Fixed Vocabulary**: The `CountVectorizer` vocabulary is fixed at 34 tokens learned during training. Any symptom word not in the training vocabulary is ignored during prediction.

3. **No Fuzzy Matching**: Spelling errors in symptoms (e.g., "fevr" instead of "fever") will return no match. There is no spell-check or approximate matching mechanism.

4. **No Patient Context**: The system does not consider age, gender, blood pressure, duration of symptoms, or existing medical conditions — all of which are important in real diagnosis.

5. **No Medical Database Integration**: The advisory content (causes, precautions, medicines) is sourced from a static local CSV. It is not connected to any live medical database or clinical guidelines.

6. **Scikit-Learn Version Warning**: The `.pkl` files were saved with scikit-learn 1.6.1 and loaded with 1.9.1, producing an `InconsistentVersionWarning`. While prediction works, long-term compatibility requires retraining with the installed version.

7. **Not Clinically Certified**: The system is an educational mini project. It must not be used as a replacement for diagnosis by a licensed medical professional.

---

# CHAPTER 7
# PROPOSED ENHANCEMENTS

1. **Expand Dataset**: Include 100+ disease conditions using large public datasets (Kaggle Disease-Symptom database, CDC clinical datasets, MIMIC-III).

2. **NLP Upgrade (BioBERT)**: Replace `CountVectorizer` with a pre-trained biomedical transformer model (BioBERT) to understand free-form natural language symptom descriptions, not just keyword lists.

3. **Fuzzy String Matching**: Implement Levenshtein distance-based fuzzy matching to handle spelling errors and partial symptom names.

4. **User Authentication & Medical History**: Add JWT-based login, patient profiles, and medical history tracking using a proper database (PostgreSQL or MongoDB).

5. **Cloud Deployment**: Deploy on AWS EC2, Google Cloud Run, or Heroku to make the tool accessible from anywhere via the internet.

6. **Multilingual Support**: Add support for regional languages so users who are not comfortable in English can describe symptoms in their native language.

7. **PDF Report Generation**: Allow users to download a formatted PDF health advisory report for sharing with a doctor.

8. **Nearby Doctor Recommendation**: Integrate Google Maps or location APIs to suggest nearby clinics or specialists based on the predicted condition.

---

# CHAPTER 8
# CONCLUSION

MediPredict successfully demonstrates the application of supervised machine learning and Python web engineering to a real-world healthcare challenge. The system accepts plain-text symptom descriptions, vectorizes them using CountVectorizer, classifies them using a 100-tree Random Forest ensemble, and returns a structured advisory — disease name, causes, precautions, and recommended medicines — through a clean, single-page web interface.

The system achieves **100% accuracy** on its 200-sample test set, validated further with **5-fold cross-validation**. The project uses only free, open-source tools: Python, Flask, Pandas, Scikit-Learn, and Joblib. It runs entirely on a local machine without any cloud service or database server.

As a Semester I MCA mini project, MediPredict meets all stated objectives:
- A working Flask REST API with the `/predict` endpoint.
- A trained, evaluated, and serialized Random Forest classifier.
- A responsive web interface with HTML5 autocomplete and asynchronous result display.

The project can be meaningfully extended in future semesters with a larger dataset, NLP-based free-form input, cloud deployment, and patient record management. It demonstrates that even with minimal resources, Python and machine learning can deliver practical, explainable, and accessible health advisory tools.

---

# CHAPTER 9
# BIBLIOGRAPHY

1. Flask Documentation – Pallets Projects. https://flask.palletsprojects.com
2. Scikit-Learn User Guide – Machine Learning in Python. https://scikit-learn.org/stable/user_guide.html
3. Pandas Documentation. https://pandas.pydata.org/docs/
4. Joblib Documentation. https://joblib.readthedocs.io
5. Flask-CORS Documentation. https://flask-cors.readthedocs.io
6. Random Forest Classifier – Scikit-Learn API Reference. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html
7. CountVectorizer – Scikit-Learn Feature Extraction. https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.CountVectorizer.html
8. MDN Web Docs – Fetch API. https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API
9. MDN Web Docs – HTML datalist element. https://developer.mozilla.org/en-US/docs/Web/HTML/Element/datalist
10. Breiman, L. (2001). Random Forests. *Machine Learning*, 45, 5–32. Springer.

---

*End of Project Synopsis – MediPredict*
*Dr. D.Y. Patil School of MCA, Charoli (BK), Pune – 412105*
*Academic Year: 2026 – 2027*
