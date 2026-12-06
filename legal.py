# legal.py
# Author: Ashley Marte

import streamlit as st

CONTACT_EMAIL = "ashleymarte@usf.edu"


def show_legal():
    """Show business details, privacy, terms, cookies and accessibility."""
    st.subheader("About")
    st.write(
        "Reade Intelligence is a student capstone project for ISM3232. It is a demo "
        "of a private credit portfolio operations assistant. It uses fictional "
        "sample data only."
    )
    st.write(f"Contact: {CONTACT_EMAIL}")

    with st.expander("Privacy notice"):
        st.markdown(
            "- **What we keep:** the facility ID and new value in a change request, "
            "saved in a database on the computer running this app.\n"
            "- **Sign-up:** your display name and role are kept only while the page "
            "is open. No account is created and no password is stored.\n"
            "- **Chat messages:** held only while the page is open. Refreshing "
            "the page clears them.\n"
            "- **What we do not do:** no accounts, no analytics, no advertising, "
            "and we do not sell or share your information.\n"
            "- **The AI model:** in this course setup it runs on the same computer "
            "as the app.\n"
                        "- **Fonts and images:** every graphic is drawn by the app itself, and "
            "text uses fonts already on your device. Nothing is loaded from other "
            "websites.\n"
            "- **Please do not enter** Social Security numbers, account numbers, "
            "or real borrower or personal information.\n"
            f"- **Questions or deletion requests:** {CONTACT_EMAIL}"
        )

    with st.expander("Terms of use"):
        st.markdown(
            "- This is a classroom demo, provided as is.\n"
            "- It does not give credit, legal, tax or investment advice, and it "
            "does not make lending decisions.\n"
            "- The AI can be wrong. A staff member must approve every change "
            "request on the Staff tab, and nothing changes until they do.\n"
            "- All borrowers, facilities and figures are fictional."
        )

    with st.expander("Cookie notice"):
        st.markdown(
            "This app does not use analytics, advertising or tracking cookies. "
            "Streamlit may set a technical cookie that keeps the page secure and "
            "working. It is strictly necessary, so no cookie consent banner is "
            "needed."
        )

    with st.expander("Accessibility"):
        st.markdown(
            "- Every control can be reached with the Tab key and used with Enter "
            "or Space.\n"
            "- Text and buttons use high-contrast colors.\n"
            "- The app has no images or videos that need alt text.\n"
            f"- Trouble using it? Email {CONTACT_EMAIL}."
        )