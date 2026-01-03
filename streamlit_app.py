"""
EBookReaderAgent - Streamlit UI
Modern glassmorphism design with beautiful animations
"""
import streamlit as st
import os
import tempfile
from typing import Optional

from agent import EBookReaderAgent
from config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE, UPLOAD_FOLDER

# Page configuration
st.set_page_config(
    page_title="EBookReaderAgent",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modern Glassmorphism CSS - Fixed Version
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

    /* Global Styles */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        font-family: 'Poppins', sans-serif;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Main Header */
    .main-header {
        font-size: 3.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00d4ff 0%, #7b2cbf 50%, #e040fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        padding: 1.5rem 0;
        animation: glow 2s ease-in-out infinite alternate;
        letter-spacing: -1px;
    }

    @keyframes glow {
        from { filter: drop-shadow(0 0 20px rgba(0, 212, 255, 0.4)); }
        to { filter: drop-shadow(0 0 30px rgba(224, 64, 251, 0.4)); }
    }

    .sub-header {
        font-size: 1.1rem;
        color: rgba(255, 255, 255, 0.8);
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 400;
        letter-spacing: 0.5px;
    }

    /* ============ SIDEBAR FIXES ============ */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%) !important;
        border-right: 1px solid rgba(0, 212, 255, 0.2);
    }

    [data-testid="stSidebar"] > div:first-child {
        background: transparent !important;
    }

    /* Sidebar Headers */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #00d4ff !important;
        font-weight: 600 !important;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid rgba(0, 212, 255, 0.3);
        margin-bottom: 1rem;
    }

    /* Sidebar Text */
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label {
        color: #ffffff !important;
        font-weight: 400;
    }

    [data-testid="stSidebar"] strong {
        color: #00d4ff !important;
    }

    /* ============ DROPDOWN / SELECTBOX FIXES ============ */
    /* Selectbox container */
    [data-testid="stSidebar"] .stSelectbox > div > div {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(0, 212, 255, 0.3) !important;
        border-radius: 10px !important;
    }

    /* Selectbox selected value text */
    [data-testid="stSidebar"] .stSelectbox > div > div > div {
        color: #ffffff !important;
        font-weight: 500 !important;
    }

    /* Dropdown menu */
    [data-baseweb="popover"] {
        background: #1a1a2e !important;
        border: 1px solid rgba(0, 212, 255, 0.3) !important;
        border-radius: 10px !important;
    }

    /* Dropdown menu items */
    [data-baseweb="menu"] {
        background: #1a1a2e !important;
    }

    [data-baseweb="menu"] li {
        color: #ffffff !important;
        background: transparent !important;
    }

    [data-baseweb="menu"] li:hover {
        background: rgba(0, 212, 255, 0.2) !important;
        color: #00d4ff !important;
    }

    /* Selected option in dropdown */
    [data-baseweb="menu"] li[aria-selected="true"] {
        background: rgba(0, 212, 255, 0.3) !important;
        color: #00d4ff !important;
    }

    /* Main content selectbox */
    .stSelectbox > div > div {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(0, 212, 255, 0.3) !important;
        border-radius: 10px !important;
        color: #ffffff !important;
    }

    .stSelectbox > div > div > div {
        color: #ffffff !important;
    }

    /* Selectbox label */
    .stSelectbox > label {
        color: #ffffff !important;
        font-weight: 500 !important;
    }

    /* ============ FILE UPLOADER ============ */
    [data-testid="stFileUploader"] {
        background: rgba(0, 212, 255, 0.05) !important;
        border: 2px dashed rgba(0, 212, 255, 0.4) !important;
        border-radius: 15px !important;
        padding: 1.5rem !important;
    }

    [data-testid="stFileUploader"]:hover {
        border-color: #00d4ff !important;
        background: rgba(0, 212, 255, 0.1) !important;
    }

    [data-testid="stFileUploader"] label {
        color: #ffffff !important;
    }

    [data-testid="stFileUploader"] p,
    [data-testid="stFileUploader"] span {
        color: rgba(255, 255, 255, 0.8) !important;
    }

    /* ============ INPUT FIELDS ============ */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(0, 212, 255, 0.3) !important;
        border-radius: 10px !important;
        color: #ffffff !important;
        padding: 0.8rem 1rem !important;
    }

    .stTextInput > div > div > input:focus {
        border-color: #00d4ff !important;
        box-shadow: 0 0 15px rgba(0, 212, 255, 0.3) !important;
    }

    .stTextInput > div > div > input::placeholder {
        color: rgba(255, 255, 255, 0.5) !important;
    }

    .stTextInput > label {
        color: #ffffff !important;
    }

    /* Text Area */
    .stTextArea > div > div > textarea {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(0, 212, 255, 0.3) !important;
        border-radius: 10px !important;
        color: #ffffff !important;
        padding: 0.8rem 1rem !important;
    }

    .stTextArea > div > div > textarea:focus {
        border-color: #00d4ff !important;
        box-shadow: 0 0 15px rgba(0, 212, 255, 0.3) !important;
    }

    .stTextArea > label {
        color: #ffffff !important;
    }

    /* ============ BUTTONS ============ */
    .stButton > button {
        background: linear-gradient(135deg, #00d4ff 0%, #7b2cbf 100%) !important;
        color: white !important;
        border: none !important;
        padding: 0.8rem 2rem !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(0, 212, 255, 0.3) !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0, 212, 255, 0.5) !important;
        background: linear-gradient(135deg, #7b2cbf 0%, #00d4ff 100%) !important;
    }

    /* Download Button */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #00b894 0%, #00cec9 100%) !important;
        color: white !important;
        border: none !important;
        padding: 0.8rem 2rem !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 15px rgba(0, 184, 148, 0.3) !important;
    }

    .stDownloadButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0, 206, 201, 0.5) !important;
    }

    /* ============ TABS ============ */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255, 255, 255, 0.05) !important;
        border-radius: 15px !important;
        padding: 0.5rem !important;
        gap: 0.5rem !important;
    }

    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        color: rgba(255, 255, 255, 0.7) !important;
        border-radius: 10px !important;
        padding: 0.8rem 1.2rem !important;
        font-weight: 500 !important;
    }

    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(0, 212, 255, 0.1) !important;
        color: #ffffff !important;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #00d4ff 0%, #7b2cbf 100%) !important;
        color: #ffffff !important;
        box-shadow: 0 4px 15px rgba(0, 212, 255, 0.3) !important;
    }

    /* ============ METRICS ============ */
    [data-testid="stMetric"] {
        background: rgba(0, 212, 255, 0.1) !important;
        border-radius: 12px !important;
        padding: 1rem !important;
        border: 1px solid rgba(0, 212, 255, 0.2) !important;
    }

    [data-testid="stMetricLabel"] {
        color: rgba(255, 255, 255, 0.7) !important;
    }

    [data-testid="stMetricValue"] {
        color: #00d4ff !important;
        font-weight: 700 !important;
    }

    /* ============ SLIDER ============ */
    .stSlider > div > div > div > div {
        background: linear-gradient(135deg, #00d4ff 0%, #7b2cbf 100%) !important;
    }

    .stSlider > label {
        color: #ffffff !important;
    }

    .stSlider [data-baseweb="slider"] div {
        color: #ffffff !important;
    }

    /* ============ CHECKBOX ============ */
    .stCheckbox > label {
        color: #ffffff !important;
    }

    .stCheckbox > label > span {
        color: rgba(255, 255, 255, 0.9) !important;
    }

    /* ============ EXPANDER ============ */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.05) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(0, 212, 255, 0.2) !important;
        color: #ffffff !important;
        font-weight: 500 !important;
    }

    .streamlit-expanderHeader:hover {
        background: rgba(0, 212, 255, 0.1) !important;
        border-color: #00d4ff !important;
    }

    .streamlit-expanderContent {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(0, 212, 255, 0.1) !important;
        border-top: none !important;
        border-radius: 0 0 12px 12px !important;
    }

    /* ============ DIVIDER ============ */
    hr {
        border: none !important;
        height: 1px !important;
        background: linear-gradient(90deg, transparent, rgba(0, 212, 255, 0.5), transparent) !important;
        margin: 2rem 0 !important;
    }

    /* ============ MARKDOWN TEXT ============ */
    .stMarkdown {
        color: rgba(255, 255, 255, 0.9) !important;
    }

    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
        color: #ffffff !important;
        font-weight: 600 !important;
    }

    .stMarkdown p {
        color: rgba(255, 255, 255, 0.85) !important;
        line-height: 1.7 !important;
    }

    .stMarkdown ul, .stMarkdown ol {
        color: rgba(255, 255, 255, 0.85) !important;
    }

    .stMarkdown strong {
        color: #00d4ff !important;
    }

    /* ============ ALERTS ============ */
    .stSuccess {
        background: rgba(0, 184, 148, 0.2) !important;
        border: 1px solid rgba(0, 184, 148, 0.4) !important;
        border-radius: 12px !important;
        color: #00b894 !important;
    }

    .stError {
        background: rgba(255, 107, 107, 0.2) !important;
        border: 1px solid rgba(255, 107, 107, 0.4) !important;
        border-radius: 12px !important;
    }

    .stWarning {
        background: rgba(253, 203, 110, 0.2) !important;
        border: 1px solid rgba(253, 203, 110, 0.4) !important;
        border-radius: 12px !important;
    }

    .stInfo {
        background: rgba(0, 212, 255, 0.2) !important;
        border: 1px solid rgba(0, 212, 255, 0.4) !important;
        border-radius: 12px !important;
    }

    /* ============ SPINNER ============ */
    .stSpinner > div {
        border-top-color: #00d4ff !important;
    }

    /* ============ FEATURE CARDS ============ */
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
        gap: 1.5rem;
        padding: 1rem 0;
    }

    .feature-card {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.08) 0%, rgba(123, 44, 191, 0.08) 100%);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 1px solid rgba(0, 212, 255, 0.2);
        padding: 2rem;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }

    .feature-card:hover {
        transform: translateY(-10px) scale(1.02);
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.15) 0%, rgba(123, 44, 191, 0.15) 100%);
        border-color: #00d4ff;
        box-shadow: 0 20px 40px rgba(0, 212, 255, 0.2);
    }

    .feature-icon {
        font-size: 3.5rem;
        margin-bottom: 1rem;
        display: block;
        animation: float 3s ease-in-out infinite;
    }

    @keyframes float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }

    .feature-card h3 {
        color: #ffffff;
        font-size: 1.2rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }

    .feature-card p {
        color: rgba(255, 255, 255, 0.7);
        font-size: 0.9rem;
        line-height: 1.5;
    }

    /* ============ WELCOME SECTION ============ */
    .welcome-container {
        text-align: center;
        padding: 3rem 2rem;
    }

    .welcome-title {
        font-size: 2.5rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 1rem;
    }

    .welcome-subtitle {
        font-size: 1.1rem;
        color: rgba(255, 255, 255, 0.7);
        margin-bottom: 3rem;
        max-width: 600px;
        margin-left: auto;
        margin-right: auto;
    }

    /* ============ INFO CARDS ============ */
    .info-card {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(123, 44, 191, 0.1) 100%);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin: 0.8rem 0;
        border: 1px solid rgba(0, 212, 255, 0.2);
    }

    .info-card .label {
        color: rgba(255, 255, 255, 0.6);
        font-size: 0.8rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .info-card .value {
        color: #ffffff;
        font-size: 1.1rem;
        font-weight: 600;
        margin-top: 0.3rem;
    }

    /* ============ RESULTS SECTION ============ */
    .results-header h3 {
        background: linear-gradient(135deg, #00d4ff 0%, #7b2cbf 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 1rem;
    }

    /* ============ SCROLLBAR ============ */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }

    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #00d4ff, #7b2cbf);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #7b2cbf, #00d4ff);
    }

    /* ============ ANIMATED BACKGROUND ============ */
    .bg-animation {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: -1;
        overflow: hidden;
    }

    .bg-animation::before,
    .bg-animation::after {
        content: '';
        position: absolute;
        border-radius: 50%;
        filter: blur(80px);
        opacity: 0.3;
        animation: pulse 8s ease-in-out infinite;
    }

    .bg-animation::before {
        width: 500px;
        height: 500px;
        background: linear-gradient(135deg, #00d4ff, #7b2cbf);
        top: -200px;
        right: -200px;
    }

    .bg-animation::after {
        width: 400px;
        height: 400px;
        background: linear-gradient(135deg, #e040fb, #00d4ff);
        bottom: -150px;
        left: -150px;
        animation-delay: -4s;
    }

    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 0.3; }
        50% { transform: scale(1.1); opacity: 0.4; }
    }

    /* ============ HERO SECTION ============ */
    .hero-section {
        text-align: center;
        padding: 4rem 1rem 3rem;
        position: relative;
        overflow: hidden;
    }

    .hero-glow {
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 600px;
        height: 600px;
        background: radial-gradient(circle, rgba(0, 212, 255, 0.15) 0%, rgba(123, 44, 191, 0.1) 40%, transparent 70%);
        pointer-events: none;
        animation: pulseGlow 4s ease-in-out infinite;
    }

    @keyframes pulseGlow {
        0%, 100% { transform: translate(-50%, -50%) scale(1); opacity: 0.8; }
        50% { transform: translate(-50%, -50%) scale(1.2); opacity: 1; }
    }

    .hero-content {
        position: relative;
        z-index: 1;
    }

    .hero-icon-container {
        position: relative;
        width: 120px;
        height: 120px;
        margin: 0 auto 2rem;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .hero-icon-ring {
        position: absolute;
        border: 2px solid rgba(0, 212, 255, 0.3);
        border-radius: 50%;
        animation: ringPulse 3s ease-in-out infinite;
    }

    .hero-icon-ring:first-child {
        width: 100%;
        height: 100%;
    }

    .hero-icon-ring.ring-2 {
        width: 140%;
        height: 140%;
        border-color: rgba(123, 44, 191, 0.2);
        animation-delay: 0.5s;
    }

    .hero-icon-ring.ring-3 {
        width: 180%;
        height: 180%;
        border-color: rgba(224, 64, 251, 0.1);
        animation-delay: 1s;
    }

    @keyframes ringPulse {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.1); opacity: 0.5; }
    }

    .hero-book-icon {
        width: 60px;
        height: 60px;
        animation: floatIcon 3s ease-in-out infinite;
    }

    @keyframes floatIcon {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-8px); }
    }

    .hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.15) 0%, rgba(123, 44, 191, 0.15) 100%);
        border: 1px solid rgba(0, 212, 255, 0.3);
        border-radius: 50px;
        padding: 0.5rem 1.2rem;
        font-size: 0.85rem;
        color: #00d4ff;
        margin-bottom: 1.5rem;
        animation: fadeInDown 0.6s ease;
    }

    .badge-icon {
        font-size: 1rem;
    }

    @keyframes fadeInDown {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .hero-title {
        font-size: 3.5rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.2;
        margin-bottom: 1.5rem;
        animation: fadeInUp 0.8s ease;
    }

    .gradient-text {
        background: linear-gradient(135deg, #00d4ff 0%, #7b2cbf 50%, #e040fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .hero-description {
        font-size: 1.15rem;
        color: rgba(255, 255, 255, 0.7);
        max-width: 550px;
        margin: 0 auto 2rem;
        line-height: 1.8;
        animation: fadeInUp 1s ease;
    }

    .hero-cta {
        display: inline-flex;
        align-items: center;
        gap: 0.8rem;
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(123, 44, 191, 0.1) 100%);
        border: 1px solid rgba(0, 212, 255, 0.3);
        border-radius: 50px;
        padding: 0.8rem 1.5rem;
        margin-bottom: 3rem;
        animation: fadeInUp 1.1s ease;
    }

    .cta-arrow {
        width: 32px;
        height: 32px;
        background: linear-gradient(135deg, #00d4ff, #7b2cbf);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        animation: bounceRight 1.5s ease-in-out infinite;
    }

    .cta-arrow svg {
        color: white;
        width: 16px;
        height: 16px;
    }

    @keyframes bounceRight {
        0%, 100% { transform: translateX(0); }
        50% { transform: translateX(5px); }
    }

    .hero-cta span {
        color: rgba(255, 255, 255, 0.8);
        font-size: 0.95rem;
        font-weight: 500;
    }

    .hero-stats {
        display: flex;
        justify-content: center;
        align-items: stretch;
        gap: 1.5rem;
        flex-wrap: wrap;
        animation: fadeInUp 1.2s ease;
    }

    .stat-card {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.08) 0%, rgba(123, 44, 191, 0.08) 100%);
        border: 1px solid rgba(0, 212, 255, 0.2);
        border-radius: 16px;
        padding: 1.2rem 1.8rem;
        display: flex;
        align-items: center;
        gap: 1rem;
        transition: all 0.3s ease;
    }

    .stat-card:hover {
        transform: translateY(-5px);
        border-color: #00d4ff;
        box-shadow: 0 10px 30px rgba(0, 212, 255, 0.15);
    }

    .stat-icon {
        width: 50px;
        height: 50px;
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.15) 0%, rgba(123, 44, 191, 0.15) 100%);
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #00d4ff;
    }

    .stat-info {
        text-align: left;
    }

    .stat-number {
        font-size: 1.1rem;
        font-weight: 700;
        color: #ffffff;
        line-height: 1.2;
    }

    .stat-label {
        font-size: 0.8rem;
        color: rgba(255, 255, 255, 0.5);
        margin-top: 0.2rem;
    }

    /* ============ SECTION HEADER ============ */
    .section-header {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 1.5rem;
        margin: 4rem 0 0.5rem;
    }

    .section-header h2 {
        font-size: 1.8rem;
        font-weight: 700;
        color: #ffffff;
        white-space: nowrap;
    }

    .section-line {
        flex: 1;
        max-width: 100px;
        height: 2px;
        background: linear-gradient(90deg, transparent, rgba(0, 212, 255, 0.5));
    }

    .section-line:last-child {
        background: linear-gradient(90deg, rgba(0, 212, 255, 0.5), transparent);
    }

    .section-subtitle {
        text-align: center;
        color: rgba(255, 255, 255, 0.6);
        font-size: 1rem;
        margin-bottom: 2rem;
    }

    /* ============ IMPROVED FEATURE CARDS ============ */
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 1.5rem;
        padding: 1rem 0;
    }

    .feature-card {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.05) 0%, rgba(123, 44, 191, 0.05) 100%);
        backdrop-filter: blur(10px);
        border-radius: 24px;
        border: 1px solid rgba(0, 212, 255, 0.15);
        padding: 2rem;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        overflow: hidden;
    }

    .feature-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #00d4ff, #7b2cbf, #e040fb);
        opacity: 0;
        transition: opacity 0.3s ease;
    }

    .feature-card:hover {
        transform: translateY(-10px);
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(123, 44, 191, 0.1) 100%);
        border-color: rgba(0, 212, 255, 0.4);
        box-shadow: 0 25px 50px rgba(0, 212, 255, 0.15);
    }

    .feature-card:hover::before {
        opacity: 1;
    }

    .feature-icon-wrapper {
        width: 70px;
        height: 70px;
        margin: 0 auto 1.5rem;
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(123, 44, 191, 0.1) 100%);
        border-radius: 18px;
        display: flex;
        align-items: center;
        justify-content: center;
        border: 1px solid rgba(0, 212, 255, 0.2);
        transition: all 0.3s ease;
        color: #00d4ff;
    }

    .feature-card:hover .feature-icon-wrapper {
        transform: scale(1.1);
        background: linear-gradient(135deg, #00d4ff 0%, #7b2cbf 100%);
        border-color: transparent;
        color: #ffffff;
        box-shadow: 0 10px 30px rgba(0, 212, 255, 0.3);
    }

    .feature-icon-wrapper svg {
        transition: all 0.3s ease;
    }

    .feature-card h3 {
        color: #ffffff;
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: 0.75rem;
    }

    .feature-card p {
        color: rgba(255, 255, 255, 0.65);
        font-size: 0.95rem;
        line-height: 1.6;
        margin-bottom: 1rem;
    }

    .feature-tag {
        display: inline-block;
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.2) 0%, rgba(123, 44, 191, 0.2) 100%);
        color: #00d4ff;
        font-size: 0.75rem;
        font-weight: 600;
        padding: 0.4rem 1rem;
        border-radius: 50px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* ============ HOW IT WORKS ============ */
    .how-it-works {
        margin: 4rem 0 3rem;
        padding: 3rem 1rem;
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.03) 0%, rgba(123, 44, 191, 0.03) 100%);
        border-radius: 30px;
        border: 1px solid rgba(0, 212, 255, 0.1);
    }

    .steps-container {
        display: flex;
        justify-content: center;
        align-items: stretch;
        gap: 0;
        flex-wrap: wrap;
        padding: 1rem;
        max-width: 900px;
        margin: 0 auto;
    }

    .step-card {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.05) 0%, rgba(123, 44, 191, 0.05) 100%);
        border: 1px solid rgba(0, 212, 255, 0.15);
        border-radius: 20px;
        padding: 2rem 1.5rem;
        text-align: center;
        flex: 1;
        min-width: 200px;
        max-width: 250px;
        transition: all 0.3s ease;
    }

    .step-card:hover {
        transform: translateY(-8px);
        border-color: #00d4ff;
        box-shadow: 0 20px 40px rgba(0, 212, 255, 0.15);
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(123, 44, 191, 0.1) 100%);
    }

    .step-icon {
        width: 60px;
        height: 60px;
        margin: 0 auto 1rem;
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(123, 44, 191, 0.1) 100%);
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #00d4ff;
        transition: all 0.3s ease;
    }

    .step-card:hover .step-icon {
        background: linear-gradient(135deg, #00d4ff 0%, #7b2cbf 100%);
        color: #ffffff;
        transform: scale(1.1);
    }

    .step-icon-emoji {
        width: 70px;
        height: 70px;
        margin: 0 auto 1.2rem;
        background: linear-gradient(135deg, #00d4ff 0%, #7b2cbf 100%);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.8rem;
        font-weight: 800;
        color: #ffffff;
        box-shadow: 0 10px 30px rgba(0, 212, 255, 0.3);
        transition: all 0.3s ease;
    }

    .step-card:hover .step-icon-emoji {
        transform: scale(1.1);
        box-shadow: 0 15px 40px rgba(0, 212, 255, 0.4);
    }

    .step-number {
        font-size: 1rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00d4ff, #7b2cbf);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1;
        margin-bottom: 0.8rem;
        letter-spacing: 2px;
    }

    .step-card h4 {
        color: #ffffff;
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }

    .step-card p {
        color: rgba(255, 255, 255, 0.6);
        font-size: 0.85rem;
        line-height: 1.5;
    }

    .step-connector {
        display: flex;
        align-items: center;
        padding: 0 0.5rem;
    }

    .connector-line {
        width: 30px;
        height: 2px;
        background: linear-gradient(90deg, #00d4ff, #7b2cbf);
        opacity: 0.5;
    }

    .connector-dot {
        width: 8px;
        height: 8px;
        background: #00d4ff;
        border-radius: 50%;
        margin-left: -1px;
    }

    @media (max-width: 768px) {
        .step-connector {
            transform: rotate(90deg);
            padding: 0.5rem 0;
        }
        .steps-container {
            flex-direction: column;
            align-items: center;
        }
        .step-card {
            max-width: 100%;
        }
    }

    /* ============ FOOTER SECTION ============ */
    .footer-section {
        margin-top: 2rem;
        padding: 3rem 0;
        border-top: 1px solid rgba(0, 212, 255, 0.1);
    }

    .footer-content {
        text-align: center;
    }

    .footer-logo-wrapper {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.8rem;
        margin-bottom: 0.8rem;
    }

    .footer-logo-icon {
        opacity: 0.9;
    }

    .footer-logo {
        font-size: 1.4rem;
        font-weight: 700;
        background: linear-gradient(135deg, #ffffff 0%, rgba(255,255,255,0.8) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .footer-tagline {
        color: rgba(255, 255, 255, 0.5);
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
    }

    .footer-credits {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 0.5rem;
        font-size: 1rem;
        color: rgba(255, 255, 255, 0.6);
        margin-bottom: 1rem;
    }

    .heart {
        color: #ff6b6b;
        font-size: 1.2rem;
        animation: heartbeat 1.5s ease infinite;
    }

    @keyframes heartbeat {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.2); }
    }

    .author-name {
        background: linear-gradient(135deg, #00d4ff 0%, #e040fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
        font-size: 1.1rem;
    }

    .footer-badge {
        display: inline-block;
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(123, 44, 191, 0.1) 100%);
        border: 1px solid rgba(0, 212, 255, 0.2);
        color: rgba(255, 255, 255, 0.6);
        font-size: 0.8rem;
        padding: 0.5rem 1.2rem;
        border-radius: 50px;
        margin-top: 0.5rem;
    }

    /* ============ RESPONSIVE ============ */
    @media (max-width: 768px) {
        .hero-title {
            font-size: 2.5rem;
        }
        .hero-description {
            font-size: 1rem;
        }
        .hero-stats {
            gap: 1.5rem;
        }
        .stat-divider {
            display: none;
        }
        .feature-grid {
            grid-template-columns: 1fr;
        }
    }
</style>

<div class="bg-animation"></div>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables"""
    if 'agent' not in st.session_state:
        st.session_state.agent = None
    if 'book_loaded' not in st.session_state:
        st.session_state.book_loaded = False
    if 'book_info' not in st.session_state:
        st.session_state.book_info = None
    if 'current_result' not in st.session_state:
        st.session_state.current_result = None
    if 'llm_provider' not in st.session_state:
        st.session_state.llm_provider = 'openai'
    if 'last_uploaded_file' not in st.session_state:
        st.session_state.last_uploaded_file = None


def load_book(file_path: str) -> bool:
    """Load a book into the agent"""
    try:
        st.session_state.agent = EBookReaderAgent(
            llm_provider=st.session_state.llm_provider
        )
        result = st.session_state.agent.load_book(file_path)

        if result['success']:
            st.session_state.book_loaded = True
            info_result = st.session_state.agent.get_book_info()
            if info_result['success']:
                st.session_state.book_info = info_result['info']
            return True
        else:
            st.error(f"Failed to load book: {result['error']}")
            return False
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return False


def main():
    """Main Streamlit application"""
    init_session_state()

    # Header
    st.markdown('<div class="main-header">EBookReaderAgent</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">AI-Powered eBook Analyzer • Transform how you read and understand books</div>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ Settings")

        # LLM Provider selection
        llm_provider = st.selectbox(
            "🤖 AI Provider",
            options=['openai', 'gemini'],
            index=0 if st.session_state.llm_provider == 'openai' else 1
        )
        if llm_provider != st.session_state.llm_provider:
            st.session_state.llm_provider = llm_provider
            if st.session_state.agent:
                st.session_state.agent.set_llm_provider(llm_provider)

        st.markdown("---")

        # File upload
        st.markdown("## 📤 Upload Book")

        uploaded_file = st.file_uploader(
            "Drop PDF or ePub file here",
            type=['pdf', 'epub'],
            help="Upload a PDF or ePub file (max 50MB)"
        )

        # URL input
        st.markdown("**Or enter URL:**")
        url_input = st.text_input(
            "Book URL",
            placeholder="https://example.com/book.pdf",
            label_visibility="collapsed"
        )

        if st.button("🔗 Load from URL", disabled=not url_input, use_container_width=True):
            with st.spinner("Downloading and loading book..."):
                if load_book(url_input):
                    st.rerun()
                else:
                    st.error("Failed to load book from URL")

        # Handle file upload
        if uploaded_file:
            # Check if this file was already processed
            if 'last_uploaded_file' not in st.session_state or st.session_state.last_uploaded_file != uploaded_file.name:
                # Save to temp file
                os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                temp_path = os.path.join(UPLOAD_FOLDER, uploaded_file.name)

                with open(temp_path, 'wb') as f:
                    f.write(uploaded_file.getbuffer())

                with st.spinner("Loading book..."):
                    if load_book(temp_path):
                        st.session_state.last_uploaded_file = uploaded_file.name
                        st.rerun()
                    else:
                        st.error("Failed to load book")

        # Book info in sidebar
        if st.session_state.book_loaded and st.session_state.book_info:
            st.markdown("---")
            st.markdown("## 📖 Book Info")
            info = st.session_state.book_info

            st.markdown(f"""
            <div class="info-card">
                <div class="label">Title</div>
                <div class="value">{info['title']}</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class="info-card">
                <div class="label">Author</div>
                <div class="value">{info['author']}</div>
            </div>
            """, unsafe_allow_html=True)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("📄 Pages", info['total_pages'])
                st.metric("📑 Chapters", info['num_chapters'])
            with col2:
                st.metric("📝 Words", f"{info['total_words']:,}")
                st.metric("⏱️ Time", info['reading_time'])

    # Main content area
    if not st.session_state.book_loaded:
        # Modern Hero Section
        st.markdown("""
        <div class="hero-section">
            <div class="hero-glow"></div>
            <div class="hero-content">
                <div class="hero-icon-container">
                    <div class="hero-icon-ring"></div>
                    <div class="hero-icon-ring ring-2"></div>
                    <div class="hero-icon-ring ring-3"></div>
                    <svg class="hero-book-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M4 19.5C4 18.837 4.26339 18.2011 4.73223 17.7322C5.20107 17.2634 5.83696 17 6.5 17H20" stroke="url(#gradient1)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M6.5 2H20V22H6.5C5.83696 22 5.20107 21.7366 4.73223 21.2678C4.26339 20.7989 4 20.163 4 19.5V4.5C4 3.83696 4.26339 3.20107 4.73223 2.73223C5.20107 2.26339 5.83696 2 6.5 2Z" stroke="url(#gradient1)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M8 6H16M8 10H16M8 14H12" stroke="url(#gradient2)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <defs>
                            <linearGradient id="gradient1" x1="4" y1="2" x2="20" y2="22" gradientUnits="userSpaceOnUse">
                                <stop stop-color="#00d4ff"/>
                                <stop offset="1" stop-color="#7b2cbf"/>
                            </linearGradient>
                            <linearGradient id="gradient2" x1="8" y1="6" x2="16" y2="14" gradientUnits="userSpaceOnUse">
                                <stop stop-color="#00d4ff"/>
                                <stop offset="1" stop-color="#e040fb"/>
                            </linearGradient>
                        </defs>
                    </svg>
                </div>
                <h1 class="hero-title">
                    Read Smarter,<br>
                    <span class="gradient-text">Not Harder</span>
                </h1>
                <p class="hero-description">
                    Transform your reading experience with AI-powered book analysis.
                    Get instant summaries, key insights, memorable quotes, and answers to your questions.
                </p>
                <div class="hero-cta">
                    <div class="cta-arrow">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                            <path d="M5 12H19M19 12L12 5M19 12L12 19" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </div>
                    <span>Upload a book from the sidebar to get started</span>
                </div>
            </div>
            <div class="hero-stats">
                <div class="stat-card">
                    <div class="stat-icon">
                        <svg width="28" height="28" viewBox="0 0 24 24" fill="none">
                            <path d="M14 2H6C5.46957 2 4.96086 2.21071 4.58579 2.58579C4.21071 2.96086 4 3.46957 4 4V20C4 20.5304 4.21071 21.0391 4.58579 21.4142C4.96086 21.7893 5.46957 22 6 22H18C18.5304 22 19.0391 21.7893 19.4142 21.4142C19.7893 21.0391 20 20.5304 20 20V8L14 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <path d="M14 2V8H20" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </div>
                    <div class="stat-info">
                        <div class="stat-number">PDF & ePub</div>
                        <div class="stat-label">Format Support</div>
                    </div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">
                        <svg width="28" height="28" viewBox="0 0 24 24" fill="none">
                            <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </div>
                    <div class="stat-info">
                        <div class="stat-number">GPT-4 & Gemini</div>
                        <div class="stat-label">AI Models</div>
                    </div>
                </div>
                <div class="stat-card">
                    <div class="stat-icon">
                        <svg width="28" height="28" viewBox="0 0 24 24" fill="none">
                            <path d="M22 11.08V12C21.9988 14.1564 21.3005 16.2547 20.0093 17.9818C18.7182 19.709 16.9033 20.9725 14.8354 21.5839C12.7674 22.1953 10.5573 22.1219 8.53447 21.3746C6.51168 20.6273 4.78465 19.2461 3.61096 17.4371C2.43727 15.628 1.87979 13.4881 2.02168 11.3363C2.16356 9.18455 2.99721 7.13631 4.39828 5.49706C5.79935 3.85781 7.69279 2.71537 9.79619 2.24013C11.8996 1.7649 14.1003 1.98232 16.07 2.85999" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <path d="M22 4L12 14.01L9 11.01" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </div>
                    <div class="stat-info">
                        <div class="stat-number">5+ Features</div>
                        <div class="stat-label">Analysis Types</div>
                    </div>
                </div>
            </div>
        </div>

        <div class="section-header">
            <div class="section-line"></div>
            <h2>Powerful Features</h2>
            <div class="section-line"></div>
        </div>
        <p class="section-subtitle">Everything you need to understand any book faster</p>

        <div class="feature-grid">
            <div class="feature-card" style="animation-delay: 0.1s;">
                <div class="feature-icon-wrapper">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
                        <path d="M14 2H6C5.46957 2 4.96086 2.21071 4.58579 2.58579C4.21071 2.96086 4 3.46957 4 4V20C4 20.5304 4.21071 21.0391 4.58579 21.4142C4.96086 21.7893 5.46957 22 6 22H18C18.5304 22 19.0391 21.7893 19.4142 21.4142C19.7893 21.0391 20 20.5304 20 20V8L14 2Z" stroke="currentColor" stroke-width="2"/>
                        <path d="M14 2V8H20M16 13H8M16 17H8M10 9H8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                </div>
                <h3>Multi-Format Support</h3>
                <p>Seamlessly parse and analyze both PDF and ePub formats with high accuracy</p>
                <div class="feature-tag">Supported</div>
            </div>
            <div class="feature-card" style="animation-delay: 0.2s;">
                <div class="feature-icon-wrapper">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
                        <path d="M12 2C6.48 2 2 6.48 2 12C2 17.52 6.48 22 12 22C17.52 22 22 17.52 22 12C22 6.48 17.52 2 12 2Z" stroke="currentColor" stroke-width="2"/>
                        <path d="M8 12H16M12 16V8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                        <circle cx="12" cy="12" r="3" stroke="currentColor" stroke-width="2"/>
                    </svg>
                </div>
                <h3>AI Summaries</h3>
                <p>Get intelligent chapter-wise summaries powered by GPT-4 or Gemini</p>
                <div class="feature-tag">AI Powered</div>
            </div>
            <div class="feature-card" style="animation-delay: 0.3s;">
                <div class="feature-icon-wrapper">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
                        <path d="M12 2V6M12 18V22M4.93 4.93L7.76 7.76M16.24 16.24L19.07 19.07M2 12H6M18 12H22M4.93 19.07L7.76 16.24M16.24 7.76L19.07 4.93" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                        <circle cx="12" cy="12" r="4" stroke="currentColor" stroke-width="2"/>
                    </svg>
                </div>
                <h3>Key Takeaways</h3>
                <p>Extract actionable insights and lessons from any book automatically</p>
                <div class="feature-tag">Smart Extract</div>
            </div>
            <div class="feature-card" style="animation-delay: 0.4s;">
                <div class="feature-icon-wrapper">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
                        <path d="M21 15C21 15.5304 20.7893 16.0391 20.4142 16.4142C20.0391 16.7893 19.5304 17 19 17H7L3 21V5C3 4.46957 3.21071 3.96086 3.58579 3.58579C3.96086 3.21071 4.46957 3 5 3H19C19.5304 3 20.0391 3.21071 20.4142 3.58579C20.7893 3.96086 21 4.46957 21 5V15Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M8 8H16M8 12H12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                </div>
                <h3>Important Quotes</h3>
                <p>Discover memorable and impactful quotes worth remembering</p>
                <div class="feature-tag">Auto Find</div>
            </div>
            <div class="feature-card" style="animation-delay: 0.5s;">
                <div class="feature-icon-wrapper">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
                        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                        <path d="M9.09 9C9.3251 8.33167 9.78915 7.76811 10.4 7.40913C11.0108 7.05016 11.7289 6.91894 12.4272 7.03871C13.1255 7.15848 13.7588 7.52152 14.2151 8.06353C14.6713 8.60553 14.9211 9.29152 14.92 10C14.92 12 11.92 13 11.92 13" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <circle cx="12" cy="17" r="1" fill="currentColor"/>
                    </svg>
                </div>
                <h3>Smart Q&A</h3>
                <p>Ask questions about the content and get accurate AI-powered answers</p>
                <div class="feature-tag">Interactive</div>
            </div>
            <div class="feature-card" style="animation-delay: 0.6s;">
                <div class="feature-icon-wrapper">
                    <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
                        <path d="M18 20V10M12 20V4M6 20V14" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                </div>
                <h3>Full Analysis</h3>
                <p>Comprehensive book analysis with themes, insights, and recommendations</p>
                <div class="feature-tag">Complete</div>
            </div>
        </div>

        """, unsafe_allow_html=True)

        # How It Works Section using Streamlit
        st.markdown("---")
        st.markdown("""
        <div style="text-align: center; margin: 2rem 0 1rem;">
            <h2 style="color: #ffffff; font-size: 1.8rem; font-weight: 700;">How It Works</h2>
            <p style="color: rgba(255,255,255,0.6);">Three simple steps to unlock your book's potential</p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            <div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, rgba(0,212,255,0.08), rgba(123,44,191,0.08)); border-radius: 20px; border: 1px solid rgba(0,212,255,0.2);">
                <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: linear-gradient(135deg, #00d4ff, #7b2cbf); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; font-weight: 800; color: white;">1</div>
                <h4 style="color: #ffffff; margin-bottom: 0.5rem;">Upload Your Book</h4>
                <p style="color: rgba(255,255,255,0.6); font-size: 0.9rem;">Drop your PDF or ePub file in the sidebar</p>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, rgba(0,212,255,0.08), rgba(123,44,191,0.08)); border-radius: 20px; border: 1px solid rgba(0,212,255,0.2);">
                <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: linear-gradient(135deg, #00d4ff, #7b2cbf); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; font-weight: 800; color: white;">2</div>
                <h4 style="color: #ffffff; margin-bottom: 0.5rem;">Choose Analysis</h4>
                <p style="color: rgba(255,255,255,0.6); font-size: 0.9rem;">Select summaries, takeaways, quotes, or Q&A</p>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown("""
            <div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, rgba(0,212,255,0.08), rgba(123,44,191,0.08)); border-radius: 20px; border: 1px solid rgba(0,212,255,0.2);">
                <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: linear-gradient(135deg, #00d4ff, #7b2cbf); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; font-weight: 800; color: white;">3</div>
                <h4 style="color: #ffffff; margin-bottom: 0.5rem;">Get Insights</h4>
                <p style="color: rgba(255,255,255,0.6); font-size: 0.9rem;">Receive AI-powered analysis in seconds</p>
            </div>
            """, unsafe_allow_html=True)

        # Footer
        st.markdown("---")
        st.markdown("""
        <div style="text-align: center; padding: 2rem 0;">
            <h3 style="color: #ffffff; font-size: 1.3rem; margin-bottom: 0.5rem;">EBookReaderAgent</h3>
            <p style="color: rgba(255,255,255,0.5); margin-bottom: 1rem;">Your AI-powered reading companion</p>
            <p style="color: rgba(255,255,255,0.6);">
                Built with <span style="color: #ff6b6b;">❤️</span> by
                <span style="background: linear-gradient(135deg, #00d4ff, #e040fb); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-weight: 700;">Maryam Mumtaz</span>
            </p>
        </div>
        """, unsafe_allow_html=True)

    else:
        # Book loaded - show book info prominently
        info = st.session_state.book_info

        # Display book info header with success message
        st.success("✅ Book loaded successfully!")

        # Book info card
        st.markdown("---")
        st.markdown("## 📖 Book Information")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📄 Pages", info['total_pages'])
        with col2:
            st.metric("📑 Chapters", info['num_chapters'])
        with col3:
            st.metric("📝 Words", f"{info['total_words']:,}")
        with col4:
            st.metric("⏱️ Reading Time", info['reading_time'])

        # Quick Actions Section
        st.markdown("---")
        st.markdown("## ⚡ Quick Actions")
        st.markdown("Choose an action to analyze your book")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            if st.button("📚 Summarize All Chapters", use_container_width=True, type="primary"):
                with st.spinner("✨ Summarizing all chapters... (this may take a while)"):
                    result = st.session_state.agent.summarize_all_chapters()
                    if result.success:
                        summaries = []
                        for ch_data in result.data:
                            summaries.append(f"## Chapter {ch_data['chapter_number']}: {ch_data['chapter_title']}\n\n")
                            if 'summary' in ch_data:
                                summaries.append(ch_data['summary'])
                            else:
                                summaries.append(f"Error: {ch_data.get('error', 'Unknown')}")
                            summaries.append("\n\n---\n\n")
                        st.session_state.current_result = ''.join(summaries)
                        st.rerun()
                    else:
                        st.error(result.error)

        with col2:
            if st.button("💡 Get Key Takeaways", use_container_width=True, type="primary"):
                with st.spinner("✨ Extracting key takeaways..."):
                    result = st.session_state.agent.get_key_takeaways(10)
                    if result.success:
                        st.session_state.current_result = result.data['takeaways']
                        st.rerun()
                    else:
                        st.error(result.error)

        with col3:
            if st.button("💬 Extract Important Quotes", use_container_width=True, type="primary"):
                with st.spinner("✨ Extracting quotes..."):
                    result = st.session_state.agent.get_important_quotes(10)
                    if result.success:
                        st.session_state.current_result = result.data['quotes']
                        st.rerun()
                    else:
                        st.error(result.error)

        with col4:
            if st.button("📊 Full Book Analysis", use_container_width=True, type="primary"):
                with st.spinner("✨ Performing full analysis... (this may take several minutes)"):
                    result = st.session_state.agent.analyze_book(
                        include_summaries=False,
                        include_takeaways=True,
                        include_quotes=True
                    )
                    if result.success:
                        st.session_state.current_result = result.data['full_analysis']
                        st.rerun()
                    else:
                        st.error(result.error)

        # Tabs for detailed features
        st.markdown("---")
        st.markdown("## 🔧 Detailed Options")

        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📑 Chapters",
            "💡 Key Takeaways",
            "💬 Quotes",
            "❓ Q&A",
            "📊 Full Analysis"
        ])

        with tab1:
            st.markdown("### 📑 Chapter Summaries")
            st.markdown("Get AI-powered summaries for individual chapters or the entire book.")

            # Chapter selection
            chapters = info['chapters']
            chapter_options = [f"Chapter {ch['number']}: {ch['title']}" for ch in chapters]

            selected_chapter = st.selectbox(
                "Select a chapter to summarize",
                options=range(len(chapter_options)),
                format_func=lambda x: chapter_options[x]
            )

            col1, col2 = st.columns([1, 1])

            with col1:
                if st.button("📝 Summarize Selected Chapter", use_container_width=True):
                    chapter_num = chapters[selected_chapter]['number']
                    with st.spinner(f"✨ Summarizing chapter {chapter_num}..."):
                        result = st.session_state.agent.summarize_chapter(chapter_num)
                        if result.success:
                            st.session_state.current_result = result.data['summary']
                            st.rerun()
                        else:
                            st.error(result.error)

            with col2:
                if st.button("📚 Summarize All Chapters", use_container_width=True):
                    with st.spinner("✨ Summarizing all chapters... (this may take a while)"):
                        result = st.session_state.agent.summarize_all_chapters()
                        if result.success:
                            summaries = []
                            for ch_data in result.data:
                                summaries.append(f"## Chapter {ch_data['chapter_number']}: {ch_data['chapter_title']}\n\n")
                                if 'summary' in ch_data:
                                    summaries.append(ch_data['summary'])
                                else:
                                    summaries.append(f"Error: {ch_data.get('error', 'Unknown')}")
                                summaries.append("\n\n---\n\n")
                            st.session_state.current_result = ''.join(summaries)
                            st.rerun()
                        else:
                            st.error(result.error)

            # Display chapter list
            st.markdown("#### 📖 All Chapters")
            for ch in chapters:
                with st.expander(f"📄 Chapter {ch['number']}: {ch['title']} ({ch['word_count']:,} words)"):
                    if st.button(f"✨ Summarize", key=f"sum_{ch['number']}"):
                        with st.spinner(f"Summarizing..."):
                            result = st.session_state.agent.summarize_chapter(ch['number'])
                            if result.success:
                                st.session_state.current_result = result.data['summary']
                                st.rerun()
                            else:
                                st.error(result.error)

        with tab2:
            st.markdown("### 💡 Key Takeaways")
            st.markdown("Extract the most important insights and lessons from the book.")

            num_takeaways = st.slider("Number of takeaways", 5, 20, 10, key="takeaways_slider")

            if st.button("🎯 Extract Key Takeaways", use_container_width=True):
                with st.spinner("✨ Extracting key takeaways..."):
                    result = st.session_state.agent.get_key_takeaways(num_takeaways)
                    if result.success:
                        st.session_state.current_result = result.data['takeaways']
                        st.rerun()
                    else:
                        st.error(result.error)

        with tab3:
            st.markdown("### 💬 Important Quotes")
            st.markdown("Find memorable and impactful quotes from the book.")

            num_quotes = st.slider("Number of quotes", 5, 20, 10, key="quotes_slider")

            if st.button("📜 Extract Quotes", use_container_width=True):
                with st.spinner("✨ Extracting quotes..."):
                    result = st.session_state.agent.get_important_quotes(num_quotes)
                    if result.success:
                        st.session_state.current_result = result.data['quotes']
                        st.rerun()
                    else:
                        st.error(result.error)

        with tab4:
            st.markdown("### ❓ Ask a Question")
            st.markdown("Get AI-powered answers to your questions about the book.")

            question = st.text_area(
                "Enter your question about the book",
                placeholder="What is the main theme of this book? What lessons can I learn from it?",
                height=120
            )

            # Optional chapter selection
            use_chapter = st.checkbox("🎯 Focus on specific chapter")
            question_chapter = None

            if use_chapter:
                chapter_opts = ["All chapters"] + [
                    f"Chapter {ch['number']}: {ch['title']}"
                    for ch in info['chapters']
                ]
                selected = st.selectbox("Select chapter", chapter_opts, key="qa_chapter")
                if selected != "All chapters":
                    question_chapter = info['chapters'][chapter_opts.index(selected) - 1]['number']

            if st.button("🔍 Get Answer", disabled=not question, use_container_width=True):
                with st.spinner("✨ Processing your question..."):
                    result = st.session_state.agent.ask_question(question, question_chapter)
                    if result.success:
                        st.session_state.current_result = f"**Question:** {question}\n\n**Answer:**\n{result.data['answer']}"
                        st.rerun()
                    else:
                        st.error(result.error)

        with tab5:
            st.markdown("### 📊 Full Book Analysis")
            st.markdown("""
            Perform a comprehensive analysis of the entire book including:
            - Overview and main themes
            - Key takeaways and insights
            - Important quotes
            - Strengths and recommendations
            """)

            col1, col2, col3 = st.columns(3)
            with col1:
                include_summaries = st.checkbox("📑 Include chapter summaries", value=False)
            with col2:
                include_takeaways = st.checkbox("💡 Include key takeaways", value=True)
            with col3:
                include_quotes = st.checkbox("💬 Include quotes", value=True)

            if st.button("🚀 Analyze Book", use_container_width=True):
                with st.spinner("✨ Performing full analysis... (this may take several minutes)"):
                    result = st.session_state.agent.analyze_book(
                        include_summaries=include_summaries,
                        include_takeaways=include_takeaways,
                        include_quotes=include_quotes
                    )
                    if result.success:
                        st.session_state.current_result = result.data['full_analysis']
                        st.rerun()
                    else:
                        st.error(result.error)

        # Results display area
        if st.session_state.current_result:
            st.markdown("---")
            st.markdown("""
            <div class="results-header">
                <h3>📋 Results</h3>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(st.session_state.current_result)

            col1, col2 = st.columns([3, 1])
            with col1:
                st.download_button(
                    label="📥 Download Results",
                    data=st.session_state.current_result,
                    file_name="ebook_analysis.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            with col2:
                if st.button("🗑️ Clear", use_container_width=True):
                    st.session_state.current_result = None
                    st.rerun()


if __name__ == "__main__":
    main()
