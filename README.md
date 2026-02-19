# FinVizAI - Financial Report Analysis using Vision-Enabled LLM

FinVizAI is a powerful web application that leverages Google's Gemini 1.5 Flash Vision model to analyze financial reports (PDFs and Images). It extracts key metrics, identifies risks, and provides actionable insights in a structured, professional format.

## Features

*   **Multi-Format Support**: Upload PDF documents or Image files (JPG, PNG) of financial reports.
*   **AI-Powered Analysis**: Uses Gemini 1.5 Flash to "see" and understand complex financial layouts.
*   **Structured Insights**: Generates a comprehensive report including:
    *   Executive Summary
    *   Revenue & Expense Analysis
    *   Profitability Insights
    *   Risk Indicators
    *   Growth Opportunities
*   **Interactive UI**:
    *   Drag-and-drop file upload.
    *   3D animated interface with a corporate aesthetic.
    *   Dynamic charts for financial visualization.
    *   Clean, markdown-formatted text output.
*   **Secure**: API keys and database credentials are managed via environment variables.

## Tech Stack

*   **Frontend**: HTML5, CSS3, JavaScript (Vanilla), Chart.js
*   **Backend**: Python (Flask)
*   **AI Model**: Google Gemini 1.5 Flash (via `google-generativeai`)
*   **Database**: MongoDB (Atlas) for storing analysis history

## Setup Instructions

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/Hirthick7/FinVizAI.git
    cd FinVizAI
    ```

2.  **Create a Virtual Environment**
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Environment Variables**
    Create a `.env` file in the root directory and add your credentials:
    ```env
    GEMINI_API_KEY=your_gemini_api_key
    MONGO_URI=your_mongodb_connection_string
    FLASK_SECRET_KEY=your_secret_key
    ```

5.  **Run the Application**
    ```bash
    python app.py
    ```
    Access the app at `http://127.0.0.1:5000`

## project Structure

```
FinVizAI/
├── static/
│   ├── css/        # Stylesheets
│   ├── js/         # Frontend logic
│   └── uploads/    # Temp storage for uploads
├── templates/      # HTML Templates
├── app.py          # Flask Backend
├── requirements.txt # Python Dependencies
└── README.md       # Project Documentation
```

## Unknowns/Future Work
- [ ] Add user authentication.
- [ ] Implement export to PDF/Excel functionality on the backend.
- [ ] Support multi-page PDF analysis with higher token limits.

## License
MIT
