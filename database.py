import pandas as pd
import sqlite3

# Load customer data
df = pd.read_csv("output/customer_segments.csv")

# Connect to SQLite database
conn = sqlite3.connect("customer_segmentation.db")

# Create table and insert data
df.to_sql("customer_segments", conn, if_exists="replace", index=False)

cursor = conn.cursor()

print("Database created successfully!")

# 1. Count total customers
cursor.execute("SELECT COUNT(*) FROM customer_segments")
total = cursor.fetchone()[0]

print("\nTotal Customers:", total)


# 2. Display first 5 customers
cursor.execute("SELECT * FROM customer_segments LIMIT 5")

print("\nFirst 5 Customers:")
for row in cursor.fetchall():
    print(row)


# 3. Customer count by segment
cursor.execute("""
SELECT Segment, COUNT(*) AS Total_Customers
FROM customer_segments
GROUP BY Segment
ORDER BY Total_Customers DESC
""")

print("\nCustomer Count by Segment:")
for row in cursor.fetchall():
    print(row)


# 4. Revenue by segment
cursor.execute("""
SELECT Segment, ROUND(SUM(Monetary), 2) AS Total_Revenue
FROM customer_segments
GROUP BY Segment
ORDER BY Total_Revenue DESC
""")

print("\nRevenue by Segment:")
for row in cursor.fetchall():
    print(row)


# 5. Top 10 highest-value customers
cursor.execute("""
SELECT CustomerID, Monetary, Frequency, Segment
FROM customer_segments
ORDER BY Monetary DESC
LIMIT 10
""")

print("\nTop 10 Highest Value Customers:")
for row in cursor.fetchall():
    print(row)


# Close database connection
conn.close()

print("\nAll SQL queries executed successfully!")
