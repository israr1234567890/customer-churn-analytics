import os
import uuid
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(101)
random.seed(101)

def generate_churn_data(num_customers=5000, output_dir="data"):
    os.makedirs(output_dir, exist_ok=True)
    print(f"Generating data for {num_customers} customers...")
    
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 12, 31)
    date_range_days = (end_date - start_date).days
    
    tiers = ['Basic', 'Standard', 'Premium']
    tier_prices = {'Basic': 9.99, 'Standard': 15.49, 'Premium': 22.99}
    tier_probs = [0.5, 0.35, 0.15]
    
    countries = ['US', 'GB', 'CA', 'DE', 'FR', 'IN']
    country_probs = [0.35, 0.15, 0.1, 0.1, 0.1, 0.2]
    
    genders = ['Male', 'Female', 'Non-binary', None]
    gender_probs = [0.48, 0.48, 0.03, 0.01]
    
    # 1. Generate Customer Demographics
    customers = []
    for i in range(num_customers):
        customer_id = "CUST-" + str(100000 + i)
        signup_days = random.randint(0, date_range_days)
        signup_date = start_date + timedelta(days=signup_days)
        
        age = int(np.random.normal(38, 12))
        age = max(18, min(80, age)) # Bound age
        
        gender = np.random.choice(genders, p=gender_probs)
        country = np.random.choice(countries, p=country_probs)
        subscription_tier = np.random.choice(tiers, p=tier_probs)
        
        customers.append({
            'customer_id': customer_id,
            'signup_date': signup_date.strftime('%Y-%m-%d'),
            'age': age,
            'gender': gender,
            'country': country if country != 'IN' or random.random() > 0.05 else None, # Inject missing countries
            'subscription_tier': subscription_tier
        })
        
    df_demo = pd.DataFrame(customers)
    
    # 2. Generate Behavioral Interactions (Last 30 Days)
    interactions = []
    for idx, row in df_demo.iterrows():
        customer_id = row['customer_id']
        tier = row['subscription_tier']
        
        # We simulate behaviors where we will later inject churn dependencies
        # VIP segment: high use, low tickets, low active days ago
        # Churn segment: low use, high tickets, high active days ago
        segment = np.random.choice(['engaged', 'medium', 'dormant', 'unhappy'], p=[0.35, 0.4, 0.15, 0.1])
        
        if segment == 'engaged':
            logins = random.randint(15, 28)
            tickets = random.randint(0, 1)
            use_time = random.randint(1200, 4800)
            active_ago = random.randint(0, 3)
            discount_hunter = random.random() < 0.1
        elif segment == 'medium':
            logins = random.randint(5, 16)
            tickets = random.randint(0, 2)
            use_time = random.randint(400, 1500)
            active_ago = random.randint(2, 10)
            discount_hunter = random.random() < 0.25
        elif segment == 'dormant':
            logins = random.randint(0, 4)
            tickets = random.randint(0, 1)
            use_time = random.randint(0, 300)
            active_ago = random.randint(11, 45)
            discount_hunter = random.random() < 0.3
        else: # unhappy
            logins = random.randint(2, 12)
            tickets = random.randint(3, 9)
            use_time = random.randint(100, 800)
            active_ago = random.randint(4, 15)
            discount_hunter = random.random() < 0.4
            
        interactions.append({
            'customer_id': customer_id,
            'logins_last_30d': logins,
            'support_tickets_last_30d': tickets,
            'app_use_time_mins_last_30d': use_time,
            'last_active_days_ago': active_ago,
            'discount_hunter': discount_hunter
        })
        
    df_inter = pd.DataFrame(interactions)
    
    # 3. Compute Churn Flag
    # Calculate churn probability based on behaviors
    churn_flags = []
    for idx, row in df_inter.iterrows():
        customer_id = row['customer_id']
        logins = row['logins_last_30d']
        tickets = row['support_tickets_last_30d']
        use_time = row['app_use_time_mins_last_30d']
        active_ago = row['last_active_days_ago']
        hunter = row['discount_hunter']
        
        # Calculate risk score
        p_churn = 0.05 # Baseline
        
        if logins < 4: p_churn += 0.40
        elif logins < 10: p_churn += 0.15
            
        if tickets > 4: p_churn += 0.30
        elif tickets > 2: p_churn += 0.10
            
        if active_ago > 20: p_churn += 0.35
        elif active_ago > 7: p_churn += 0.12
            
        if use_time < 200: p_churn += 0.20
        elif use_time > 2000: p_churn -= 0.10
            
        if hunter: p_churn += 0.15
            
        p_churn = max(0.01, min(0.98, p_churn)) # Clamp
        
        churn_flag = 1 if random.random() < p_churn else 0
        churn_flags.append({
            'customer_id': customer_id,
            'churn': churn_flag
        })
        
    df_churn = pd.DataFrame(churn_flags)
    df_demo = df_demo.merge(df_churn, on='customer_id')
    
    # 4. Generate Customer Transactions (12 months of billing history)
    transactions = []
    for idx, row in df_demo.iterrows():
        customer_id = row['customer_id']
        signup_date = datetime.strptime(row['signup_date'], '%Y-%m-%d')
        tier = row['subscription_tier']
        price = tier_prices[tier]
        churned = row['churn']
        
        # Determine number of months active
        # Churned customers cancel at some point in the year
        months_active = 12
        if churned == 1:
            months_active = random.randint(1, 11)
            
        for m in range(months_active):
            trans_date = signup_date + timedelta(days=m * 30 + random.randint(-2, 2))
            if trans_date > datetime(2025, 12, 31):
                break
                
            amount = price
            # Apply occasional discount
            discount = False
            if random.random() < 0.15:
                amount = round(price * 0.8, 2) # 20% off
                discount = True
                
            # Inject negative/dirty transaction amount (0.1% frequency)
            if random.random() < 0.001:
                amount = -amount
                
            transactions.append({
                'transaction_id': "TXN-" + str(uuid.uuid4())[:8].upper(),
                'customer_id': customer_id,
                'transaction_date': trans_date.strftime('%Y-%m-%d'),
                'amount': amount,
                'discount_applied': discount
            })
            
    df_trans = pd.DataFrame(transactions)
    
    # Inject duplicates in transactions (1% duplicate logs)
    duplicates = df_trans.sample(frac=0.01)
    df_trans = pd.concat([df_trans, duplicates], ignore_index=True)
    df_trans = df_trans.sample(frac=1).reset_index(drop=True)
    
    # Save datasets
    df_demo.to_csv(os.path.join(output_dir, "raw_customer_demographics.csv"), index=False)
    df_inter.to_csv(os.path.join(output_dir, "raw_customer_interactions.csv"), index=False)
    df_trans.to_csv(os.path.join(output_dir, "raw_customer_transactions.csv"), index=False)
    
    print("Data generation complete!")
    print(f"Demographics Shape: {df_demo.shape}")
    print(f"Interactions Shape: {df_inter.shape}")
    print(f"Transactions Shape: {df_trans.shape}")

if __name__ == '__main__':
    generate_churn_data(num_customers=5000)
