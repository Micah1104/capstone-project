# """
# ISM2411 Capstone — [Your Dataset] Analysis
# Author: [Your Name]
# Date:   [Submission Date]

# Business Questions:
#   1. which department has the highest total amount spent?
#   2. how many times has each vendor paid late?
#   3. Which month had the highest total amount spent?

# AI Disclosure: [use:EXPLAINER: I used claude to help explain errors in my code as I was trying to count the number of missed payments.]
# """


import pandas as pd
import matplotlib.pyplot as plt


df = pd.read_csv('data/capstone_accounting.csv')
print('head')
print(df.head())
print('shape')
print(df.shape)
print('info')
print(df.info())
print('describe')
print(df.describe())   

print('isnull')
print(df.isnull().sum())
#29 null columns in invoice date, 103 in department, 96 in days to pay, there is also a place holder 9999 value in days to pay
#also there are strings in the invoice date column, which should be converted to datetime format

df.columns = df.columns.str.lower().str.replace(' ', '_')
#standardize column names to lower case and replace spaces with underscores so they are consistent and easier to work with.

df = df.dropna(subset=["invoice_date"])
#drop rows where Invoice_Date is null. A date is needed to days to pay.

df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")
#parse invoice_date column to datetime format, coercing errors to NaT so they can be dropped.

df["amount"] = df["amount"].str.replace("$", "", regex=False)
df["amount"] = df["amount"].str.replace(",", "", regex=False).astype(float)
#removed dollar signs and commas and converted to flaot so data can be analyzed numerically.

df = df[df["amount"] >= 0]

df.info()
df.describe()
bad_dates = df['invoice_date'].isnull().sum()
print(f"unparsable dates: {bad_dates}")
df.dropna(subset=["invoice_date"], inplace=True)
print(f"rows dropped due to unparsable dates: {bad_dates}")
#dropped NaT values because those trasactions would not be able to be analyzed by date.

df = df[df["days_to_pay"] != 9999]
#9999 is a place holder not a real value.

df["days_to_pay"] = df["days_to_pay"].fillna(df["days_to_pay"].median())
#fills missing days to pay with the median value so that missing values do not cause errors in analysis.

print(df['vendor'].unique())
#checking for typos in vendor names.

df = df.drop_duplicates()
print("Clean shape:", df.shape) 

df["month"] = df["invoice_date"].dt.month
df["quarter"] = df["invoice_date"].dt.quarter
#added month and quarter columns to allow for analysis by time period.



print(df['department'].unique())
#checking for typos in department names.
df['department'] = df['department'].str.strip().str.title()
print(df['department'].value_counts()) 
print(df['department'].unique())

df.dropna(subset=['department'], inplace=True)
#I decided to drop the department with null values because it is hard to analyze data for that departmant without knowing what it is.
print(df['department'].unique())


print("\nDescriptive stats (clean):")
print(df.describe())
print("\nAmount by Vendor:")
print(df.groupby("vendor")["amount"].sum().sort_values(ascending=False))
print(df.isna().sum())

print("Business question 1: Which department has the highest total amount spent?")
dep_totals = df.groupby("department")["amount"].sum().sort_values(ascending=False) 
print("\nDepartment totals:")
print(dep_totals)




plt.bar(dep_totals.index, dep_totals.values, color ='#fbbf24')
plt.xlabel("Department")
plt.ylabel("Total Amount Spent(millions of dollars)")
plt.title("Department Spending")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('charts/department_spending.png', dpi=150)
plt.show()

#The chart shows how much each department has spent, with IT having spent the most with 4.8 million dollars.

print("Business question 2: How many times has each vendor paid late?")

df['late_terms'] = df["payment_terms"].str.extract(r'(\d+)', expand=False).astype(int)

df['late_by'] = (df["days_to_pay"] - df['late_terms'])

late_counts = (df['late_by'] > 0).groupby(df['vendor']).sum()
print(late_counts)




plt.figure(figsize=(10, 6))
plt.bar(late_counts.index, late_counts.values, color ='#fbbf24')
plt.xlabel("Vendor")
plt.ylabel("Number of Late Payments")
plt.title("Late Payments by Vendor")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('charts/late_payments_by_vendor.png', dpi=150)
plt.show()

#This shows that suncoast travel groups has the most late payments with 280.


print("Business question 3: Which month had the highest total amount spent?")
month_totals = df.groupby("month")["amount"].sum()
print(month_totals)

plt.figure(figsize=(10, 6))
plt.bar(month_totals.index, month_totals.values, color ='#fbbf24')
plt.xlabel("Month")
plt.ylabel("Total Amount Spent(millions of dollars)")
plt.xticks(month_totals.index, ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
plt.title("Monthly Spending")
plt.tight_layout()
plt.savefig('charts/monthly_spending.png', dpi=150)
plt.show()
# This shows that January is when the most money is spent with total invoices being around 2.75 million dollars.

df.to_csv('data/cleaned_capstone_accounting.csv', index=False) 
print("\nCapstone complete. Clean data saved to data/clean_data.csv")


