import streamlit as st
import pdfplumber
from banks.hdfc import extract_hdfc_summary, combine_summaries

st.set_page_config(page_title="HDFC Statement Analyser", layout="wide")

st.title("🏦 HDFC Bank Statement Analyser")

uploaded_files = st.file_uploader("Upload one or more HDFC statement PDFs", type=["pdf"], accept_multiple_files=True)

if uploaded_files:
    summaries = []

    for i, uploaded_file in enumerate(uploaded_files, start=1):
        st.write(f"📂 Processing **{uploaded_file.name}**...")

        try:
            with pdfplumber.open(uploaded_file) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)

            summary = extract_hdfc_summary(text)
            if summary:
                summaries.append(summary)
                st.success(f"✅ Summary extracted from {uploaded_file.name}")
                st.json(summary)
            else:
                st.error(f"❌ Could not extract summary from {uploaded_file.name}")

        except Exception as e:
            st.error(f"⚠️ Error reading {uploaded_file.name}: {e}")

    # Combine summaries if multiple PDFs uploaded
    if summaries:
        final_summary = combine_summaries(summaries)
        st.subheader("📊 Final Combined Summary")
        st.json(final_summary)

        # Save to Excel
        import pandas as pd
        out_file = "hdfc_summary.xlsx"
        df = pd.DataFrame([final_summary])
        df.to_excel(out_file, index=False)

        with open(out_file, "rb") as f:
            st.download_button("⬇️ Download Summary Excel", f, file_name="hdfc_summary.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
