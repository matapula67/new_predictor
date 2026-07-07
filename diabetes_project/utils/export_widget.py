"""
utils/export_widget.py
=======================
Standardised export UI used everywhere the app lets a user download
data: a CSV download button on TOP, and a PDF generate/download button
BELOW it. This guarantees every export area in the app looks and
behaves the same way.
"""

import streamlit as st
from utils.i18n import t


def render_export_section(df, csv_filename: str, pdf_title: str,
                           pdf_subtitle: str = "", key_prefix: str = "exp",
                           pdf_generator=None):
    """
    df            : pandas DataFrame to export as CSV (and, by default, as a
                    simple table PDF too).
    csv_filename  : filename for the CSV download (e.g. "history_x.csv").
    pdf_title     : title printed at the top of the generated PDF.
    pdf_subtitle  : optional subtitle/description line under the title.
    key_prefix    : unique key prefix so multiple export widgets can live
                    on the same page.
    pdf_generator : optional callable() -> bytes for a custom/richer PDF
                    (e.g. the full risk-assessment report). If omitted, a
                    generic table PDF is built straight from `df`.
    """
    # ── 1) CSV button — always on top ─────────────────────────
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        t("download_csv"),
        data=csv_bytes,
        file_name=csv_filename,
        mime="text/csv",
        use_container_width=True,
        key=f"{key_prefix}_csv_btn",
    )

    # ── 2) PDF button — always below ──────────────────────────
    if st.button(t("download_pdf"), use_container_width=True, key=f"{key_prefix}_pdf_gen_btn"):
        with st.spinner(t("generating_pdf")):
            try:
                if pdf_generator is not None:
                    pdf_bytes = pdf_generator()
                else:
                    from utils.pdf_report import generate_table_pdf_report
                    pdf_bytes = generate_table_pdf_report(
                        pdf_title, list(df.columns.astype(str)),
                        df.astype(str).values.tolist(), pdf_subtitle,
                    )
                pdf_filename = csv_filename.rsplit(".", 1)[0] + ".pdf"
                st.download_button(
                    t("click_download_pdf"),
                    data=pdf_bytes,
                    file_name=pdf_filename,
                    mime="application/pdf",
                    use_container_width=True,
                    key=f"{key_prefix}_pdf_dl_btn",
                )
                st.success(t("pdf_ready"))
            except Exception as e:
                st.error(f"PDF error: {e}")
