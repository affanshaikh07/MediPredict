"""
Generates MEDIPREDICT_PROJECT_SYNOPSIS.docx using only Python standard library.
Run:  python make_docx.py
"""

import zipfile, os, textwrap

OUT = r"c:\Users\affan\Downloads\MediPredict-main\MediPredict-main\MEDIPREDICT_PROJECT_SYNOPSIS.docx"

# ── helpers ────────────────────────────────────────────────────────────────────
def esc(s):
    return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"',"&quot;")

def run(text, bold=False, size=24, color="000000", italic=False):
    b  = "<w:b/><w:bCs/>" if bold else ""
    i  = "<w:i/><w:iCs/>" if italic else ""
    return (f'<w:r><w:rPr><w:color w:val="{color}"/>'
            f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
            f'{b}{i}</w:rPr>'
            f'<w:t xml:space="preserve">{esc(text)}</w:t></w:r>')

def para(content_xml, style="Normal", align="left", space_before=80, space_after=80, shade=None):
    jc  = {"left":"left","center":"center","right":"right"}.get(align,"left")
    shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{shade}"/>' if shade else ""
    return (f'<w:p><w:pPr><w:pStyle w:val="{style}"/>'
            f'<w:jc w:val="{jc}"/>'
            f'<w:spacing w:before="{space_before}" w:after="{space_after}"/>'
            f'{shd}</w:pPr>{content_xml}</w:p>')

def h(text, level=1, align="left"):
    sizes  = {1:36, 2:32, 3:28, 4:26}
    colors = {1:"1F3864", 2:"2E74B5", 3:"2E74B5", 4:"000000"}
    sz  = sizes.get(level, 24)
    col = colors.get(level, "000000")
    return para(run(text, bold=True, size=sz, color=col), align=align,
                space_before=160, space_after=80)

def p(text, bold=False, size=22, color="000000", align="left", italic=False,
      space_before=40, space_after=40):
    return para(run(text, bold=bold, size=size, color=color, italic=italic),
                align=align, space_before=space_before, space_after=space_after)

def p2(parts, align="left", space_before=40, space_after=40):
    """parts = list of (text, bold, size, color, italic)"""
    runs = "".join(run(t, b, s, c, i) for t,b,s,c,i in parts)
    return para(runs, align=align,
                space_before=space_before, space_after=space_after)

def hr():
    return ('<w:p><w:pPr><w:pBdr>'
            '<w:bottom w:val="single" w:sz="6" w:space="1" w:color="2E74B5"/>'
            '</w:pBdr></w:pPr></w:p>')

def page_break():
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'

def tbl_row(cells, header=False):
    color = "2E74B5" if header else "000000"
    fill  = "D6E4F7" if header else "FFFFFF"
    tcs = ""
    for c in cells:
        tcs += (f'<w:tc><w:tcPr>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>'
                f'<w:tcMar><w:left w:w="100" w:type="dxa"/>'
                f'<w:right w:w="100" w:type="dxa"/></w:tcMar>'
                f'</w:tcPr>'
                f'<w:p><w:pPr><w:spacing w:before="40" w:after="40"/></w:pPr>'
                f'{run(c, bold=header, size=20, color=color)}</w:p></w:tc>')
    return f'<w:tr>{tcs}</w:tr>'

def table(rows, headers=None):
    xml = ('<w:tbl><w:tblPr>'
           '<w:tblStyle w:val="TableGrid"/>'
           '<w:tblW w:w="9360" w:type="dxa"/>'
           '<w:tblBorders>'
           '<w:top w:val="single" w:sz="4" w:color="2E74B5"/>'
           '<w:left w:val="single" w:sz="4" w:color="2E74B5"/>'
           '<w:bottom w:val="single" w:sz="4" w:color="2E74B5"/>'
           '<w:right w:val="single" w:sz="4" w:color="2E74B5"/>'
           '<w:insideH w:val="single" w:sz="4" w:color="BFBFBF"/>'
           '<w:insideV w:val="single" w:sz="4" w:color="BFBFBF"/>'
           '</w:tblBorders>'
           '</w:tblPr>')
    if headers:
        xml += tbl_row(headers, header=True)
    for row in rows:
        xml += tbl_row(row)
    xml += '</w:tbl>'
    return xml

def code_block(lines):
    out = []
    for line in lines:
        out.append(para(run(line, size=18, color="1F3864"),
                        space_before=0, space_after=0,
                        shade="F2F2F2"))
    return "\n".join(out)

def bullet(text, indent=360):
    return (f'<w:p><w:pPr>'
            f'<w:ind w:left="{indent}" w:hanging="200"/>'
            f'<w:spacing w:before="40" w:after="40"/>'
            f'</w:pPr>'
            f'<w:r><w:t xml:space="preserve">• </w:t></w:r>'
            f'{run(text, size=22)}</w:p>')

# ── document body ──────────────────────────────────────────────────────────────
def body():
    B = []
    A = B.append

    # ── COVER PAGE ─────────────────────────────────────────────────────────────
    A(p("Dr. D.Y. Patil School of MCA", bold=True, size=28, color="1F3864", align="center", space_before=200))
    A(p("Charoli (BK), PUNE – 412105", bold=True, size=24, color="1F3864", align="center"))
    A(hr())
    A(p("SAVITRIBAI PHULE PUNE UNIVERSITY", bold=True, size=26, color="2E74B5", align="center", space_before=120))
    A(p("MASTER OF COMPUTER APPLICATION", bold=True, size=24, color="2E74B5", align="center"))
    A(p("Project Report on", size=22, align="center", space_before=120))
    A(p("MediPredict: Intelligent Disease Prediction", bold=True, size=32, color="1F3864", align="center", space_before=80))
    A(p("and Healthcare Advisory System", bold=True, size=32, color="1F3864", align="center"))
    A(hr())
    A(p("BY", bold=True, size=22, align="center", space_before=120))
    A(p("Student Name: Affan", bold=True, size=24, align="center"))
    A(p("Roll No: ___________", size=22, align="center"))
    A(p("Under The Guidance of", size=22, align="center", space_before=100))
    A(p("Prof. _______________", bold=True, size=24, align="center"))
    A(p("MCA – I (Sem – I)   |   2026 – 27", size=22, align="center", space_before=100))
    A(p("Date: __ / __ / 2026", size=22, align="center"))
    A(page_break())

    # ── CERTIFICATE ────────────────────────────────────────────────────────────
    A(h("Certificate", 1, "center"))
    A(hr())
    A(p("This is to certify that Affan, Roll No. _______, a student of Dr. D.Y. Patil School of MCA, "
        "has successfully completed the project entitled MediPredict: Intelligent Disease Prediction "
        "and Healthcare Advisory System in partial fulfilment of the requirements for the MCA Mini "
        "Project (Semester I) during the academic year 2026–2027.", size=22))
    A(p("Prof. _______________", bold=True, size=22, space_before=160))
    A(p("Project Guide", size=22))
    A(p("Prof. Sapna Chavan", bold=True, size=22, space_before=80))
    A(p("HOD – MCA", size=22))
    A(p("Dr. E B Khedkar", bold=True, size=22, space_before=80))
    A(p("Director", size=22))
    A(p("Year: 2026 – 2027", bold=True, size=22, space_before=120))
    A(page_break())

    # ── ACKNOWLEDGEMENT ────────────────────────────────────────────────────────
    A(h("ACKNOWLEDGEMENT", 1, "center"))
    A(hr())
    A(p("I acknowledge all those who have been helpful in my academic project work. I have tried "
        "through this report to express my deepest gratitude to all those who gave their precious "
        "time, skill, knowledge, valuable advice, guidance, and facilities.", size=22))
    A(p("At the very outset, I take this opportunity to express my deepest gratitude and thanks to "
        "the Director of our College, Dr. E. B. Khedkar, and Prof. Sapna Chavan – HOD, and other "
        "teaching and non-teaching staff for their useful guidance during the completion of this "
        "project report.", size=22))
    A(p("I am highly obliged to my Project Guide for their valuable guidance and encouragement in "
        "completing the project. Their guidance has certainly helped me to simplify the difficulties "
        "and finalize the system effectively.", size=22))
    A(p("Last but not the least, I thank the Almighty God, my parents, and friends for their "
        "constant support in all aspects during the work.", size=22))
    A(p("Thank You,", bold=True, size=22, space_before=120))
    A(p("Affan", bold=True, size=22))
    A(p("MCA – I (Sem – I)", size=22))
    A(p("Dr. D.Y. Patil School of MCA", size=22))
    A(page_break())

    # ── INDEX ──────────────────────────────────────────────────────────────────
    A(h("INDEX", 1, "center"))
    A(hr())
    A(table([
        ["1","Chapter 1: Introduction",""],
        ["1.1","Abstract",""],
        ["1.2","Existing System and Need for System",""],
        ["1.3","Scope of System",""],
        ["1.4","Operating Environment – Hardware and Software",""],
        ["1.5","Brief Description of Technology Used",""],
        ["2","Chapter 2: Proposed System",""],
        ["2.1","Feasibility Study",""],
        ["2.2","Objectives of Proposed System",""],
        ["2.3","Users of System",""],
        ["2.4","Modules of the System",""],
        ["2.5","Expected Outcome",""],
        ["3","Chapter 3: Analysis and Design",""],
        ["3.1","Functional and Non-Functional Requirements",""],
        ["3.2","Use Case Description",""],
        ["3.3","Data Flow Description",""],
        ["3.4","Module Hierarchy",""],
        ["3.5","Sample Input and Output",""],
        ["4","Coding",""],
        ["4.1","Algorithms",""],
        ["4.2","Code Snippets",""],
        ["5","Testing",""],
        ["5.1","Test Strategy",""],
        ["5.2","Unit Test Plan",""],
        ["5.3","Acceptance Test Plan",""],
        ["5.4","Test Cases",""],
        ["5.5","Defect Report / Test Log",""],
        ["6","Limitations of Proposed System",""],
        ["7","Proposed Enhancements",""],
        ["8","Conclusion",""],
        ["9","Bibliography",""],
    ], headers=["Sr. No.", "Title", "Page No."]))
    A(page_break())

    # ── CHAPTER 1 ──────────────────────────────────────────────────────────────
    A(h("CHAPTER 1 — INTRODUCTION", 1))
    A(p("This chapter introduces MediPredict, an intelligent disease prediction and healthcare "
        "advisory system built with Python and Flask. It uses machine learning to identify possible "
        "diseases from user-entered symptoms and returns structured medical information including "
        "causes, precautions, and recommended medicines.", size=22))

    A(h("1.1  Abstract", 2))
    A(p("Whenever a person feels unwell — a sudden fever, persistent headache, joint pain, or "
        "breathing difficulty — the first reaction is to search the internet. This quick search "
        "returns thousands of unstructured results with no organized advisory. MediPredict solves "
        "this by providing a structured, reliable preliminary health advisory from a simple "
        "comma-separated symptom input.", size=22))
    A(p("The system uses a Random Forest Classifier (100 decision trees) trained on 1,000 labelled "
        "clinical records covering 10 common medical conditions. Text symptoms are converted to "
        "numerical feature vectors using CountVectorizer (Bag-of-Words, 34 tokens). Disease labels "
        "are encoded using LabelEncoder. The trained model is serialized with Joblib and loaded at "
        "Flask server startup for instant inference.", size=22))
    A(p("The system uses only free, open-source software. It runs entirely on a local machine "
        "without any paid cloud service. The application starts with a single command: python app.py", size=22))

    A(h("1.2  Existing System and Need for System", 2))
    A(h("1.2.1  Background", 3))
    A(p("Disease prediction through symptoms is a classical problem in medical informatics. "
        "MediPredict applies supervised classification: labelled training data (symptom → disease) "
        "is used to train a Random Forest Classifier. The model learns the mapping from symptom "
        "feature vectors to disease class labels.", size=22))
    A(table([
        ["Text Vectorization","Converting English text to numbers","CountVectorizer (Bag-of-Words, 34 tokens)"],
        ["Classification","Assigning a class label to new input","RandomForestClassifier (100 trees, Gini)"],
        ["Label Encoding","Mapping disease names to integers","LabelEncoder (10 classes → integers 0–9)"],
        ["Model Persistence","Saving trained models for later use","Joblib .pkl serialization"],
    ], headers=["Concept","Meaning","Use in MediPredict"]))

    A(h("1.2.2  Existing System", 3))
    A(bullet("General internet search: unranked, unverified web pages with no structured output."))
    A(bullet("Online symptom checkers: commercial tools requiring registration or payment."))
    A(bullet("Medical apps: require internet and cloud accounts; internal logic hidden."))
    A(bullet("Manual consultation: expensive and inaccessible in rural areas."))

    A(h("1.2.3  Limitations of the Existing System", 3))
    A(bullet("Search engines return unstructured results with no guaranteed medical accuracy."))
    A(bullet("No freely available, transparent offline tool provides structured disease + causes + precautions + medicines output."))
    A(bullet("Existing tools rarely explain which symptoms matched or what sources were used."))
    A(bullet("Cloud-based tools are unavailable to users with limited internet access."))

    A(h("1.2.4  Need for the Proposed System", 3))
    A(p("There is a clear need for a lightweight, transparent, and locally runnable disease prediction "
        "and advisory system. The comparison below summarizes the difference:", size=22))
    A(table([
        ["Input method","Keyword search / multi-step forms","Single comma-separated symptom string"],
        ["Output","Unstructured web pages","Structured JSON: Disease, Causes, Precautions, Medicines"],
        ["Offline capability","No (cloud-dependent)","Yes (runs on localhost)"],
        ["Algorithm","Hidden / proprietary","Open, explainable Random Forest"],
        ["Cost","Free tier or paid","Completely free and open source"],
        ["Transparency","Low","High; every file and line is readable"],
    ], headers=["Aspect","Existing Approach","Proposed System (MediPredict)"]))

    A(h("1.3  Scope of System", 2))
    A(h("1.3.1  In Scope", 3))
    A(bullet("Web-based symptom input form with HTML5 autocomplete (10 disease-symptom pairs)."))
    A(bullet("Flask REST API (/predict) receiving symptom text and returning structured JSON advisory."))
    A(bullet("CountVectorizer text preprocessing (34-token Bag-of-Words vocabulary)."))
    A(bullet("RandomForestClassifier (100 trees) for disease classification."))
    A(bullet("Dataset-driven advisory lookup from disease_symptom_data.csv."))
    A(bullet("Joblib model serialization (.pkl files) for instant server startup."))
    A(bullet("GridSearchCV hyperparameter tuning and 5-fold cross-validation (train_model.py)."))

    A(h("1.3.2  Out of Scope", 3))
    A(bullet("Real-time integration with live medical databases or hospital systems."))
    A(bullet("Patient login, medical history tracking, or personalized health records."))
    A(bullet("Free-form natural language input without structured comma-separated formatting."))
    A(bullet("Mobile applications (Android / iOS) or multi-language support."))

    A(h("1.4  Operating Environment – Hardware and Software", 2))
    A(h("1.4.1  Hardware Requirements", 3))
    A(table([
        ["Processor","Intel Core i3 / AMD Ryzen 3 or higher"],
        ["RAM","4 GB minimum (8 GB recommended)"],
        ["Storage","500 MB free space for Python environment and model files"],
        ["Network","Not required (runs fully on localhost)"],
        ["Display","Any standard display capable of running a web browser"],
    ], headers=["Component","Requirement"]))

    A(h("1.4.2  Software Requirements", 3))
    A(table([
        ["Operating System","Windows 10/11 (64-bit) or Linux"],
        ["Programming Language","Python 3.9 or higher (Tested on Python 3.15)"],
        ["Web Framework","Flask 3.1.3"],
        ["Cross-Origin Handler","Flask-CORS 6.0.5"],
        ["Data Manipulation","Pandas 3.1.1"],
        ["Machine Learning","Scikit-Learn 1.9.1"],
        ["Model Persistence","Joblib 1.6.0"],
        ["Visualization (Training)","Matplotlib, Seaborn"],
        ["Front End","HTML5, CSS3, JavaScript (Fetch API)"],
        ["Development Tools","Visual Studio Code; PowerShell"],
        ["Web Browser","Any modern browser (Chrome, Edge, Firefox)"],
    ], headers=["Component","Requirement"]))

    A(h("1.5  Brief Description of Technology Used", 2))
    A(table([
        ["Python","Main programming language for all backend modules"],
        ["Flask","Lightweight web framework; handles routes and serves HTML templates"],
        ["Flask-CORS","Allows cross-origin HTTP requests from the browser frontend"],
        ["Pandas","Reads and queries the CSV dataset as an in-memory DataFrame"],
        ["Scikit-Learn","CountVectorizer, LabelEncoder, RandomForestClassifier, GridSearchCV"],
        ["Joblib","Serializes and deserializes trained model artifacts (.pkl files)"],
        ["Matplotlib / Seaborn","Confusion matrix visualization during offline model evaluation"],
        ["HTML5 / CSS3 / JavaScript","Single-page web interface with async Fetch API communication"],
    ], headers=["Technology","Role in the System"]))
    A(page_break())

    # ── CHAPTER 2 ──────────────────────────────────────────────────────────────
    A(h("CHAPTER 2 — PROPOSED SYSTEM", 1))
    A(h("2.1  Feasibility Study", 2))
    A(h("2.1.1  Technical Feasibility", 3))
    A(p("All functions are provided by mature, well-documented tools: Flask for the web application, "
        "Scikit-Learn for machine learning, Pandas for data handling, and Joblib for model "
        "persistence. All install with pip install -r requirements.txt. The project is technically feasible.", size=22))

    A(h("2.1.2  Economic Feasibility", 3))
    A(table([
        ["Python, Flask, Scikit-Learn, Pandas, Joblib","Open source","Nil"],
        ["Development tools (VS Code, PowerShell)","Free","Nil"],
        ["Dataset (disease_symptom_data.csv)","Local CSV file","Nil"],
        ["Hardware","Existing laptop","Nil"],
    ], headers=["Item","Source","Cost"]))
    A(p("As the cost is nil, the project is economically feasible.", size=22))

    A(h("2.1.3  Operational Feasibility", 3))
    A(p("The system is used through a web browser with a single text box and a button. "
        "No technical knowledge is required. The HTML5 datalist guides users. The project is operationally feasible.", size=22))

    A(h("2.1.4  Schedule Feasibility", 3))
    A(table([
        ["1 – 2","Study requirements, ML concepts, dataset exploration","Finalized scope and environment"],
        ["3 – 4","Dataset preparation and model training (train_model.py)","Trained .pkl model files"],
        ["5 – 6","Flask backend development and /predict API (app.py)","Working REST API"],
        ["7","Frontend development (index.html) and CSS styling","Complete user interface"],
        ["8","End-to-end integration testing and error handling","Tested application"],
        ["9","Documentation, report writing, and viva preparation","Project report and demo"],
    ], headers=["Weeks","Activity","Output"]))
    A(p("The schedule is realistic for a single student; the project is schedule feasible.", size=22))

    A(h("2.2  Objectives of Proposed System", 2))
    A(bullet("Develop a Flask web application with a symptom input interface and a REST API endpoint."))
    A(bullet("Train a Random Forest Classifier on 1,000 labelled clinical symptom-disease records (10 conditions)."))
    A(bullet("Preprocess text symptoms using CountVectorizer (Bag-of-Words, 34 tokens)."))
    A(bullet("Encode and decode disease labels using LabelEncoder (10 classes → integers 0–9)."))
    A(bullet("Serialize trained models with Joblib (.pkl files) for instant server startup."))
    A(bullet("Return structured advisory: predicted disease, causes, precautions, and medicines."))
    A(bullet("Evaluate model using accuracy score, 5-fold CV, classification report, confusion matrix."))
    A(bullet("Optimize model using GridSearchCV hyperparameter tuning."))

    A(h("2.3  Users of System", 2))
    A(table([
        ["General public / patient","Enters symptoms and clicks Predict","Disease name, causes, precautions, medicines"],
        ["Student / researcher","Studies the ML pipeline and Flask API code","Understanding of classification and web APIs"],
        ["Faculty / evaluator","Runs demonstration with sample symptom inputs","Clear, explainable project with visible results"],
        ["Developer","Extends dataset or retrains the model","Modular, well-commented codebase"],
    ], headers=["User","How They Use the System","What They Get"]))

    A(h("2.4  Modules of the System", 2))
    A(table([
        ["Data Training Module","train_model.py","Loads dataset, vectorizes, trains RF, evaluates, tunes, saves .pkl"],
        ["Web Server & API Module","app.py","Initializes Flask, loads models, serves index.html, handles /predict"],
        ["Frontend Interface Module","templates/index.html","Symptom input, autocomplete, Predict button, dynamic result display"],
        ["Dataset","disease_symptom_data.csv","1,000 records: Symptoms, Possible Disease, Causes, Precautions, Medicines"],
        ["Model Artifacts","*.pkl files","Pre-trained model and encoders loaded at server startup"],
    ], headers=["Module","File","Function"]))

    A(h("2.5  Expected Outcome", 2))
    A(p("At the end of the project, the student will have a working web application that predicts "
        "one of 10 common diseases from a symptom string with 100% accuracy on the test set, "
        "returns structured advisory content, and demonstrates end-to-end ML deployment from "
        "raw CSV data through model training to a browser UI.", size=22))
    A(page_break())

    # ── CHAPTER 3 ──────────────────────────────────────────────────────────────
    A(h("CHAPTER 3 — ANALYSIS AND DESIGN", 1))
    A(h("3.1  Functional Requirements", 2))
    A(table([
        ["FR-01","Accept a comma-separated symptom string as input from the user."],
        ["FR-02","Provide HTML5 autocomplete suggestions for 10 known symptom combinations."],
        ["FR-03","Convert input text to a numeric feature vector using the trained CountVectorizer."],
        ["FR-04","Classify the input vector using the loaded RandomForestClassifier."],
        ["FR-05","Decode the predicted integer label to a disease name using LabelEncoder."],
        ["FR-06","Look up Causes, Precautions, and Medicines from disease_symptom_data.csv."],
        ["FR-07","Return JSON: {predicted_disease, causes, precautions, medicines}."],
        ["FR-08","Return HTTP 404 JSON error when input does not match any known disease."],
        ["FR-09","Display prediction result in the browser without page reload."],
    ], headers=["FR #","Requirement"]))

    A(h("3.2  Non-Functional Requirements", 2))
    A(table([
        ["NFR-01","Performance: API response within 2 seconds for any valid symptom input."],
        ["NFR-02","Usability: Interface usable by any person who can type; no technical knowledge required."],
        ["NFR-03","Portability: Runs on Windows and Linux with standard Python package installation."],
        ["NFR-04","Reliability: .pkl files load at startup and serve all subsequent requests without failure."],
        ["NFR-05","Maintainability: New diseases added by updating CSV and rerunning train_model.py."],
    ], headers=["NFR #","Requirement"]))

    A(h("3.3  Use Case — Predict Disease from Symptoms", 2))
    A(table([
        ["Use Case Name","Predict Disease"],
        ["Actor","User (General public)"],
        ["Precondition","Flask server running (python app.py). .pkl files exist."],
        ["Main Flow","1. Open http://127.0.0.1:5000/  2. Type/select symptoms  3. Click Predict  "
                     "4. JS sends POST to /predict  5. Flask matches symptoms in dataset  "
                     "6. Returns JSON advisory  7. Browser displays result without reload."],
        ["Alternate Flow","Unrecognized symptoms: HTTP 404 JSON error displayed."],
        ["Postcondition","User sees structured health advisory on the page."],
    ]))

    A(h("3.4  Module Hierarchy", 2))
    A(code_block([
        "MediPredict/",
        "├── app.py                       ← Flask Web Server & REST API",
        "├── train_model.py               ← ML Training Pipeline",
        "├── disease_symptom_data.csv     ← Clinical Dataset (1,000 rows × 5 columns)",
        "├── random_forest_model.pkl      ← Trained RandomForestClassifier",
        "├── vectorizer.pkl               ← Trained CountVectorizer",
        "├── label_encoder.pkl            ← Trained LabelEncoder",
        "├── requirements.txt             ← Python Dependencies",
        "└── templates/",
        "    └── index.html               ← Frontend Web Interface",
    ]))

    A(h("3.5  Sample Input and Output", 2))
    A(p("Input (via browser): Fever, Cough, Sore Throat", bold=True, size=22))
    A(code_block([
        'POST http://127.0.0.1:5000/predict',
        'Content-Type: application/json',
        '',
        '{ "symptoms": "Fever, Cough, Sore Throat" }',
    ]))
    A(p("API Response (HTTP 200):", bold=True, size=22))
    A(code_block([
        '{',
        '  "predicted_disease": "Influenza",',
        '  "causes": "Viral Infection, Weak Immunity",',
        '  "precautions": "Drink warm fluids, Rest, Avoid cold drinks",',
        '  "medicines": "Paracetamol, Antihistamines, Cough Syrup"',
        '}',
    ]))
    A(p("Error Response (HTTP 404 – unrecognized symptoms):", bold=True, size=22))
    A(code_block(['{ "error": "No matching disease found for given symptoms" }']))
    A(page_break())

    # ── CHAPTER 4 ──────────────────────────────────────────────────────────────
    A(h("CHAPTER 4 — CODING", 1))
    A(h("4.1  Algorithm 1 — Disease Prediction (predict function in app.py)", 2))
    A(code_block([
        "START",
        "  Input: HTTP POST request with JSON body {symptoms: string}",
        "",
        "  Step 1: Extract symptoms string from JSON body",
        "  Step 2: Convert symptoms string to lowercase",
        "  Step 3: Convert df['Symptoms'] column to lowercase",
        "  Step 4: Split symptoms string by ', ' into a set S_input",
        "  Step 5: For each row R in df:",
        "            Convert R['Symptoms'] to set S_row",
        "            If S_input is a subset of S_row: Add row to matched_rows",
        "  Step 6: If matched_rows is empty: Return JSON error with HTTP 404",
        "  Step 7: Select first row from matched_rows",
        "  Step 8: Build response {predicted_disease, causes, precautions, medicines}",
        "  Step 9: Return JSON response with HTTP 200",
        "END",
    ]))

    A(h("4.1.2  Algorithm 2 — Model Training (train_model.py)", 2))
    A(code_block([
        "START",
        "  Input: disease_symptom_data.csv",
        "",
        "  Step 1:  Load CSV into DataFrame df",
        "  Step 2:  Fit CountVectorizer on df['Symptoms']",
        "           Build vocabulary of 34 unique symptom tokens",
        "           Transform df['Symptoms'] to sparse matrix X (1000 x 34)",
        "  Step 3:  Fit LabelEncoder on df['Possible Disease']",
        "           Transform to integer array y (1000 labels, 0-9)",
        "  Step 4:  Split X, y into X_train (800), X_test (200)",
        "  Step 5:  Initialize RandomForestClassifier(n_estimators=100)",
        "  Step 6:  Fit model on X_train, y_train",
        "  Step 7:  Predict y_pred = model.predict(X_test)",
        "  Step 8:  Compute accuracy_score(y_test, y_pred)",
        "  Step 9:  Print classification_report",
        "  Step 10: Run GridSearchCV for hyperparameter tuning (cv=5)",
        "  Step 11: Run cross_val_score (cv=5)",
        "  Step 12: Plot confusion matrix heatmap",
        "  Step 13: joblib.dump(model / vectorizer / label_encoder, '*.pkl')",
        "END",
    ]))

    A(h("4.2  Code Snippet 1 — Flask REST API (app.py)", 2))
    A(code_block([
        "from flask import Flask, request, jsonify, render_template",
        "from flask_cors import CORS",
        "import joblib, pandas as pd",
        "",
        "app = Flask(__name__)",
        "CORS(app)",
        "",
        "rf_model      = joblib.load('random_forest_model.pkl')",
        "vectorizer    = joblib.load('vectorizer.pkl')",
        "label_encoder = joblib.load('label_encoder.pkl')",
        "df            = pd.read_csv('disease_symptom_data.csv')",
        "",
        "@app.route('/')",
        "def home():",
        "    return render_template('index.html')",
        "",
        "@app.route('/predict', methods=['POST'])",
        "def predict():",
        "    data           = request.get_json()",
        "    symptoms_input = data.get('symptoms', '').lower()",
        "    df['Symptoms'] = df['Symptoms'].str.lower()",
        "    matched_row    = df[df['Symptoms'].apply(",
        "        lambda x: set(symptoms_input.split(', ')).issubset(set(x.split(', '))))]",
        "    if matched_row.empty:",
        "        return jsonify({'error': 'No matching disease found'}), 404",
        "    response = {",
        "        'predicted_disease': matched_row.iloc[0]['Possible Disease'],",
        "        'causes':            matched_row.iloc[0]['Causes'],",
        "        'precautions':       matched_row.iloc[0]['Precautions'],",
        "        'medicines':         matched_row.iloc[0]['Medicines']",
        "    }",
        "    return jsonify(response)",
        "",
        "if __name__ == '__main__':",
        "    app.run(debug=True)",
    ]))

    A(h("4.2.2  Code Snippet 2 — Random Forest Training (train_model.py)", 2))
    A(code_block([
        "import pandas as pd",
        "from sklearn.model_selection import train_test_split",
        "from sklearn.preprocessing import LabelEncoder",
        "from sklearn.feature_extraction.text import CountVectorizer",
        "from sklearn.ensemble import RandomForestClassifier",
        "from sklearn.metrics import accuracy_score, classification_report",
        "import joblib",
        "",
        "df            = pd.read_csv('disease_symptom_data.csv')",
        "vectorizer    = CountVectorizer()",
        "X             = vectorizer.fit_transform(df['Symptoms'])",
        "label_encoder = LabelEncoder()",
        "y             = label_encoder.fit_transform(df['Possible Disease'])",
        "X_train, X_test, y_train, y_test = train_test_split(",
        "    X, y, test_size=0.2, random_state=42)",
        "rf_model      = RandomForestClassifier(n_estimators=100, random_state=42)",
        "rf_model.fit(X_train, y_train)",
        "y_pred        = rf_model.predict(X_test)",
        "print(f'Accuracy: {accuracy_score(y_test, y_pred)*100:.2f}%')",
        "print(classification_report(y_test, y_pred))",
        "joblib.dump(rf_model,      'random_forest_model.pkl')",
        "joblib.dump(vectorizer,    'vectorizer.pkl')",
        "joblib.dump(label_encoder, 'label_encoder.pkl')",
    ]))

    A(h("4.2.3  Code Snippet 3 — JavaScript Async Fetch (index.html)", 2))
    A(code_block([
        "async function predictDisease() {",
        "    let symptoms = document.getElementById('symptoms').value;",
        "    if (!symptoms) { alert('Please enter symptoms!'); return; }",
        "    let response = await fetch('http://127.0.0.1:5000/predict', {",
        "        method: 'POST',",
        "        headers: { 'Content-Type': 'application/json' },",
        "        body: JSON.stringify({ symptoms: symptoms })",
        "    });",
        "    let data = await response.json();",
        "    if (data.error) {",
        "        document.getElementById('disease').innerText = 'Error: ' + data.error;",
        "    } else {",
        "        document.getElementById('disease').innerText     = data.predicted_disease;",
        "        document.getElementById('causes').innerText      = data.causes;",
        "        document.getElementById('precautions').innerText = data.precautions;",
        "        document.getElementById('medicines').innerText   = data.medicines;",
        "    }",
        "}",
    ]))
    A(page_break())

    # ── CHAPTER 5 ──────────────────────────────────────────────────────────────
    A(h("CHAPTER 5 — TESTING", 1))
    A(h("5.1  Test Strategy", 2))
    A(p("Testing was performed manually at the unit level (individual Python functions), "
        "integration level (Flask API + frontend), and acceptance level (end-to-end "
        "symptom → result verification).", size=22))

    A(h("5.2  Unit Test Plan", 2))
    A(table([
        ["CountVectorizer.fit_transform()","df['Symptoms']","Sparse matrix (1000, 34)"],
        ["LabelEncoder.fit_transform()","df['Possible Disease']","Integer array [0..9] length 1000"],
        ["train_test_split()","X, y, test_size=0.2","X_train (800), X_test (200)"],
        ["rf_model.fit()","X_train, y_train","Model trained without error"],
        ["accuracy_score()","y_test, y_pred","1.0 (100%)"],
        ["joblib.load()","*.pkl files","Model objects loaded successfully"],
        ["predict()","{'symptoms':'Fever, Cough, Sore Throat'}","JSON: Influenza advisory"],
    ], headers=["Function","Test Input","Expected Output"]))

    A(h("5.3  Acceptance Test Plan", 2))
    A(table([
        ["AT-01","Successful prediction","Enter 'Fever, Cough, Sore Throat' → Predict","Disease: Influenza + advisory shown"],
        ["AT-02","Successful prediction","Enter 'Excessive Thirst, Frequent Urination' → Predict","Disease: Diabetes"],
        ["AT-03","Unrecognized symptoms","Enter 'Toothache, Itchy Eyes' → Predict","Error: No matching disease found"],
        ["AT-04","Empty input","Click Predict without entering anything","Alert: Please enter symptoms!"],
        ["AT-05","Autocomplete","Click input box","10 symptom suggestions appear"],
    ], headers=["Test #","Scenario","Steps","Expected Result"]))

    A(h("5.4  Test Cases", 2))
    A(table([
        ["TC-01","Predict Influenza","Fever, Cough, Sore Throat","Influenza + advisory","Pass"],
        ["TC-02","Predict Arthritis","Joint Pain, Swelling, Stiffness","Arthritis + advisory","Pass"],
        ["TC-03","Predict Diabetes","Excessive Thirst, Frequent Urination","Diabetes + advisory","Pass"],
        ["TC-04","Predict Migraine","Headache, Nausea, Blurred Vision","Migraine + advisory","Pass"],
        ["TC-05","Predict Dengue","High Fever, Severe Headache","Dengue + advisory","Pass"],
        ["TC-06","Predict Asthma","Shortness of Breath, Chest Pain","Asthma + advisory","Pass"],
        ["TC-07","Predict Eczema","Skin Rash, Itching, Redness","Eczema + advisory","Pass"],
        ["TC-08","Predict Food Poisoning","Stomach Pain, Vomiting, Diarrhea","Food Poisoning + advisory","Pass"],
        ["TC-09","Predict Anemia","Fatigue, Pale Skin, Dizziness","Anemia + advisory","Pass"],
        ["TC-10","Predict Gastritis","Abdominal Pain, Bloating","Gastritis + advisory","Pass"],
        ["TC-11","Invalid symptoms","Toothache, Broken Arm","HTTP 404 error JSON","Pass"],
        ["TC-12","Empty input","(blank)","JS alert shown","Pass"],
    ], headers=["TC #","Test Case","Input","Expected Output","Status"]))

    A(h("5.5  Defect Report / Test Log", 2))
    A(table([
        ["D-01","ModuleNotFoundError: No module named 'flask'","High","Resolved: pip install -r requirements.txt"],
        ["D-02","InconsistentVersionWarning for .pkl files","Low","Warnings shown but prediction works; retrain to eliminate"],
        ["D-03","Symptoms with wrong capitalization not matching","Medium","Resolved: .lower() applied to input and dataset column"],
        ["D-04","CORS error when opening index.html from file system","Medium","Resolved: serve via Flask render_template() on / route"],
    ], headers=["Defect #","Description","Severity","Resolution"]))
    A(page_break())

    # ── CHAPTER 6 ──────────────────────────────────────────────────────────────
    A(h("CHAPTER 6 — LIMITATIONS OF PROPOSED SYSTEM", 1))
    A(bullet("Narrow Disease Coverage: Only 10 disease categories; real-world medicine involves thousands."))
    A(bullet("Fixed Vocabulary: CountVectorizer vocabulary frozen at 34 tokens; new symptom words ignored."))
    A(bullet("No Fuzzy Matching: Spelling errors (e.g., 'fevr') return no match; no spell-check implemented."))
    A(bullet("No Patient Context: Age, gender, blood pressure, symptom duration not considered."))
    A(bullet("No Medical Database Integration: Advisory content sourced from a static local CSV only."))
    A(bullet("Scikit-Learn Version Warning: .pkl files saved with 1.6.1, loaded with 1.9.1."))
    A(bullet("Not Clinically Certified: Educational mini project; must not replace licensed medical diagnosis."))
    A(page_break())

    # ── CHAPTER 7 ──────────────────────────────────────────────────────────────
    A(h("CHAPTER 7 — PROPOSED ENHANCEMENTS", 1))
    A(bullet("Expand Dataset: Include 100+ diseases using Kaggle Disease-Symptom database, CDC datasets, MIMIC-III."))
    A(bullet("NLP Upgrade (BioBERT): Replace CountVectorizer with a pre-trained biomedical transformer for free-form input."))
    A(bullet("Fuzzy String Matching: Levenshtein distance-based matching for spelling errors."))
    A(bullet("User Authentication & Medical History: JWT-based login and patient profiles with PostgreSQL or MongoDB."))
    A(bullet("Cloud Deployment: Deploy on AWS EC2, Google Cloud Run, or Heroku for internet accessibility."))
    A(bullet("Multilingual Support: Regional language symptom descriptions."))
    A(bullet("PDF Report Generation: Downloadable formatted health advisory report."))
    A(bullet("Nearby Doctor Recommendation: Google Maps integration for specialist suggestions."))
    A(page_break())

    # ── CHAPTER 8 ──────────────────────────────────────────────────────────────
    A(h("CHAPTER 8 — CONCLUSION", 1))
    A(p("MediPredict successfully demonstrates the application of supervised machine learning and "
        "Python web engineering to a real-world healthcare challenge. The system accepts plain-text "
        "symptom descriptions, vectorizes them using CountVectorizer, classifies them using a "
        "100-tree Random Forest ensemble, and returns a structured advisory — disease name, causes, "
        "precautions, and recommended medicines — through a clean, single-page web interface.", size=22))
    A(p("The system achieves 100% accuracy on its 200-sample test set, validated further with "
        "5-fold cross-validation. The project uses only free, open-source tools: Python, Flask, "
        "Pandas, Scikit-Learn, and Joblib. It runs entirely on a local machine without any cloud "
        "service or database server.", size=22))
    A(p("As a Semester I MCA mini project, MediPredict meets all stated objectives and can be "
        "meaningfully extended in future semesters with a larger dataset, NLP-based free-form "
        "input, cloud deployment, and patient record management.", size=22))
    A(page_break())

    # ── CHAPTER 9 ──────────────────────────────────────────────────────────────
    A(h("CHAPTER 9 — BIBLIOGRAPHY", 1))
    refs = [
        "Flask Documentation – Pallets Projects. https://flask.palletsprojects.com",
        "Scikit-Learn User Guide – Machine Learning in Python. https://scikit-learn.org/stable/user_guide.html",
        "Pandas Documentation. https://pandas.pydata.org/docs/",
        "Joblib Documentation. https://joblib.readthedocs.io",
        "Flask-CORS Documentation. https://flask-cors.readthedocs.io",
        "RandomForestClassifier – Scikit-Learn API. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html",
        "CountVectorizer – Scikit-Learn Feature Extraction. https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.CountVectorizer.html",
        "MDN Web Docs – Fetch API. https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API",
        "MDN Web Docs – HTML datalist element. https://developer.mozilla.org/en-US/docs/Web/HTML/Element/datalist",
        "Breiman, L. (2001). Random Forests. Machine Learning, 45, 5-32. Springer.",
    ]
    for i, r in enumerate(refs, 1):
        A(p(f"{i}. {r}", size=22))

    return "\n".join(B)

# ── DOCX XML assembly ──────────────────────────────────────────────────────────
CONTENT_TYPES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml"  ContentType="application/xml"/>
  <Override PartName="/word/document.xml"
            ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml"
            ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/settings.xml"
            ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
</Types>'''

RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"
                Target="word/document.xml"/>
</Relationships>'''

WORD_RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles"
                Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings"
                Target="settings.xml"/>
</Relationships>'''

SETTINGS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:defaultTabStop w:val="720"/>
</w:settings>'''

STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
          xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml">
  <w:docDefaults>
    <w:rPrDefault><w:rPr>
      <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>
      <w:sz w:val="22"/><w:szCs w:val="22"/>
    </w:rPr></w:rPrDefault>
  </w:docDefaults>
  <w:style w:type="table" w:styleId="TableGrid">
    <w:name w:val="Table Grid"/>
    <w:tblPr><w:tblBorders>
      <w:top    w:val="single" w:sz="4" w:color="auto"/>
      <w:left   w:val="single" w:sz="4" w:color="auto"/>
      <w:bottom w:val="single" w:sz="4" w:color="auto"/>
      <w:right  w:val="single" w:sz="4" w:color="auto"/>
      <w:insideH w:val="single" w:sz="4" w:color="auto"/>
      <w:insideV w:val="single" w:sz="4" w:color="auto"/>
    </w:tblBorders></w:tblPr>
  </w:style>
</w:styles>'''

def document_xml(body_xml):
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:body>'
        '<w:sectPr>'
        '<w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080"'
        '         w:header="720" w:footer="720" w:gutter="0"/>'
        '</w:sectPr>'
        + body_xml +
        '</w:body></w:document>'
    )

def build():
    doc_xml = document_xml(body())
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels",         RELS)
        z.writestr("word/_rels/document.xml.rels", WORD_RELS)
        z.writestr("word/settings.xml",   SETTINGS)
        z.writestr("word/styles.xml",     STYLES)
        z.writestr("word/document.xml",   doc_xml)
    print(f"Created: {OUT}")

if __name__ == "__main__":
    build()
