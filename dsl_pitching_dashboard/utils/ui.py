import streamlit as st

from .i18n import t

def app_header():
    import os
    col1, col2, col3 = st.columns([1, 6, 1])
    with col1:
        # Braves logo (left side)
        braves_logo_path = "assets/braves_logo.png"
        if os.path.exists(braves_logo_path):
            st.image(braves_logo_path, width=80)
        else:
            # Placeholder if logo not yet added
            st.markdown("<div style='width:80px;height:80px;background:#CE1141;border-radius:50%;display:flex;align-items:center;justify-content:center;color:white;font-weight:900;font-size:24px;'>ATL</div>", unsafe_allow_html=True)
    with col2:
        # Large CLIFFY title in center
        st.markdown(
            "<div style='text-align:center; padding-top:10px; font-size:72px; font-weight:900; letter-spacing:-2px;'>CLIFFY</div>",
            unsafe_allow_html=True,
        )
    with col3:
        # Dominican Republic flag (right side)
        st.image("assets/DR_flag.png", width=80)
    st.markdown("---")

def chip(label: str):
    st.markdown(
        f"<span style='display:inline-block;padding:4px 10px;border-radius:999px;background:#18223a;border:1px solid #243451;margin-right:6px;'>{label}</span>",
        unsafe_allow_html=True,
    )

def pill(label: str, value: str):
    st.markdown(
        f"""
        <div style='display:flex;gap:10px;align-items:center;margin:6px 0;'>
          <div style='padding:6px 10px;background:#18223a;border:1px solid #243451;border-radius:999px;'>{label}</div>
          <div style='font-weight:700;'>{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
