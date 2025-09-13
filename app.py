import streamlit as st
import pickle
import pandas as pd

# Load model and encoders (if you want to use ML in parallel)
try:
    model = pickle.load(open("loan_model.pkl", "rb"))
    encoders = pickle.load(open("encoders.pkl", "rb"))
except:
    model = None
    encoders = None

# ------------------------------
# Loan decision logic
# ------------------------------
def loan_decision(data):
    reasons = []
    approved = True

    name = data["Name"][0]
    age = data["Age"][0]
    salary = data["Salary"][0]
    annual_income = data["AnnualIncome"][0]
    loan_amount = data["LoanAmount"][0]
    loan_term = data["LoanTerm"][0]

    # EMI calculation
    emi = loan_amount / loan_term

    # Rule 1: Age
    if age < 21 or age > 60:
        reasons.append("Applicant age not in eligible range (21–60).")
        approved = False

    # Rule 2: Annual income
    if annual_income < 100000:
        reasons.append("Annual income too low for loan eligibility.")
        approved = False

    # Rule 3: EMI vs Salary
    if emi > 0.6 * salary:
        suggested_term = int(loan_amount / (0.5 * salary))  # suggested months
        reasons.append(
            f"Repayment term too short. EMI ({emi:.2f}) > 60% of salary ({salary}). "
            f"Suggest increasing term to at least {suggested_term} months."
        )
        approved = False

    return approved, reasons, emi

# ------------------------------
# Streamlit UI
# ------------------------------
st.title("🏦 Loan Approval Prediction System")

name = st.text_input("👤 Applicant Name")
age = st.number_input("🎂 Age", min_value=18, max_value=100, value=25)
salary = st.number_input("💰 Monthly Salary", min_value=1000, step=1000)
family_members = st.number_input("👨‍👩‍👧 Family Members", min_value=1, step=1)
annual_income = st.number_input("💵 Family Annual Income", min_value=10000, step=1000)
loan_amount = st.number_input("🏦 Loan Amount Required", min_value=1000, step=1000)
loan_term = st.number_input("📅 Repayment Term (Months)", min_value=6, step=6)
property_area = st.selectbox("🏠 Property Area", ["Urban", "Semiurban", "Rural"])
education = st.selectbox("🎓 Education", ["Graduate", "Not Graduate"])

if st.button("🔍 Predict Loan Status"):
    input_data = pd.DataFrame({
        "Name": [name],
        "Age": [age],
        "Salary": [salary],
        "FamilyMembers": [family_members],
        "AnnualIncome": [annual_income],
        "LoanAmount": [loan_amount],
        "LoanTerm": [loan_term],
        "Property": [property_area],
        "Education": [education]
    })

    approved, reasons, emi = loan_decision(input_data)

    st.markdown(f"### 📊 Estimated EMI per month: **{emi:.2f}**")

    if approved:
        st.success(f"✅ Loan Approved for {name}")
    else:
        st.error(f"❌ Loan Rejected for {name}")
        st.markdown("### 📌 Reasons for Rejection:")
        for r in reasons:
            st.write(f"- {r}")
