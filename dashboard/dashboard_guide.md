# Customer Segmentation & Churn Dashboard Design Guide
**Power BI & Tableau Implementation Specification**

This guide provides the database model schema, calculated metric formulas (DAX & Tableau calculated fields), and visual wireframe guidelines to build an interactive dashboard showcasing our customer segmentation and churn prediction analysis.

---

## 🗄️ 1. Data Model & Relationships
Structure your data model as a **Star Schema** to enable fast filtering and calculation updates:

```text
       ┌────────────────────────┐
       │    dim_demographics    │
       ├────────────────────────┤
       │   customer_id (PK)     │ 1
       │   signup_date          │──┐
       │   age                  │  │
       │   gender               │  │
       │   country              │  │
       │   subscription_tier    │  │
       │   churn (Target)       │  │
       └────────────────────────┘  │
                                   │ 1:1 Relationship
                                   ▼
       ┌────────────────────────┐ 1:1 ┌────────────────────────┐
       │    dim_interactions    │◀────│      fact_metrics      │
       ├────────────────────────┤     ├────────────────────────┤
       │   customer_id (PK)     │     │   customer_id (PK/FK)  │
       │   logins_last_30d      │     │   recency              │
       │   support_tickets      │     │   frequency            │
       │   app_use_time_mins    │     │   monetary             │
       │   last_active_days_ago │     └────────────────────────┘
       │   discount_hunter      │                 │
       └────────────────────────┘                 │ 1:N Relationship
                                                  ▼
                                      ┌────────────────────────┐
                                      │    fact_transactions   │
                                      ├────────────────────────┤
                                      │   transaction_id (PK)  │
                                      │   customer_id (FK)     │
                                      │   transaction_date     │
                                      │   amount               │
                                      │   discount_applied     │
                                      └────────────────────────┘
```

---

## 🧮 2. Power BI Calculations (DAX)

### A. Calculated Columns (In `dim_interactions`)

*   **Behavioral Churn Risk Score:**
    ```dax
    Risk Score = 
    VAR LoginPoints = IF(dim_interactions[logins_last_30d] < 5, 4, IF(dim_interactions[logins_last_30d] < 12, 2, 0))
    VAR ActivePoints = IF(dim_interactions[last_active_days_ago] > 20, 4, IF(dim_interactions[last_active_days_ago] > 7, 2, 0))
    VAR TicketPoints = IF(dim_interactions[support_tickets_last_30d] > 4, 3, IF(dim_interactions[support_tickets_last_30d] > 2, 1, 0))
    RETURN
    LoginPoints + ActivePoints + TicketPoints
    ```

*   **Risk Segment:**
    ```dax
    Risk Segment = 
    IF(dim_interactions[Risk Score] >= 6, "High Risk",
    IF(dim_interactions[Risk Score] >= 3, "Medium Risk",
    "Low Risk"))
    ```

### B. Measures

*   **Total Customer Value (Monetary Sum):**
    ```dax
    Total Revenue = SUM(fact_transactions[amount])
    ```

*   **Overall Churn Rate:**
    ```dax
    Churn Rate = DIVIDE(CALCULATE(COUNT(dim_demographics[customer_id]), dim_demographics[churn] = 1), COUNT(dim_demographics[customer_id]), 0)
    ```

*   **Customer Lifetime Value (LTV):**
    ```dax
    LTV = 
    VAR AverageSpend = AVERAGE(fact_metrics[monetary])
    VAR Churn = [Churn Rate]
    RETURN
    DIVIDE(AverageSpend, Churn, 0)
    ```

---

## 🧮 3. Tableau Calculations (LOD Expressions)

*   **Customer Churn Status Flag:**
    ```tableau
    IF [Churn] = 1 THEN 'Churned' ELSE 'Active' END
    ```

*   **Recency (Days Since Last Transaction):**
    ```tableau
    { FIXED [Customer Id] : MIN(DATEDIFF('day', [Transaction Date], #2026-01-01#)) }
    ```

*   **Monetary Value (Total Revenue per User):**
    ```tableau
    { FIXED [Customer Id] : SUM(IF [Amount] >= 0 THEN [Amount] END) }
    ```

*   **Customer Cohort Churn Percentage:**
    ```tableau
    { FIXED [Subscription Tier] : SUM([Churn]) } / { FIXED [Subscription Tier] : COUNT([Customer Id]) }
    ```

---

## 🎨 4. Wireframe Layout & Design Spec
Ensure your dashboard features a clean, professional grid layout for maximum scannability:

*   **Theme Palette:**
    *   Primary Text/Headers: Charcoal `#1E293B`
    *   High Risk/Alert: Sunset Red `#EF4444`
    *   Low Risk/Healthy: Grass Green `#10B981`
    *   VIP Cluster: Slate Blue `#3B82F6`

### Grid Structure
1.  **Top Row KPI Cards:**
    *   Total Active Customers | Total Revenue ($) | Overall Churn Rate (%) | Average LTV ($).
2.  **Middle Row Charts:**
    *   **Left (Scatterplot):** PCA Projection of Customer Clusters (VIP, Budget, Casual, At-Risk).
    *   **Right (Donut Chart):** Distribution of Customers by Churn Risk Tier (High, Medium, Low).
3.  **Bottom Row Tables:**
    *   **Left:** Breakdown of Churn and LTV by Segment (Device, Country, Subscription Tier).
    *   **Right:** Reactivation List (High-risk active users sorted by Churn Probability).
