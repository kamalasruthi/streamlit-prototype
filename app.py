# app.py
import streamlit as st
import pandas as pd
import duckdb

# ---------------------------
# Role-based access (simple demo)
# ---------------------------
USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "user": {"password": "user123", "role": "user"},
}

# Session state for login
if "auth" not in st.session_state:
    st.session_state.auth = None

def login():
    st.title("🔐 Smart Data Access Platform - Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if username in USERS and USERS[username]["password"] == password:
            st.session_state.auth = USERS[username]["role"]
            st.success(f"Logged in as {st.session_state.auth}")
            st.rerun()
        else:
            st.error("Invalid credentials!")

# ---------------------------
# NLP-to-SQL (stub example)
# ---------------------------
def nlp_to_sql(query: str, table_name: str):
    mapping = {
        "show all data": f"SELECT * FROM {table_name} LIMIT 10",
        "average age": f"SELECT AVG(Age) as avg_age FROM {table_name}",
        "count responses": f"SELECT COUNT(*) as total_responses FROM {table_name}",
    }
    return mapping.get(query.lower(), f"SELECT * FROM {table_name} LIMIT 5")

# ---------------------------
# Main App
# ---------------------------
def main():
    st.title("📊 Smart Data Access Platform")

    # File Upload
    file = st.file_uploader("Upload Survey CSV", type=["csv"])
    if file:
        df = pd.read_csv(file)
        st.write("### Preview of Uploaded Data")
        st.dataframe(df.head())

        table_name = "survey"
        conn = duckdb.connect()
        conn.register(table_name, df)

        # SQL Query Section
        st.subheader("🔎 Run SQL Query")
        sql_query = st.text_area("Enter SQL Query", f"SELECT * FROM {table_name} LIMIT 5")
        if st.button("Run SQL"):
            try:
                result = conn.execute(sql_query).df()
                st.dataframe(result)
            except Exception as e:
                st.error(f"SQL Error: {e}")

        # Natural Language Queries
        st.subheader("💬 Ask in Natural Language")
        nlq = st.text_input("E.g. 'average age', 'count responses'")
        if st.button("Run NL Query"):
            sql = nlp_to_sql(nlq, table_name)
            st.code(sql, language="sql")
            try:
                result = conn.execute(sql).df()
                st.dataframe(result)
            except Exception as e:
                st.error(f"SQL Error: {e}")

        # Visualizations
        st.subheader("📈 Visualization")
        chart_type = st.selectbox("Choose chart type", ["Bar", "Line", "Pie"])
        col = st.selectbox("Select column to visualize", df.columns)

        if chart_type == "Bar":
            st.bar_chart(df[col].value_counts())
        elif chart_type == "Line":
            st.line_chart(df[col].value_counts())
        elif chart_type == "Pie":
            st.write(df[col].value_counts().plot.pie(autopct="%.1f%%"))

# ---------------------------
# Run App
# ---------------------------
if st.session_state.auth is None:
    login()
else:
    main()
