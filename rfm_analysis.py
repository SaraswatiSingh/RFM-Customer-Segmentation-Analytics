import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# Load dataset
df = pd.read_excel("data/extracted/Online Retail.xlsx")

print("Original Dataset:", df.shape)

# Data Cleaning
df.dropna(subset=['CustomerID'], inplace=True)
df.drop_duplicates(inplace=True)

# Remove cancelled transactions
df = df[~df['InvoiceNo'].astype(str).str.startswith('C')]

# Remove invalid transactions
df = df[(df['Quantity'] > 0) & (df['UnitPrice'] > 0)]

# Calculate total amount
df['TotalAmount'] = df['Quantity'] * df['UnitPrice']

print("Cleaned Dataset:", df.shape)

# Reference Date
reference_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)

# Calculate RFM
rfm = df.groupby('CustomerID').agg({
    'InvoiceDate': lambda x: (reference_date - x.max()).days,
    'InvoiceNo': 'nunique',
    'TotalAmount': 'sum'
})

# Rename columns
rfm.rename(columns={
    'InvoiceDate': 'Recency',
    'InvoiceNo': 'Frequency',
    'TotalAmount': 'Monetary'
}, inplace=True)

# Calculate RFM Scores
rfm['R_Score'] = pd.qcut(
    rfm['Recency'].rank(method='first'),
    5, labels=[5, 4, 3, 2, 1]
).astype(int)

rfm['F_Score'] = pd.qcut(
    rfm['Frequency'].rank(method='first'),
    5, labels=[1, 2, 3, 4, 5]
).astype(int)

rfm['M_Score'] = pd.qcut(
    rfm['Monetary'].rank(method='first'),
    5, labels=[1, 2, 3, 4, 5]
).astype(int)

# Combine scores
rfm['RFM_Score'] = (
    rfm['R_Score'].astype(str) +
    rfm['F_Score'].astype(str) +
    rfm['M_Score'].astype(str)
)

# Customer Segmentation
def segment_customer(row):

    if row['R_Score'] >= 4 and row['F_Score'] >= 4 and row['M_Score'] >= 4:
        return 'Champions'

    elif row['F_Score'] >= 4 and row['M_Score'] >= 3:
        return 'Loyal Customers'

    elif row['R_Score'] >= 4 and row['F_Score'] <= 2:
        return 'New Customers'

    elif row['R_Score'] <= 2 and row['F_Score'] >= 3:
        return 'At Risk'

    else:
        return 'Others'

rfm['Segment'] = rfm.apply(segment_customer, axis=1)

# Save Results
rfm.to_csv('output/customer_segments.csv')

print("\nRFM Analysis Completed!")
print("\nCustomer Segments:")
print(rfm['Segment'].value_counts())

print("\nSample RFM Results:")
print(rfm.head(10))

# Customer Segmentation Visualization

plt.figure(figsize=(10, 6))

sns.countplot(
    data=rfm,
    x='Segment',
    order=rfm['Segment'].value_counts().index
)

plt.title("Customer Segmentation Analysis")
plt.xlabel("Customer Segments")
plt.ylabel("Number of Customers")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig("output/customer_segments.png")
plt.show()


# Revenue by Customer Segment

revenue = rfm.groupby('Segment')['Monetary'].sum().reset_index()

plt.figure(figsize=(10, 6))

sns.barplot(data=revenue, x='Segment', y='Monetary')

plt.title("Revenue by Customer Segment")
plt.xlabel("Customer Segments")
plt.ylabel("Total Revenue")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig("output/revenue_by_segment.png")
plt.show()

print("Visualizations Generated Successfully!")