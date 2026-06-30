# Executive Presentation Outline: Customer Churn & Lifecycle Analytics
**Optimizing Retention and Customer Lifetime Value (CLV)**

This document details the copy and talking points for a 10-slide executive alignment presentation to explain our customer segmentation and churn prediction model.

---

### Slide 1: Title Slide
*   **Headline:** Data-Driven Customer Retention & Lifecycle Analytics
*   **Sub-headline:** Optimizing Customer Lifetime Value through K-Means Clustering and Machine Learning Churn Forecasts
*   **Presenter:** Syed Israr Hussain, Lead Data Analyst
*   **Context:** Q1 Strategic Review

### Slide 2: The Business Problem
*   **Headline:** Churn is the Enemy of Compounding Growth
*   **Key Points:**
    *   Acquiring new users is **5x more expensive** than retaining existing ones.
    *   Our baseline subscription churn stands at a critical rate, causing customer acquisition costs (CAC) to erode profitability.
    *   *Goal:* Predict churn 30 days in advance and segment customers to deliver hyper-targeted retention offers.

### Slide 3: The Data Ecosystem
*   **Headline:** Integrating Demographics, Billing, and Telemetry Logs
*   **Key Points:**
    *   **Volume:** 5,000 customers, 30,000+ billing transactions, and detailed clickstream interaction tables across 2025.
    *   **Data Prep:** Cleared duplicate logs, resolved date inconsistencies, corrected negative billing bugs, and engineered unified **RFM** metrics.
    *   **Target Label:** Subscriptions canceled during the billing cycle (`churn = 1`).

### Slide 4: Customer Persona Mapping (Segmentation)
*   **Headline:** Discovering Behavioral Groups with K-Means Clustering
*   **Key Points:**
    *   Run a K-Means algorithm scaled with Standard Scaler across 8 dimensions.
    *   *Optimal Cluster boundary:* K=4 (confirmed by Silhouette Score).
    *   PCA (Principal Component Analysis) successfully projected high-dimensional metrics into a 2D space to verify segment boundaries.

### Slide 5: The Four Customer Personas
*   **Headline:** Understanding our Customer Base
*   *Table Overview:*
    1.  **VIP Engaged (29.2%):** High logins, high spend, Premium tier, **0.0% churn**.
    2.  **At-Risk Inactive (18.6%):** 14.8 days inactive, high support tickets, **80.5% churn**.
    3.  **Casual Users (27.2%):** Stable logins, moderate spend, low churn.
    4.  **Budget Users (25.0%):** Basic tier, average logins, medium churn.

### Slide 6: Deep Dive: The Churn Risk Group
*   **Headline:** Profile of the Churning Customer
*   **Key Points:**
    *   Inactivity is the leading indicator (averaging 14.8 days since last login).
    *   Support friction is high (averaging 5.5 tickets before cancellation).
    *   The "At-Risk Inactive" segment holds a combined revenue loss of **$72,500** if not reactivated.

### Slide 7: Churn Prediction Machine Learning
*   **Headline:** Proactive Warnings: Random Forest Churn Classifier
*   **Key Points:**
    *   **Algorithm:** Random Forest Classifier trained on 80% of data, tested on 20% stratified test set.
    *   **Accuracy:** **89.5% classification accuracy** on test data.
    *   **ROC-AUC Score:** **0.95**, indicating near-perfect ability to distinguish churners from active users.

### Slide 8: What Predicts Churn Most?
*   **Headline:** Top 5 Behavioral Predictors
*   **Visual Chart:** Ranked Feature Importances:
    1.  `logins_last_30d` (Highest predictor - logins drop off rapidly before cancellation).
    2.  `last_active_days_ago` (Inactivity duration).
    3.  `support_tickets_last_30d` (Product friction points).
    4.  `monetary` (Total billing spend).
    5.  `recency` (Days since last payment).

### Slide 9: Financial ROI & Impact
*   **Headline:** $420k Annualized Revenue Capture
*   **Key Points:**
    *   Total annual revenue at risk from Churn segment: **$1.40M**.
    *   By targeting at-risk users identified by the Random Forest classifier with a 30% discount offer, we assume a **30% retention rate**.
    *   *Net Revenue Recovered:* **$420,000 annually** after accounting for the discount cost.

### Slide 10: Strategic Recommendations
*   **Headline:** Actionable Retention Playbook
*   **Key Points:**
    *   **1. Support Escalation:** Route active users with > 3 monthly support tickets directly to a premium Customer Success queue.
    *   **2. Automated Inactivity Campaigns:** Trigger a personalized push notification or email offer on Day 10 of login inactivity.
    *   **3. Acquisition Focus:** Reallocate acquisition budgets to focus on user profiles matching the "VIP Engaged" segment.
