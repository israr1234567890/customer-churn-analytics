# Customer Segmentation & Subscription Churn Prediction (LTV Optimization)
**Advanced Machine Learning & Business Analytics Case Study**

⚡ **Live Interactive Dashboard:** *(Ready to deploy on Streamlit Community Cloud!)*  
📓 **Jupyter Notebook Case Study:** [View Notebook](notebooks/customer_segmentation_churn.ipynb)  
🗄️ **SQL Query Scripts:** [View Production SQL Queries](sql/churn_retention_queries.sql)  
🎨 **BI Dashboard Design Specs:** [View design guide](dashboard/dashboard_guide.md)  
📽️ **Executive Slide Deck Outline:** [View slides outline](presentation/slides_outline.md)

---

## 💼 1. The Business Problem
A subscription platform is experiencing rising customer churn, which is inflating customer acquisition costs (CAC) and reducing net-revenue growth.

The goal of this project is to:
1.  **Understand Customer Profiles:** Group the customer base using **K-Means Clustering** to segment customers by value, behavior, and support usage.
2.  **Predict Churn Early:** Train a **Random Forest Classifier** to assign a daily churn risk probability to each active customer, enabling marketing and support teams to intervene before cancellation occurs.
3.  **Optimize LTV:** Target at-risk high-value customers with automated retention campaigns to reclaim revenue and maximize Customer Lifetime Value (CLV).

---

## 📊 2. Project Analytics Summary

### K-Means Customer Persona Breakdown
*   **VIP Engaged (29.2%):** Highest spend ($216), high logins (~21/mo), and **0.0% churn**.
*   **At-Risk Inactive (18.6%):** High support friction (~5.5 tickets), long inactivity (~15 days), and a **80.5% churn rate**.
*   **Casual Users (27.2%):** Moderate spend ($118), stable retention.
*   **Budget Users (25.0%):** Basic tier, low spend ($79), moderate retention.

### Churn Classifier Predictive Performance
*   **Model Accuracy:** **89.5%** on unseen test data.
*   **ROC-AUC Score:** **0.95**, proving exceptional sensitivity to churn patterns.
*   **Primary Predictor Features:**
    1.  `logins_last_30d` (User activity volume)
    2.  `last_active_days_ago` (Inactivity duration)
    3.  `support_tickets_last_30d` (Service friction points)

---

## 🚀 3. Deployed Interactive Dashboard
The dashboard is built using **Streamlit & Plotly** and supports:
*   **Dynamic Filtering:** Filter all visual metrics by **Country Region** or **Subscription Tier**.
*   **Live Predictions:** Computes churn probabilities on-the-fly using the trained Random Forest model.
*   **PCA Clustering Plot:** Renders an interactive 2D representation of K-Means customer segments.
*   **Actionable Reactivation List:** Displays a table of active, high-risk customers sorted by churn probability, showing their support tickets, last active days, and tier for immediate follow-up.

---

## 🛠️ 4. Quick Start (Local Setup)

To clone and run this project locally, run these terminal commands:

1.  **Clone & Navigate:**
    ```bash
    git clone https://github.com/israr1234567890/customer-churn-analytics.git
    cd customer-churn-analytics
    ```
2.  **Setup Virtual Environment & Install Libraries:**
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ```
3.  **Generate Data Logs:**
    ```bash
    python scripts/generate_data.py
    ```
4.  **Launch the Streamlit Dashboard:**
    ```bash
    streamlit run dashboard/app.py
    ```
5.  **Run the Notebook Analysis:**
    ```bash
    jupyter notebook
    ```
