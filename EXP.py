import streamlit as st
import pandas as pd
import os
from datetime import date

st.set_page_config(page_title="Smart Expense Tracker By BK", layout="wide")

FILE_NAME = "EXP.csv"

def load_data():
    if not os.path.exists(FILE_NAME):
        return pd.DataFrame(columns=["Date","Amount","Category","Description","Payment Mode","Merchant/Vendor"])
    df = pd.read_csv(FILE_NAME)
    df["Date"] = pd.to_datetime(df["Date"])
    return df

def save_data(df):
    df.to_csv(FILE_NAME, index=False)

if "data" not in st.session_state:
    st.session_state.data = load_data()

if "monthly_budget" not in st.session_state:
    st.session_state.monthly_budget = 0.0

df = st.session_state.data

# --- FIX 1: Cleaned up duplicate CSS rules and removed negative margins that caused overlapping ---
st.markdown("""
<style>
section[data-testid="stSidebar"] {
    background-color: yellow;
    border-right: 5px solid #ff4da6;
}

.sidebar-title {
    font-size: 25px;
    font-weight: bold;
    color: brown;
    text-align: center;
    margin-bottom: 20px;
    font-family: Algerian;
}

section[data-testid="stSidebar"] .stRadio label p {
    font-size: 18px !important;
    font-weight: bold !important;
    color: gray !important;
    font-family: Arial Black, sans-serif;
}

section[data-testid="stSidebar"] .stRadio label:hover p {
    color: #ff4da6 !important;
    cursor: pointer;
}

section[data-testid="stSidebar"] .stRadio > label {
    color: white !important;
    font-size: 16px !important;
}

.custom-box {
    background-color: pink;
    padding: 20px;
    border-radius: 10px;
    font-family: 'Algerian';
    font-size: 32px;
    font-weight: bold;
    color: purple;
    display: flex;
    justify-content: center;
    align-items: center;
    text-align: center;
    height: 70px;
    margin-bottom: 25px;
}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<div class='sidebar-title'>Expense Manager</div>", unsafe_allow_html=True)

    menu = st.radio("📌 Navigation", [
        "📊 Dashboard",
        "➕ Add Expense",
        "✏️ Update/Delete",
        "🔍 Filter Data",
        "📈 Insights",
        "🎯 Budget Tracker",
        "📂 Upload/Download"
    ])

# Main Application Header Banner
st.markdown('<div class="custom-box">Welcome to Smart Expense Tracker</div>', unsafe_allow_html=True)

# --- 📊 DASHBOARD ---
if menu == "📊 Dashboard":
    st.markdown("### 📊 Dashboard Summary")
    st.markdown("<br>", unsafe_allow_html=True)

    if df.empty:
        st.info("📭 No expenses recorded yet. Start by adding an expense!")
    else:
        df["Date"] = pd.to_datetime(df["Date"])

        total   = df["Amount"].sum()
        avg     = df["Amount"].mean()
        count   = len(df)
        highest = df["Amount"].max()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("💰 Total Spent",     f"₹{total:,.2f}")
        col2.metric("📊 Avg per Expense", f"₹{avg:,.2f}")
        col3.metric("🧾 No. of Expenses", count)
        col4.metric("🔺 Highest Expense", f"₹{highest:,.2f}")

        st.markdown("---")

        col_a, col_b = st.columns(2)

        with col_a:
            st.subheader("Spending by Category")
            cat_df = (
                df.groupby("Category")["Amount"]
                .sum()
                .reset_index()
                .set_index("Category")
            )
            st.bar_chart(cat_df, use_container_width=True)

        with col_b:
            st.subheader("💳 Spending by Payment Mode")
            pay_df = (
                df.groupby("Payment Mode")["Amount"]
                .sum()
                .reset_index()
                .set_index("Payment Mode")
            )
            st.bar_chart(pay_df, use_container_width=True)

        st.markdown("---")

        st.subheader("📅 Daily Spending Trend")
        daily_df = (
            df.groupby(df["Date"].dt.date)["Amount"]
            .sum()
            .reset_index()
        )
        daily_df.columns = ["Date", "Amount"]
        daily_df = daily_df.set_index("Date")
        st.line_chart(daily_df, use_container_width=True)

        st.markdown("---")

        col_c, col_d = st.columns(2)

        with col_c:
            st.subheader("🗓️ Monthly Spending")
            df["Month"] = df["Date"].dt.strftime("%b %Y")
            month_df = (
                df.groupby("Month")["Amount"]
                .sum()
                .reset_index()
                .set_index("Month")
            )
            st.bar_chart(month_df, use_container_width=True)

        with col_d:
            st.subheader("🏪 Top 5 Merchants")
            merch_df = (
                df.groupby("Merchant/Vendor")["Amount"]
                .sum()
                .reset_index()
                .sort_values("Amount", ascending=False)
                .head(5)
                .set_index("Merchant/Vendor")
            )
            st.bar_chart(merch_df, use_container_width=True)

        st.markdown("---")

        st.subheader("📋 Category Summary")
        summary_df = (
            df.groupby("Category")["Amount"]
            .agg(["sum", "mean", "count"])
            .reset_index()
        )
        summary_df.columns = ["Category", "Total (₹)", "Average (₹)", "Count"]
        summary_df["Total (₹)"]   = summary_df["Total (₹)"].map("₹{:,.2f}".format)
        summary_df["Average (₹)"] = summary_df["Average (₹)"].map("₹{:,.2f}".format)
        st.dataframe(summary_df, use_container_width=True)

        st.markdown("---")

        # --- FIX 2: Wrapped recent transaction rules securely inside the Dashboard block logic ---
        st.subheader("🕒 Recent 10 Transactions")
        recent = (
            df.sort_values("Date", ascending=False)
            .head(10)
            .reset_index(drop=True)
        )
        recent.index += 1  
        recent["Amount"] = recent["Amount"].map("₹{:,.2f}".format)
        recent["Date"] = pd.to_datetime(recent["Date"]).dt.strftime("%d %b %Y")

        st.dataframe(
            recent[["Date", "Amount", "Category", 
                    "Description", "Payment Mode", "Merchant/Vendor"]],
            use_container_width=True
        )

# --- ➕ ADD EXPENSE ---
if menu == "➕ Add Expense":
    st.subheader("Add New Expense")

    with st.form("add_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            date_input = st.date_input("Date", value=date.today())
            amount = st.number_input("Amount", min_value=0.0, format="%.2f")
            category = st.selectbox("Category", [
                "Food", "Travel", "Shopping", "Bills", "Health", "Others"
            ])

        with col2:
            description = st.text_input("Description")
            payment_mode = st.selectbox("Payment Mode", [
                "Cash", "Credit Card", "Debit Card", "UPI", "Net Banking", "Wallet"
            ])
            merchant = st.text_input("Merchant/Vendor")

        submitted = st.form_submit_button("➕ Add Expense")

        if submitted:
            if amount == 0.0:
                st.warning("⚠️ Please enter a valid amount.")
            elif description.strip() == "":
                st.warning("⚠️ Please enter a description.")
            elif merchant.strip() == "":
                st.warning("⚠️ Please enter a Merchant/Vendor name.")
            else:
                new_row = pd.DataFrame([{
                    "Date": pd.to_datetime(date_input),
                    "Amount": amount,
                    "Category": category,
                    "Description": description,
                    "Payment Mode": payment_mode,
                    "Merchant/Vendor": merchant
                }])

                st.session_state.data = pd.concat(
                    [st.session_state.data, new_row],
                    ignore_index=True
                )
                save_data(st.session_state.data)
                st.success("✅ Expense added successfully!")
                st.rerun()

# --- ✏️ UPDATE/DELETE ---
if menu == "✏️ Update/Delete":
    st.markdown('### ✏️ Update / Delete Expense')
    st.markdown("<br>", unsafe_allow_html=True)

    if df.empty:
        st.info("📭 No expenses found. Please add some expenses first.")
    else:
        df["Date"] = pd.to_datetime(df["Date"])

        st.subheader("📋 All Expenses")
        st.dataframe(df.reset_index(drop=True), use_container_width=True)

        st.markdown("---")

        st.subheader("✏️ Update an Expense")
        index_to_edit = st.number_input(
            "Enter Row Number to Edit (starts from 0)",
            min_value=0, max_value=len(df) - 1, step=1
        )

        row = df.iloc[int(index_to_edit)]

        with st.form("update_form"):
            col1, col2 = st.columns(2)

            with col1:
                new_date = st.date_input("Date", value=row["Date"])
                new_amount = st.number_input("Amount", min_value=0.0,
                                              value=float(row["Amount"]), format="%.2f")
                new_category = st.selectbox("Category",
                    ["Food", "Travel", "Shopping", "Bills", "Health", "Others"],
                    index=["Food", "Travel", "Shopping",
                           "Bills", "Health", "Others"].index(row["Category"])
                    if row["Category"] in
                    ["Food", "Travel", "Shopping", "Bills", "Health", "Others"] else 0
                )

            with col2:
                new_description = st.text_input("Description", value=str(row["Description"]))
                new_payment = st.selectbox("Payment Mode",
                    ["Cash", "Credit Card", "Debit Card", "UPI", "Net Banking", "Wallet"],
                    index=["Cash", "Credit Card", "Debit Card",
                           "UPI", "Net Banking", "Wallet"].index(row["Payment Mode"])
                    if row["Payment Mode"] in
                    ["Cash", "Credit Card", "Debit Card",
                     "UPI", "Net Banking", "Wallet"] else 0
                )
                new_merchant = st.text_input("Merchant/Vendor", value=str(row["Merchant/Vendor"]))

            update_btn = st.form_submit_button("✅ Update Expense")

            if update_btn:
                st.session_state.data.at[int(index_to_edit), "Date"]           = pd.to_datetime(new_date)
                st.session_state.data.at[int(index_to_edit), "Amount"]         = new_amount
                st.session_state.data.at[int(index_to_edit), "Category"]       = new_category
                st.session_state.data.at[int(index_to_edit), "Description"]    = new_description
                st.session_state.data.at[int(index_to_edit), "Payment Mode"]   = new_payment
                st.session_state.data.at[int(index_to_edit), "Merchant/Vendor"]= new_merchant
                save_data(st.session_state.data)
                st.success("✅ Expense updated successfully!")
                st.rerun()

        st.markdown("---")

        st.subheader("🗑️ Delete an Expense")
        index_to_delete = st.number_input(
            "Enter Row Number to Delete (starts from 0)",
            min_value=0, max_value=len(df) - 1, step=1, key="del_index"
        )

        st.write("**You are about to delete:**")
        st.dataframe(df.iloc[[int(index_to_delete)]], use_container_width=True)

        if st.button("🗑️ Delete Expense"):
            st.session_state.data = df.drop(index=int(index_to_delete)).reset_index(drop=True)
            save_data(st.session_state.data)
            st.success("🗑️ Expense deleted successfully!")
            st.rerun()

# --- 🔍 FILTER DATA ---
if menu == "🔍 Filter Data":
    st.markdown("### 🔍 Filter Data")
    st.markdown("<br>", unsafe_allow_html=True)

    if df.empty:
        st.info("📭 No expenses found. Please add some expenses first.")
    else:
        df["Date"] = pd.to_datetime(df["Date"])

        col1, col2, col3 = st.columns(3)

        with col1:
            min_date = df["Date"].min().date()
            max_date = df["Date"].max().date()
            start_date = st.date_input("From Date", value=min_date)
            end_date   = st.date_input("To Date",   value=max_date)

        with col2:
            categories = ["All"] + sorted(df["Category"].unique().tolist())
            selected_category = st.selectbox("Category", categories)

        with col3:
            payment_modes = ["All"] + sorted(df["Payment Mode"].unique().tolist())
            selected_payment = st.selectbox("Payment Mode", payment_modes)

        min_amt = float(df["Amount"].min())
        max_amt = float(df["Amount"].max())
        amt_range = st.slider("Amount Range (₹)",
                              min_value=min_amt, max_value=max_amt,
                              value=(min_amt, max_amt))

        filtered = df[
            (df["Date"].dt.date >= start_date) &
            (df["Date"].dt.date <= end_date) &
            (df["Amount"] >= amt_range[0]) &
            (df["Amount"] <= amt_range[1])
        ]

        if selected_category != "All":
            filtered = filtered[filtered["Category"] == selected_category]

        if selected_payment != "All":
            filtered = filtered[filtered["Payment Mode"] == selected_payment]

        st.markdown("---")
        st.subheader(f"📋 Results: {len(filtered)} expense(s) found")

        if filtered.empty:
            st.warning("⚠️ No expenses match your filters.")
        else:
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("💰 Total",   f"₹{filtered['Amount'].sum():,.2f}")
            col_b.metric("📊 Average", f"₹{filtered['Amount'].mean():,.2f}")
            col_c.metric("🧾 Count",   len(filtered))

            st.markdown("---")
            st.dataframe(
                filtered[["Date", "Amount", "Category",
                           "Description", "Payment Mode", "Merchant/Vendor"]]
                .reset_index(drop=True),
                use_container_width=True
            )

# --- 📈 INSIGHTS ---
if menu == "📈 Insights":
    st.markdown("### 📈 Insights")
    st.markdown("<br>", unsafe_allow_html=True)

    if df.empty:
        st.info("📭 No expenses found. Please add some expenses first.")
    else:
        df["Date"]  = pd.to_datetime(df["Date"])
        df["Month"] = df["Date"].dt.strftime("%b %Y")
        df["Week"]  = df["Date"].dt.isocalendar().week.astype(str)
        df["Day"]   = df["Date"].dt.day_name()

        st.markdown("---")

        col1, col2, col3 = st.columns(3)

        top_day      = df.groupby("Day")["Amount"].sum().idxmax()
        top_category = df.groupby("Category")["Amount"].sum().idxmax()
        top_merchant = df.groupby("Merchant/Vendor")["Amount"].sum().idxmax()

        col1.metric("📅 Most Spending Day",      top_day)
        col2.metric("🏷️ Top Category",           top_category)
        col3.metric("🏪 Top Merchant",            top_merchant)

        st.markdown("---")

        st.subheader("📅 Spending by Day of Week")
        day_order = ["Monday", "Tuesday", "Wednesday",
                     "Thursday", "Friday", "Saturday", "Sunday"]
        day_df = df.groupby("Day")["Amount"].sum().reindex(day_order).fillna(0)
        st.bar_chart(day_df, use_container_width=True)

        st.markdown("---")

        col_a, col_b = st.columns(2)

        with col_a:
            st.subheader("🗓️ Monthly Spending Trend")
            month_df = (
                df.groupby("Month")["Amount"]
                .sum()
                .reset_index()
                .set_index("Month")
            )
            st.line_chart(month_df, use_container_width=True)

        with col_b:
            st.subheader("💳 Payment Mode Breakdown")
            pay_df = (
                df.groupby("Payment Mode")["Amount"]
                .sum()
                .reset_index()
                .set_index("Payment Mode")
            )
            st.bar_chart(pay_df, use_container_width=True)

        st.markdown("---")

        st.subheader("🔺 Top 5 Highest Expenses")
        top5 = (
            df.nlargest(5, "Amount")
            [["Date", "Amount", "Category", "Description", "Merchant/Vendor"]]
            .reset_index(drop=True)
        )
        top5.index += 1
        top5["Amount"] = top5["Amount"].map("₹{:,.2f}".format)
        st.dataframe(top5, use_container_width=True)

        st.markdown("---")

        st.subheader("📋 Category-wise Summary")
        cat_summary = (
            df.groupby("Category")["Amount"]
            .agg(Total="sum", Average="mean", Count="count")
            .reset_index()
        )
        cat_summary["Total"]   = cat_summary["Total"].map("₹{:,.2f}".format)
        cat_summary["Average"] = cat_summary["Average"].map("₹{:,.2f}".format)
        st.dataframe(cat_summary, use_container_width=True)

# --- 🎯 BUDGET TRACKER ---
if menu == "🎯 Budget Tracker":
    st.markdown("### 🎯 Budget Tracker")
    st.markdown("<br>", unsafe_allow_html=True)

    st.subheader("💰 Set Your Monthly Budget")
    budget = st.number_input("Enter Monthly Budget (₹)",
                              min_value=0.0,
                              value=float(st.session_state.monthly_budget),
                              format="%.2f")

    if st.button("💾 Save Budget"):
        st.session_state.monthly_budget = budget
        st.success(f"✅ Budget set to ₹{budget:,.2f}")

    st.markdown("---")

    if df.empty:
        st.info("📭 No expenses found. Please add some expenses first.")
    elif st.session_state.monthly_budget == 0.0:
        st.warning("⚠️ Please set a monthly budget above.")
    else:
        df["Date"]  = pd.to_datetime(df["Date"])
        df["Month"] = df["Date"].dt.strftime("%b %Y")

        current_month = pd.Timestamp.now().strftime("%b %Y")
        current_df    = df[df["Month"] == current_month]
        spent         = current_df["Amount"].sum()
        remaining     = st.session_state.monthly_budget - spent
        percent       = (spent / st.session_state.monthly_budget) * 100

        col1, col2, col3 = st.columns(3)
        col1.metric("💰 Monthly Budget", f"₹{st.session_state.monthly_budget:,.2f}")
        col2.metric("💸 Spent This Month", f"₹{spent:,.2f}")
        col3.metric("🟢 Remaining",
                    f"₹{remaining:,.2f}",
                    delta=f"{'Over Budget!' if remaining < 0 else 'Under Budget'}")

        st.markdown("---")

        st.subheader(f"📊 Budget Used: {min(percent, 100):.1f}%")
        if percent >= 100:
            st.error(f"🚨 Over Budget by ₹{abs(remaining):,.2f}!")
            st.progress(1.0)
        elif percent >= 80:
            st.warning(f"⚠️ {percent:.1f}% of budget used — Running low!")
            st.progress(percent / 100)
        else:
            st.success(f"✅ {percent:.1f}% of budget used — On track!")
            st.progress(percent / 100)

        st.markdown("---")

        st.subheader("🏷️ This Month - Category Breakdown")
        if current_df.empty:
            st.info("No expenses this month yet.")
        else:
            cat_df = (
                current_df.groupby("Category")["Amount"]
                .sum()
                .reset_index()
                .set_index("Category")
            )
            st.bar_chart(cat_df, use_container_width=True)

        st.markdown("---")

        st.subheader("🗓️ Month-wise Spending vs Budget")
        month_df = df.groupby("Month")["Amount"].sum().reset_index()
        month_df.columns = ["Month", "Spent"]
        month_df["Budget"]    = st.session_state.monthly_budget
        month_df["Remaining"] = month_df["Budget"] - month_df["Spent"]
        month_df["Status"]    = month_df["Remaining"].apply(
            lambda x: "✅ Under" if x >= 0 else "🚨 Over"
        )
        month_df["Spent"]     = month_df["Spent"].map("₹{:,.2f}".format)
        month_df["Budget"]    = month_df["Budget"].map("₹{:,.2f}".format)
        month_df["Remaining"] = month_df["Remaining"].map("₹{:,.2f}".format)
        st.dataframe(month_df, use_container_width=True)

# --- 📂 UPLOAD/DOWNLOAD ---
if menu == "📂 Upload/Download":
    st.markdown("### 📂 Upload / Download")
    st.markdown("<br>", unsafe_allow_html=True)

    st.subheader("⬇️ Download Your Expenses")

    if st.session_state.data.empty:
        st.info("📭 No expenses to download yet.")
    else:
        csv = st.session_state.data.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download as CSV",
            data=csv,
            file_name="expenses.csv",
            mime="text/csv"
        )

    st.markdown("---")

    st.subheader("⬆️ Upload Expenses CSV")
    uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])

    if uploaded_file is not None:
        try:
            uploaded_df = pd.read_csv(uploaded_file)

            required_cols = ["Date", "Amount", "Category",
                             "Description", "Payment Mode", "Merchant/Vendor"]

            if all(col in uploaded_df.columns for col in required_cols):
                uploaded_df["Date"] = pd.to_datetime(uploaded_df["Date"])

                st.success("✅ File uploaded successfully!")
                st.subheader("Preview:")
                st.dataframe(uploaded_df.head(10), use_container_width=True)

                col1, col2 = st.columns(2)

                with col1:
                    if st.button("➕ Append to Existing Data"):
                        st.session_state.data = pd.concat(
                            [st.session_state.data, uploaded_df],
                            ignore_index=True
                        )
                        save_data(st.session_state.data)
                        st.success("✅ Data appended successfully!")
                        st.rerun()

                with col2:
                    if st.button("🔄 Replace Existing Data"):
                        st.session_state.data = uploaded_df
                        save_data(st.session_state.data)
                        st.success("✅ Data replaced successfully!")
                        st.rerun()
            else:
                missing = [c for c in required_cols if c not in uploaded_df.columns]
                st.error(f"❌ Missing columns: {missing}")

        except Exception as e:
            st.error(f"❌ Error reading file: {e}")

    st.markdown("---")

    st.subheader("🗑️ Clear All Data")
    st.warning("⚠️ This will permanently delete all your expense data!")

    if st.button("🗑️ Clear All Expenses"):
        st.session_state.data = pd.DataFrame(
            columns=["Date", "Amount", "Category",
                     "Description", "Payment Mode", "Merchant/Vendor"]
        )
        save_data(st.session_state.data)
        st.success("✅ All data cleared!")
        st.rerun()