import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

# Set page configuration
st.set_page_config(
    page_title="Customer Segmentation & Churn Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Slate/Glassmorphic Style System
st.markdown("""
<style>
    /* Background and containers */
    .stApp {
        background-color: #0F172A;
        color: #F8FAFC;
    }
    .css-1r6g72y, .css-1y4p8pa {
        background-color: #1E293B !important;
    }
    
    /* Header card styling */
    .header-container {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 24px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    }
    
    /* KPI Card Grid */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 16px;
        margin-bottom: 24px;
    }
    .kpi-card {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 20px;
        text-align: left;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }
    .kpi-title {
        font-size: 13px;
        color: #94A3B8;
        font-weight: 600;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .kpi-value {
        font-size: 32px;
        color: #F8FAFC;
        font-weight: 700;
    }
    .kpi-delta {
        font-size: 12px;
        margin-top: 6px;
        font-weight: 600;
    }
    .delta-green { color: #10B981; }
    .delta-red { color: #EF4444; }
    .delta-blue { color: #3B82F6; }
    
    /* Custom Data Table */
    .data-table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 15px;
        background-color: #1E293B;
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid #334155;
    }
    .data-table th {
        background-color: #334155;
        color: #94A3B8;
        text-align: left;
        padding: 12px 16px;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
    }
    .data-table td {
        padding: 12px 16px;
        border-bottom: 1px solid #334155;
        font-size: 14px;
        color: #E2E8F0;
    }
    .badge {
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
    }
    .badge-red { background-color: rgba(239, 68, 68, 0.2); color: #EF4444; border: 1px solid #EF4444; }
    .badge-orange { background-color: rgba(245, 166, 35, 0.2); color: #F5A623; border: 1px solid #F5A623; }
    .badge-green { background-color: rgba(16, 185, 129, 0.2); color: #10B981; border: 1px solid #10B981; }
    .badge-blue { background-color: rgba(59, 130, 246, 0.2); color: #3B82F6; border: 1px solid #3B82F6; }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# DATA LOADING & MODEL CACHING
# ------------------------------------------------------------------------------

@st.cache_data
def load_and_model_data():
    # Load raw datasets
    df_demo = pd.read_csv("data/raw_customer_demographics.csv")
    df_inter = pd.read_csv("data/raw_customer_interactions.csv")
    df_trans = pd.read_csv("data/raw_customer_transactions.csv")
    
    # 1. Clean data
    df_trans = df_trans.drop_duplicates()
    df_trans.loc[df_trans['amount'] < 0, 'amount'] = df_trans['amount'].abs()
    df_demo['gender'] = df_demo['gender'].fillna('Unknown')
    df_demo['country'] = df_demo['country'].fillna('Unknown')
    
    # 2. Compute RFM
    snapshot_date = pd.to_datetime('2026-01-01')
    df_trans['transaction_date'] = pd.to_datetime(df_trans['transaction_date'])
    rfm = df_trans.groupby('customer_id').agg({
        'transaction_date': lambda x: (snapshot_date - x.max()).days,
        'transaction_id': 'count',
        'amount': 'sum'
    }).reset_index()
    rfm.columns = ['customer_id', 'recency', 'frequency', 'monetary']
    
    # Merge datasets
    df_features = df_demo.merge(df_inter, on='customer_id')
    df_features = df_features.merge(rfm, on='customer_id')
    
    # 3. K-Means Clustering (K=4)
    cluster_cols = [
        'age', 'logins_last_30d', 'support_tickets_last_30d', 
        'app_use_time_mins_last_30d', 'last_active_days_ago', 
        'recency', 'frequency', 'monetary'
    ]
    X_cluster = df_features[cluster_cols]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_cluster)
    
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    df_features['cluster'] = kmeans.fit_predict(X_scaled)
    
    # Run PCA for 2D visualization
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(X_scaled)
    df_features['pca_1'] = X_pca[:, 0]
    df_features['pca_2'] = X_pca[:, 1]
    
    # Map Cluster names to readable segments
    cluster_mapping = {
        0: 'VIP Engaged',
        1: 'At-Risk Inactive',
        2: 'Budget Users',
        3: 'Casual Users'
    }
    df_features['customer_segment'] = df_features['cluster'].map(cluster_mapping)
    
    # 4. Train Random Forest Model to generate probability risk flags on the fly
    X_model = df_features.drop(columns=['customer_id', 'signup_date', 'churn', 'cluster', 'pca_1', 'pca_2', 'customer_segment'])
    y_model = df_features['churn']
    
    categorical_cols = ['gender', 'country', 'subscription_tier']
    numerical_cols = [c for c in X_model.columns if c not in categorical_cols + ['discount_hunter']]
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numerical_cols),
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_cols)
        ],
        remainder='passthrough'
    )
    
    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42))
    ])
    
    pipeline.fit(X_model, y_model)
    
    # Store predictions in df_features
    df_features['churn_risk_probability'] = pipeline.predict_proba(X_model)[:, 1]
    
    return df_features

# Load modeled dataset
df_all = load_and_model_data()

# ------------------------------------------------------------------------------
# SIDEBAR FILTERS
# ------------------------------------------------------------------------------

st.sidebar.markdown("""
<div style="text-align: center; margin-bottom: 20px;">
    <h3 style="color: #F8FAFC; font-weight: 700; margin: 0;">🔬 Segment Filters</h3>
</div>
""", unsafe_allow_html=True)

# Select Country Segment
countries_list = sorted(list(df_all['country'].unique()))
selected_country = st.sidebar.selectbox("Country Region", ["All"] + countries_list)

# Select Subscription Tier
tiers_list = sorted(list(df_all['subscription_tier'].unique()))
selected_tier = st.sidebar.selectbox("Subscription Tier", ["All"] + tiers_list)

# Minimum Churn Probability Threshold
risk_slider = st.sidebar.slider("Minimum Churn Probability Filter", 0.0, 1.0, 0.0, 0.05)

# Filter dataframe based on selections
df_filtered = df_all.copy()
if selected_country != "All":
    df_filtered = df_filtered[df_filtered['country'] == selected_country]
if selected_tier != "All":
    df_filtered = df_filtered[df_filtered['subscription_tier'] == selected_tier]
df_filtered = df_filtered[df_filtered['churn_risk_probability'] >= risk_slider]

# ------------------------------------------------------------------------------
# HEADER PANEL
# ------------------------------------------------------------------------------

st.markdown(f"""
<div class="header-container">
    <h1 style="margin: 0 0 6px 0; font-size: 28px; font-weight: 700; color: #F8FAFC;">
        Customer Segmentation & Churn Analytics
    </h1>
    <p style="margin: 0; font-size: 14px; color: #94A3B8; font-weight: 500;">
        Interactive Lifecycle Dashboard (K-Means Clustering & Random Forest Churn Risk Analysis)
    </p>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# KPI CARDS ROW
# ------------------------------------------------------------------------------

# Calculate metrics
total_cust = len(df_filtered)
total_rev = df_filtered['monetary'].sum()
avg_spend = df_filtered['monetary'].mean() if total_cust > 0 else 0
avg_churn_pct = df_filtered['churn'].mean() if total_cust > 0 else 0

# Format metric strings
kpi_cust = f"{total_cust:,}"
kpi_rev = f"${total_rev:,.2f}"
kpi_spend = f"${avg_spend:,.2f}"
kpi_churn = f"{avg_churn_pct:.1%}"

# Render KPI grid
st.markdown(f"""
<div class="kpi-grid">
    <div class="kpi-card">
        <div class="kpi-title">Active Cohort Users</div>
        <div class="kpi-value">{kpi_cust}</div>
        <div class="kpi-delta delta-blue">Sample Segment Size</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-title">Total billing revenue</div>
        <div class="kpi-value">{kpi_rev}</div>
        <div class="kpi-delta delta-green">Engineered Monetary Total</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-title">Avg Lifetime Spend</div>
        <div class="kpi-value">{kpi_spend}</div>
        <div class="kpi-delta delta-blue">Monetary Value (AOV)</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-title">Observed Churn Rate</div>
        <div class="kpi-value">{kpi_churn}</div>
        <div class="kpi-delta {"delta-red" if avg_churn_pct > 0.2 else "delta-green"}">Historical Cancellations</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# MAIN CHARTS GRID
# ------------------------------------------------------------------------------

col1, col2 = st.columns(2)

# Column 1: PCA 2D Clustering Scatterplot
with col1:
    st.markdown('<div style="background-color: #1E293B; border: 1px solid #334155; border-radius: 10px; padding: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">', unsafe_allow_html=True)
    st.subheader("Customer Segment Clustering (K-Means)")
    
    if len(df_filtered) > 0:
        fig_pca = px.scatter(
            df_filtered,
            x='pca_1',
            y='pca_2',
            color='customer_segment',
            color_discrete_sequence=['#4A90E2', '#EF4444', '#F5A623', '#50E3C2'],
            hover_data={
                'customer_id': True,
                'customer_segment': True,
                'monetary': ':$:.2f',
                'logins_last_30d': True,
                'churn_risk_probability': ':.1%'
            },
            labels={
                'pca_1': 'Principal Component 1',
                'pca_2': 'Principal Component 2',
                'customer_segment': 'Persona'
            }
        )
        fig_pca.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#F8FAFC',
            margin=dict(l=0, r=0, t=20, b=0),
            height=380,
            xaxis=dict(showgrid=True, gridcolor='#334155', zeroline=False),
            yaxis=dict(showgrid=True, gridcolor='#334155', zeroline=False),
            legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
        )
        st.plotly_chart(fig_pca, use_container_width=True)
    else:
        st.info("No data available for the selected filters.")
    st.markdown('</div>', unsafe_allow_html=True)

# Column 2: Churn Risk distribution pie chart
with col2:
    st.markdown('<div style="background-color: #1E293B; border: 1px solid #334155; border-radius: 10px; padding: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">', unsafe_allow_html=True)
    st.subheader("Customer Distribution by Risk Tiers")
    
    if len(df_filtered) > 0:
        # Segment risk categories
        def classify_risk(p):
            if p >= 0.7: return "High Risk (>=70%)"
            elif p >= 0.30: return "Medium Risk (30-69%)"
            else: return "Low Risk (<30%)"
            
        df_filtered['risk_tier'] = df_filtered['churn_risk_probability'].apply(classify_risk)
        risk_counts = df_filtered['risk_tier'].value_counts().reset_index()
        risk_counts.columns = ['Risk Tier', 'Count']
        
        # Color mapping
        color_map = {
            "High Risk (>=70%)": "#EF4444",
            "Medium Risk (30-69%)": "#F5A623",
            "Low Risk (<30%)": "#10B981"
        }
        
        fig_risk = px.pie(
            risk_counts,
            values='Count',
            names='Risk Tier',
            hole=0.4,
            color='Risk Tier',
            color_discrete_map=color_map
        )
        fig_risk.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#F8FAFC',
            margin=dict(l=0, r=0, t=20, b=0),
            height=380,
            legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
        )
        st.plotly_chart(fig_risk, use_container_width=True)
    else:
        st.info("No data available for the selected filters.")
    st.markdown('</div>', unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# AT-RISK REACTIVATION LIST TABLE
# ------------------------------------------------------------------------------

st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<div style="background-color: #1E293B; border: 1px solid #334155; border-radius: 10px; padding: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">', unsafe_allow_html=True)
st.subheader("At-Risk Reactivation List (Random Forest Predictions)")

if len(df_filtered) > 0:
    # Filter for active users with significant risk, sorted by risk descending
    df_reactivate = df_filtered[df_filtered['churn'] == 0].sort_values(by='churn_risk_probability', ascending=False)
    
    # Select columns to show
    show_cols = [
        'customer_id', 'age', 'country', 'subscription_tier',
        'logins_last_30d', 'support_tickets_last_30d', 'last_active_days_ago',
        'monetary', 'churn_risk_probability'
    ]
    df_table = df_reactivate[show_cols].head(10)
    
    table_rows = ""
    for idx, r in df_table.iterrows():
        p = r['churn_risk_probability']
        badge_class = "badge-red" if p >= 0.70 else ("badge-orange" if p >= 0.3 else "badge-green")
        table_rows += f"<tr><td style='font-weight:600;'>{r['customer_id']}</td><td>{r['age']}</td><td>{r['country']}</td><td>{r['subscription_tier']}</td><td>{r['logins_last_30d']}</td><td>{r['support_tickets_last_30d']}</td><td>{r['last_active_days_ago']}</td><td>${r['monetary']:,.2f}</td><td><span class='badge {badge_class}'>{p:.1%}</span></td></tr>"
        
    st.markdown(f"""<table class="data-table">
<thead>
<tr>
<th>Customer ID</th>
<th>Age</th>
<th>Country</th>
<th>Tier</th>
<th>Logins (30d)</th>
<th>Tickets</th>
<th>Inactive Days</th>
<th>LTV Spend</th>
<th>Churn Probability</th>
</tr>
</thead>
<tbody>
{table_rows}
</tbody>
</table>""", unsafe_allow_html=True)
else:
    st.info("No at-risk active customers found matching these filters.")
st.markdown('</div>', unsafe_allow_html=True)
