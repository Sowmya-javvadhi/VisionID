import json
import time
import tempfile
import streamlit as st
from PIL import Image

from ocr_utils import extract_text
from parser import parse_aadhaar_details
from validator import check_image_quality
from document_detector import detect_aadhaar_document
from layout_analyzer import analyze_layout

# -------------------------------------------------------
# Page Configuration
# -------------------------------------------------------

st.set_page_config(
    page_title="VisionID — Document Intelligence",
    page_icon="🪪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------------------------------------------
# Custom Modern UI Styling
# -------------------------------------------------------

st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

    /* Global Typography & Background */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }

    /* Hide standard header artifacts, keep sidebar toggle functional */
    #MainMenu, footer {
        visibility: hidden;
    }
    header[data-testid="stHeader"] {
        background: transparent;
        z-index: 100;
    }

    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
        max-width: 95%;
    }

    /* Hero Branding Header */
    .hero-container {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.12) 0%, rgba(168, 85, 247, 0.08) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.5rem 2rem;
        margin-bottom: 1.5rem;
        backdrop-filter: blur(16px);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
    }

    .hero-title-group {
        display: flex;
        align-items: center;
        gap: 14px;
    }

    .hero-icon {
        font-size: 2.8rem;
        line-height: 1;
        filter: drop-shadow(0 0 12px rgba(129, 140, 248, 0.5));
    }

    .hero-title {
        background: linear-gradient(135deg, #A5B4FC 0%, #C084FC 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }

    .hero-subtitle {
        color: #9CA3AF;
        font-size: 0.95rem;
        margin-top: 6px;
        margin-bottom: 0;
    }

    /* Pipeline Status Indicators */
    .step-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.12);
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        color: #D1D5DB;
    }

    .step-pill-active {
        border-color: #818CF8;
        background: rgba(99, 102, 241, 0.2);
        color: #A5B4FC;
    }

    /* Card Panels */
    .vid-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 14px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(10px);
    }

    /* Field Card Custom Design */
    .field-card {
        background: rgba(255, 255, 255, 0.03);
        border-left: 4px solid #818CF8;
        border-top: 1px solid rgba(255, 255, 255, 0.08);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        padding: 12px 16px;
        border-radius: 8px;
        margin-bottom: 10px;
    }

    .field-label {
        font-size: 0.75rem;
        color: #9CA3AF;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        font-weight: 600;
    }

    .field-value {
        font-size: 1.1rem;
        color: #F3F4F6;
        font-weight: 700;
        margin-top: 2px;
    }

    /* Custom Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        height: 48px !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        box-shadow: 0 4px 14px rgba(99, 102, 241, 0.35) !important;
        transition: all 0.2s ease-in-out !important;
    }

    .stButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.5) !important;
    }

    .stDownloadButton>button {
        background: rgba(255, 255, 255, 0.08) !important;
        color: #E5E7EB !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 10px !important;
        height: 44px !important;
        font-weight: 600 !important;
    }

    .stDownloadButton>button:hover {
        background: rgba(255, 255, 255, 0.15) !important;
        border-color: #818CF8 !important;
        color: #818CF8 !important;
    }

    /* File Uploader Container */
    div[data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.02);
        border: 2px dashed rgba(129, 140, 248, 0.3);
        border-radius: 14px;
        padding: 1rem;
    }

    div[data-testid="stFileUploader"]:hover {
        border-color: rgba(129, 140, 248, 0.6);
    }
</style>
""",
    unsafe_allow_html=True,
)

# -------------------------------------------------------
# Session State Initialization
# -------------------------------------------------------

if "rotation" not in st.session_state:
    st.session_state.rotation = 0
if "extraction_results" not in st.session_state:
    st.session_state.extraction_results = None

# -------------------------------------------------------
# Sidebar Settings
# -------------------------------------------------------

with st.sidebar:
    st.markdown("## 🪪 **VisionID**")
    st.caption("Document OCR & Intelligence Platform")
    st.divider()

    with st.expander("🚧 Current Scope Limitations (Version 1)", expanded=False):
        st.markdown(
            """
        The current version is optimized for standard Aadhaar card images.

        The following inputs require further enhancement:
        * Full-length eAadhaar letter prints
        * Scanned PDF Aadhaar documents
        * Multiple documents in a single image
        * Severely blurred or distorted images
        * Cropped Aadhaar images
        """
        )

    with st.expander("🚀 Future Work (VisionID v2)", expanded=False):
        st.markdown(
            """
        Planned improvements include:

        * Deep Learning-based document detection
        * Layout-aware information extraction
        * Full-length eAadhaar support
        * QR Code extraction and verification
        * Transformer-based OCR models
        * Support for PAN Card, Passport and Driving Licence
        * Cloud deployment and API integration
        """
        )

# -------------------------------------------------------
# Hero Header Banner
# -------------------------------------------------------

st.markdown(
    """
    <div class="hero-container">
        <div class="hero-title-group">
            <span class="hero-icon">🪪</span>
            <div>
                <h1 class="hero-title">VisionID</h1>
                <p class="hero-subtitle">Automated Aadhaar Document Processing & Structured Field Extraction Engine</p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# -------------------------------------------------------
# File Upload Workspace
# -------------------------------------------------------

uploaded_file = st.file_uploader(
    "Drop your Aadhaar Card image here or click to browse",
    type=["jpg", "jpeg", "png"],
    help="Supported formats: JPG, JPEG, PNG (Front side of Aadhaar recommended)",
)

if uploaded_file is None:
    st.session_state.rotation = 0
    st.session_state.extraction_results = None

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.markdown(
            """
            <div class="vid-card">
                <h4 style="color: #A5B4FC; margin-top:0;">📄 Supported Input</h4>
                <p style="color: #9CA3AF; font-size: 0.85rem; margin-bottom: 0;">
                    Optimized for standard <strong>Front-Side Aadhaar Cards</strong> in JPG, JPEG, or PNG formats.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_b:
        st.markdown(
            """
            <div class="vid-card">
                <h4 style="color: #C084FC; margin-top:0;">🧩 Extracted Fields</h4>
                <p style="color: #9CA3AF; font-size: 0.85rem; margin-bottom: 0;">
                    Automatically detects <strong>Legal Name</strong>, <strong>DOB / Year</strong>, <strong>Gender</strong>, and <strong>12-Digit ID</strong>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_c:
        st.markdown(
            """
            <div class="vid-card">
                <h4 style="color: #34D399; margin-top:0;">💡 Optimal Accuracy</h4>
                <p style="color: #9CA3AF; font-size: 0.85rem; margin-bottom: 0;">
                    Ensure clear lighting, minimal glare, and horizontal card orientation for best results.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

else:
    # -------------------------------------------------------
    # Interactive Image Workspace
    # -------------------------------------------------------
    image = Image.open(uploaded_file)

    left_workspace, right_workspace = st.columns([1.1, 1], gap="large")

    with left_workspace:
        st.markdown("### 📷 Document View")

        # Rotation Action Bar
        r1, r2, r3, _ = st.columns([1, 1, 1, 1.5])
        with r1:
            if st.button("↩ Left", key="btn_rot_l"):
                st.session_state.rotation = (st.session_state.rotation - 90) % 360
        with r2:
            if st.button("↪ Right", key="btn_rot_r"):
                st.session_state.rotation = (st.session_state.rotation + 90) % 360
        with r3:
            if st.button("🔄 Reset", key="btn_rot_reset"):
                st.session_state.rotation = 0

        rotated_img = image.rotate(st.session_state.rotation, expand=True)
        st.image(rotated_img, use_container_width=True)

        w, h = rotated_img.size
        st.caption(f"Dimensions: **{w} × {h} px** | Rotation: **{st.session_state.rotation}°**")

    with right_workspace:
        st.markdown("### ⚡ Execution Pipeline")

        st.markdown(
            """
            <div class="vid-card" style="margin-bottom: 1.2rem;">
                <p style="color: #D1D5DB; font-size: 0.9rem; margin: 0;">
                    Click below to trigger the multi-stage OCR pipeline, inspect image layout, and parse structured ID details.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        extract_btn = st.button("🚀 Extract Information", type="primary", use_container_width=True)

        status_placeholder = st.empty()
        progress_bar = st.progress(0)

        # -------------------------------------------------------
        # OCR Pipeline Execution
        # -------------------------------------------------------
        if extract_btn:
            start_time = time.time()

            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp:
                rotated_img.save(temp.name)
                image_path = temp.name

            # Step 1: Quality Check
            status_placeholder.info("🔍 Stage 1/4: Checking image quality & blur...")
            progress_bar.progress(20)
            valid, message = check_image_quality(image_path)

            if not valid:
                status_placeholder.error(f"Quality Check Failed: {message}")
                progress_bar.progress(0)
                st.stop()

            # Step 2: OCR Execution
            status_placeholder.info("🔤 Stage 2/4: Running OCR text extraction...")
            progress_bar.progress(50)
            ocr_results = extract_text(image_path)

            # Step 3: Layout Analysis
            status_placeholder.info("📐 Stage 3/4: Analyzing block coordinates...")
            progress_bar.progress(70)
            layout_blocks = analyze_layout(ocr_results)

            # Step 4: Verification & Parsing
            status_placeholder.info("🛡️ Stage 4/4: Validating Aadhaar document structure...")
            progress_bar.progress(85)
            is_aadhaar, score = detect_aadhaar_document(layout_blocks)

            if not is_aadhaar:
                status_placeholder.error("Document pattern does not match supported Aadhaar formats.")
                progress_bar.progress(0)
                st.stop()

            details = parse_aadhaar_details(layout_blocks)
            elapsed = time.time() - start_time

            progress_bar.progress(100)
            status_placeholder.success(f"Extraction completed in {elapsed:.2f} seconds!")

            # Persist across UI state changes
            st.session_state.extraction_results = {
                "details": details,
                "layout_blocks": layout_blocks,
                "elapsed": elapsed,
                "score": score,
            }

# -------------------------------------------------------
# Extracted Results Dashboard
# -------------------------------------------------------

if st.session_state.extraction_results is not None:
    res = st.session_state.extraction_results
    details = res["details"]
    layout_blocks = res["layout_blocks"]

    st.divider()
    st.markdown("## 📊 Extracted Entity Summary")

    # Display 4 Main Metric Cards
    c1, c2, c3, c4 = st.columns(4)

    fields_data = [
        ("Full Legal Name", details.get("Name"), "👤"),
        ("Date of Birth", details.get("DOB"), "🎂"),
        ("Gender", details.get("Gender"), "🚻"),
        ("Aadhaar ID", details.get("Aadhaar Number"), "🪪"),
    ]

    cols = [c1, c2, c3, c4]
    for col, (label, val, icon) in zip(cols, fields_data):
        with col:
            val_display = val if val else "Not Detected"
            color = "#F3F4F6" if val else "#EF4444"
            st.markdown(
                f"""
                <div class="field-card">
                    <div class="field-label">{icon} {label}</div>
                    <div class="field-value" style="color: {color};">{val_display}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # -------------------------------------------------------
    # Detailed Data Inspection Tabs
    # -------------------------------------------------------
    tab_summary, tab_json, tab_ocr, tab_layout = st.tabs(
        [
            "📋 Field Status",
            "📄 JSON Payload",
            "📝 Raw OCR Stream",
            "📐 Bounding Coordinates",
        ]
    )

    with tab_summary:
        col_summary_l, col_summary_r = st.columns([1, 1], gap="medium")

        with col_summary_l:
            st.markdown("#### Validation Matrix")
            for label, val, icon in fields_data:
                status_tag = (
                    '<span style="background: rgba(16, 185, 129, 0.2); color: #34D399; padding: 4px 10px; border-radius: 6px; font-size: 0.75rem; font-weight: 700;">CONFIRMED</span>'
                    if val
                    else '<span style="background: rgba(239, 68, 68, 0.2); color: #F87171; padding: 4px 10px; border-radius: 6px; font-size: 0.75rem; font-weight: 700;">MISSING</span>'
                )
                st.markdown(
                    f"""
                    <div style="display: flex; justify-content: space-between; align-items: center; padding: 12px 16px; background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 10px; margin-bottom: 8px;">
                        <span style="color: #E5E7EB; font-weight: 600;">{icon} {label}</span>
                        {status_tag}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with col_summary_r:
            st.markdown("#### OCR Metrics")
            if layout_blocks:
                avg_confidence = sum(b["confidence"] for b in layout_blocks) / len(layout_blocks)
                avg_confidence = max(0.0, min(avg_confidence, 1.0))
            else:
                avg_confidence = 0.0

            st.write(f"Average Character Confidence: **{avg_confidence * 100:.1f}%**")
            st.progress(avg_confidence)

            mc1, mc2 = st.columns(2)
            mc1.metric("Text Blocks Found", len(layout_blocks))
            mc2.metric("Processing Time", f"{res['elapsed']:.2f}s")

    with tab_json:
        st.markdown("#### Exportable Structured JSON")
        json_str = json.dumps(details, indent=4)
        st.json(details)

        st.download_button(
            label="📥 Download Structured JSON",
            data=json_str,
            file_name="aadhaar_extracted_data.json",
            mime="application/json",
            use_container_width=True,
        )

    with tab_ocr:
        st.markdown("#### Raw OCR Text Stream")
        raw_lines = [b["text"] for b in layout_blocks] if layout_blocks else []
        st.code("\n".join(raw_lines), language="text")

    with tab_layout:
        st.markdown("#### Bounding Box Coordinates & Confidence")
        if layout_blocks:
            for i, block in enumerate(layout_blocks):
                st.caption(
                    f"**Block {i+1}** | Text: `{block['text']}` | Pos: `(X:{int(block['x'])}, Y:{int(block['y'])})` | Score: `{block['confidence']:.2f}`"
                )

# -------------------------------------------------------
# Footer
# -------------------------------------------------------

st.divider()
st.caption("🪪 **VisionID** • Built with Python, Streamlit, OpenCV & EasyOCR")