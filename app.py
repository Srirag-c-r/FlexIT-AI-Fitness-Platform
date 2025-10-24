import streamlit as st
import pandas as pd
import json
import os
from PIL import Image
from model import load_model, predict_plan, get_model_accuracy
from workout_generator import generate_workout_schedule, generate_workout_plan
from feedback_analyzer import analyze_feedback
from auth import init_db, register_user, login_user, update_user_profile, get_user_profile, save_workout_plan, get_workout_plan, get_workout_plan_by_id, mark_workout_completed, is_workout_completed, get_completed_workouts, get_all_workout_plans, get_all_completed_workouts, delete_workout_plan
from gemini_client import gemini_nutrition_client
from dotenv import load_dotenv
load_dotenv()  # ensures GOOGLE_API_KEY is in the environment if present

# Initialize the database
init_db()

# Set page configuration
st.set_page_config(page_title="FlexIT - AI Workout Planner", layout="wide")

# Global dark theme CSS for all pages
st.markdown("""
<style>
/* === FlexIT Final CSS Overhaul === */

/* --- PROFESSIONAL DARK THEME VARIABLES --- */
:root {
    --sidebar-width: 300px;
    --primary: #3b82f6;
    --primary-dark: #1d4ed8;
    --secondary: #6366f1;
    --secondary-dark: #4338ca;
    --accent: #8b5cf6;
    --accent-dark: #7c3aed;
    --background: #0f172a;
    --background-secondary: #1e293b;
    --card-bg: #1e293b;
    --card-hover: #334155;
    --text: #f1f5f9;
    --text-secondary: #cbd5e1;
    --text-muted: #94a3b8;
    --border: #334155;
    --border-light: #475569;
    --success: #10b981;
    --success-dark: #059669;
    --warning: #f59e0b;
    --warning-dark: #d97706;
    --error: #ef4444;
    --error-dark: #dc2626;
    --shadow: rgba(0, 0, 0, 0.25);
    --shadow-lg: rgba(0, 0, 0, 0.4);
    --gradient-primary: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
    --gradient-secondary: linear-gradient(135deg, #6366f1 0%, #4338ca 100%);
    --gradient-accent: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
    --gradient-card: linear-gradient(135deg, #1e293b 0%, #334155 100%);
}

/* --- DEFINITIVE LAYOUT FIX: FLEXBOX --- */
.stApp {
    display: flex !important;
    flex-direction: row !important;
    align-items: flex-start !important;
    min-height: 100vh !important;
    max-width: 100vw !important;
    overflow-x: hidden !important;
    background: var(--background) !important;
}

/* --- PROFESSIONAL RESPONSIVE SIDEBAR DESIGN --- */
section[data-testid="stSidebar"][aria-expanded="true"] {
    width: 320px !important;
    min-width: 280px !important;
    max-width: 320px !important;
    flex-shrink: 0 !important;
    height: 100vh !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
    background: rgba(30, 41, 59, 0.95) !important;
    border-right: 2px solid rgba(148, 163, 184, 0.1) !important;
    box-shadow: 4px 0 20px rgba(0, 0, 0, 0.15) !important;
    backdrop-filter: blur(10px) !important;
    z-index: 1000 !important;
}

/* Collapsed sidebar state */
section[data-testid="stSidebar"][aria-expanded="false"] {
    width: 0px !important;
    min-width: 0px !important;
    max-width: 0px !important;
    overflow: hidden !important;
    border-right: none !important;
    box-shadow: none !important;
}

/* Professional Sidebar Content Styling */
section[data-testid="stSidebar"] div[data-testid="stSidebarContent"] {
    height: auto !important;
    min-height: 100% !important;
    max-height: 100vh !important;
    padding: 1.5rem 1.25rem !important;
    background: transparent !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
    box-sizing: border-box !important;
    word-wrap: break-word !important;
    overflow-wrap: break-word !important;
    hyphens: auto !important;
}

/* Sidebar Header Styling */
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: var(--text) !important;
    font-weight: 700 !important;
    margin-bottom: 1rem !important;
    padding-bottom: 0.5rem !important;
    border-bottom: 2px solid var(--border) !important;
    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3) !important;
}

section[data-testid="stSidebar"] .stMarkdown h1 {
    font-size: 1.5rem !important;
    background: var(--gradient-primary) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    background-clip: text !important;
}

section[data-testid="stSidebar"] .stMarkdown h2 {
    font-size: 1.25rem !important;
    color: var(--primary) !important;
}

section[data-testid="stSidebar"] .stMarkdown h3 {
    font-size: 1.1rem !important;
    color: var(--secondary) !important;
}

/* Main content area reset for Flexbox layout */
.main {
    flex: 1 !important;
    min-width: 0 !important;
    width: calc(100vw - 320px) !important;
    overflow-x: hidden !important;
    overflow-y: auto !important;
    transition: width 0.3s ease !important;
}

/* Main content when sidebar is collapsed */
.stApp:has(section[data-testid="stSidebar"][aria-expanded="false"]) .main {
    width: 100vw !important;
}

.main .block-container {
    padding: 2rem !important;
    box-sizing: border-box !important;
    width: 100% !important;
    max-width: 100% !important;
    overflow-x: hidden !important;
    margin: 0 auto !important;
}

/* --- Typography --- */
h1, h2, h3, p, span, div, label {
    color: var(--text) !important;
    word-wrap: break-word !important;
}

h1 { font-size: 2rem !important; }
h2 { font-size: 1.6rem !important; }
h3 { font-size: 1.3rem !important; }

/* Form inputs - high visibility for all pages */
.stTextInput label, .stSelectbox label, .stNumberInput label, .stTextArea label, .stDateInput label, .stTimeInput label {
    color: white !important;
    font-weight: 700 !important;
    font-size: 1.1rem !important;
    text-shadow: 0 1px 2px rgba(0,0,0,0.5) !important;
}

/* Main content form labels - ensure visibility */
.main .stTextInput label, 
.main .stSelectbox label, 
.main .stNumberInput label, 
.main .stTextArea label, 
.main .stDateInput label, 
.main .stTimeInput label {
    color: #f1f5f9 !important;
    font-weight: 700 !important;
    font-size: 1.1rem !important;
    text-shadow: 0 1px 2px rgba(0,0,0,0.5) !important;
}

.stTextInput > div > div > input, .stNumberInput > div > div > input, .stTextArea > div > div > textarea, .stDateInput > div > div > input, .stTimeInput > div > div > input {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
    border: 3px solid var(--primary) !important;
    border-radius: 12px !important;
    padding: 1rem !important;
    font-size: 1.1rem !important;
    font-weight: 500 !important;
    transition: all 0.3s ease !important;
}

.stTextInput > div > div > input:focus, .stNumberInput > div > div > input:focus, .stTextArea > div > div > textarea:focus {
    border-color: var(--secondary) !important;
    box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.3) !important;
    outline: none !important;
    background: white !important;
}

.stSelectbox > div > div > div {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
    border: 3px solid var(--primary) !important;
    border-radius: 12px !important;
    font-weight: 500 !important;
}

/* MAIN CONTENT FORM FIXES - Override sidebar text rules for main content forms */
.main .stTextInput > div > div > input,
.main .stNumberInput > div > div > input,
.main .stTextArea > div > div > textarea {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
    border: 3px solid var(--primary) !important;
    border-radius: 12px !important;
    padding: 1rem !important;
    font-size: 1.1rem !important;
    font-weight: 500 !important;
    transition: all 0.3s ease !important;
}

.main .stTextInput > div > div > input:focus,
.main .stNumberInput > div > div > input:focus,
.main .stTextArea > div > div > textarea:focus {
    border-color: var(--secondary) !important;
    box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.3) !important;
    outline: none !important;
    background: white !important;
    color: #1a1a2e !important;
}

.main .stSelectbox > div > div > div {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
    border: 3px solid var(--primary) !important;
    border-radius: 12px !important;
    font-weight: 500 !important;
}

/* Selectbox dropdown options for main content */
.main .stSelectbox ul {
    background: rgba(255, 255, 255, 0.95) !important;
    border: 2px solid var(--primary) !important;
    border-radius: 8px !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15) !important;
}

.main .stSelectbox li {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
    padding: 0.5rem !important;
    font-weight: 500 !important;
}

.main .stSelectbox li:hover {
    background: #f8fafc !important;
    color: #1a1a2e !important;
}

/* Additional selectbox element targeting */
.main [data-baseweb="select"] {
    background: rgba(255, 255, 255, 0.95) !important;
    border: 3px solid var(--primary) !important;
    border-radius: 12px !important;
}

.main [data-baseweb="select"] > div {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
}

.main [data-baseweb="select"] span {
    color: #1a1a2e !important;
    font-weight: 500 !important;
}

/* Force selectbox text visibility */
.main .stSelectbox * {
    color: #1a1a2e !important;
}

/* DEEP SELECTBOX TARGETING - Fix all possible selectbox elements */
/* Target Streamlit's internal selectbox structure */
.main .stSelectbox [role="combobox"] {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
    border: 3px solid var(--primary) !important;
    border-radius: 12px !important;
    font-weight: 500 !important;
    padding: 0.5rem 1rem !important;
}

.main .stSelectbox [role="combobox"] span {
    color: #1a1a2e !important;
    font-weight: 500 !important;
}

.main .stSelectbox [role="combobox"] div {
    color: #1a1a2e !important;
}

/* Target the selectbox input field */
.main .stSelectbox input {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
    border: none !important;
}

/* Target selectbox placeholder and selected text */
.main .stSelectbox [data-baseweb="select"] [role="combobox"] {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
}

/* Target all nested divs and spans in selectbox */
.main .stSelectbox div div {
    color: #1a1a2e !important;
    background: transparent !important;
}

.main .stSelectbox div span {
    color: #1a1a2e !important;
}

/* Target selectbox when it has a value */
.main .stSelectbox [aria-expanded="false"] {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
}

/* Override any inherited text colors */
.main .stSelectbox,
.main .stSelectbox * {
    color: #1a1a2e !important;
}

/* CRITICAL FIX - Selected value display */
/* Target the selected value text specifically */
.main .stSelectbox > div > div > div > div {
    color: #1a1a2e !important;
    background: rgba(255, 255, 255, 0.95) !important;
    font-weight: 500 !important;
}

.main .stSelectbox > div > div > div > div > div {
    color: #1a1a2e !important;
    font-weight: 500 !important;
}

/* Target the selectbox value container */
.main .stSelectbox [data-baseweb="select"] > div > div {
    color: #1a1a2e !important;
    background: rgba(255, 255, 255, 0.95) !important;
}

/* Force visibility of selected text */
.main .stSelectbox [data-baseweb="select"] span,
.main .stSelectbox [data-baseweb="select"] div span {
    color: #1a1a2e !important;
    font-weight: 500 !important;
    opacity: 1 !important;
}

/* ULTRA SPECIFIC - Target the exact selected value element */
/* This targets the text that shows the currently selected option */
.main .stSelectbox [role="combobox"] > div,
.main .stSelectbox [role="combobox"] > div > div,
.main .stSelectbox [role="combobox"] span {
    color: #1a1a2e !important;
    background: transparent !important;
    font-weight: 500 !important;
    opacity: 1 !important;
}

/* Target Streamlit's internal value display */
.main .stSelectbox [data-baseweb="select"] [role="combobox"] > div {
    color: #1a1a2e !important;
    font-weight: 500 !important;
}

/* Ensure the selected value text is never transparent */
.main .stSelectbox [aria-expanded="false"] {
    color: #1a1a2e !important;
}

.main .stSelectbox [aria-expanded="false"] span,
.main .stSelectbox [aria-expanded="false"] div {
    color: #1a1a2e !important;
    opacity: 1 !important;
}

/* NUCLEAR OPTION - Force all selectbox elements to be visible */
/* This is the most aggressive approach to fix selectbox visibility */
.main .stSelectbox,
.main .stSelectbox *,
.main .stSelectbox > *,
.main .stSelectbox > * > *,
.main .stSelectbox > * > * > *,
.main .stSelectbox > * > * > * > * {
    color: #1a1a2e !important;
    opacity: 1 !important;
}

/* Force selectbox containers to have proper styling */
.main .stSelectbox > div,
.main .stSelectbox > div > div,
.main .stSelectbox > div > div > div {
    background: rgba(255, 255, 255, 0.95) !important;
    border: 3px solid #3b82f6 !important;
    border-radius: 12px !important;
    color: #1a1a2e !important;
}

/* Target the actual text content inside selectboxes */
.main .stSelectbox input,
.main .stSelectbox [contenteditable],
.main .stSelectbox [role="textbox"] {
    color: #1a1a2e !important;
    background: transparent !important;
}

/* Override any CSS that might be hiding the text */
.main .stSelectbox [style*="color"] {
    color: #1a1a2e !important;
}

/* Force visibility on all possible text elements */
.main .stSelectbox div[data-baseweb] {
    color: #1a1a2e !important;
}

/* ULTIMATE SELECTBOX FIX - Override all possible conflicts */
/* This is the most comprehensive approach to fix selectbox text visibility */

/* Target the main content area specifically to override sidebar rules */
.main .stSelectbox,
.main .stSelectbox div,
.main .stSelectbox span,
.main .stSelectbox p,
.main .stSelectbox label,
.main .stSelectbox input,
.main .stSelectbox button {
    color: #1a1a2e !important;
    background-color: transparent !important;
}

/* Force the selectbox value display with maximum specificity */
.main .stSelectbox > div > div > div,
.main .stSelectbox > div > div > div > div,
.main .stSelectbox > div > div > div > div > div,
.main .stSelectbox > div > div > div > div > div > div {
    color: #1a1a2e !important;
    background: rgba(255, 255, 255, 0.95) !important;
    border: 3px solid #3b82f6 !important;
    border-radius: 12px !important;
    padding: 0.5rem 1rem !important;
    font-weight: 500 !important;
}

/* Override any inline styles that might be setting color to white */
.main .stSelectbox [style*="color: white"],
.main .stSelectbox [style*="color:#ffffff"],
.main .stSelectbox [style*="color: #ffffff"],
.main .stSelectbox [style*="color:white"] {
    color: #1a1a2e !important;
}

/* Target Streamlit's specific selectbox structure */
.main .stSelectbox [data-baseweb="select"] > div,
.main .stSelectbox [data-baseweb="select"] > div > div,
.main .stSelectbox [data-baseweb="select"] > div > div > div {
    color: #1a1a2e !important;
    background: rgba(255, 255, 255, 0.95) !important;
}

/* Ensure text is visible in all states */
.main .stSelectbox [aria-selected],
.main .stSelectbox [aria-expanded],
.main .stSelectbox [role="combobox"],
.main .stSelectbox [role="button"] {
    color: #1a1a2e !important;
}

/* COMPLETE SELECTBOX REDESIGN - New Approach */
/* Reset all selectbox styling and apply fresh design */

/* Step 1: Reset all selectbox elements */
.main .stSelectbox {
    background: transparent !important;
    border: none !important;
}

/* Step 2: Style the main selectbox container with high contrast */
.main .stSelectbox > div {
    background: #ffffff !important;
    border: 4px solid #3b82f6 !important;
    border-radius: 16px !important;
    box-shadow: 0 6px 20px rgba(59, 130, 246, 0.2) !important;
    padding: 4px !important;
}

/* Step 3: Style the inner selectbox wrapper */
.main .stSelectbox > div > div {
    background: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 8px 12px !important;
}

/* Step 4: Target the actual selectbox element */
.main .stSelectbox > div > div > div {
    background: #ffffff !important;
    color: #1a1a2e !important;
    font-weight: 600 !important;
    font-size: 1.1rem !important;
    padding: 12px 16px !important;
    border: none !important;
    border-radius: 8px !important;
    min-height: 48px !important;
    display: flex !important;
    align-items: center !important;
}

/* Step 5: Force text visibility with simple approach */
.main .stSelectbox div,
.main .stSelectbox span,
.main .stSelectbox p {
    color: #1a1a2e !important;
    font-weight: 600 !important;
    text-shadow: none !important;
}

/* Step 6: Style the dropdown arrow */
.main .stSelectbox svg {
    fill: #3b82f6 !important;
    width: 24px !important;
    height: 24px !important;
}

/* Step 7: Hover and focus states */
.main .stSelectbox:hover > div {
    border-color: #6366f1 !important;
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.3) !important;
}

/* Step 8: Dropdown menu styling */
.main .stSelectbox ul {
    background: #ffffff !important;
    border: 3px solid #3b82f6 !important;
    border-radius: 12px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2) !important;
    padding: 8px !important;
}

.main .stSelectbox li {
    background: #ffffff !important;
    color: #1a1a2e !important;
    font-weight: 500 !important;
    padding: 12px 16px !important;
    border-radius: 8px !important;
    margin: 2px 0 !important;
}

.main .stSelectbox li:hover {
    background: #f0f9ff !important;
    color: #1a1a2e !important;
    font-weight: 600 !important;
}

/* CRITICAL: Force text visibility in main content forms */
/* Override global sidebar text rules for main content */
.main .stSelectbox div,
.main .stSelectbox span,
.main .stSelectbox p,
.main .stSelectbox label,
.main .stTextInput div,
.main .stTextInput span,
.main .stNumberInput div,
.main .stNumberInput span {
    color: #1a1a2e !important;
}

/* Ensure form elements in main content are not affected by sidebar rules */
.main form *,
.main [data-testid="stForm"] * {
    color: #1a1a2e !important;
}

/* COMPREHENSIVE FORM BUTTON STYLING FOR MAIN CONTENT */
/* Target all form submit buttons */
.main .stForm button[type="submit"] {
    border-radius: 12px !important;
    padding: 0.8rem 1.5rem !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    color: #ffffff !important;
    border: none !important;
    transition: all 0.3s ease !important;
    width: 100% !important;
    cursor: pointer !important;
    min-height: 3rem !important;
}

/* Primary button styling */
.main .stForm button[type="submit"][kind="primary"] {
    background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%) !important;
    box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4) !important;
}

.main .stForm button[type="submit"][kind="primary"]:hover {
    background: linear-gradient(135deg, #6366f1 0%, #4338ca 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.5) !important;
}

/* Secondary/default buttons styling */
.main .stForm button[type="submit"]:not([kind="primary"]) {
    background: linear-gradient(135deg, #64748b 0%, #475569 100%) !important;
    box-shadow: 0 4px 15px rgba(100, 116, 139, 0.3) !important;
}

.main .stForm button[type="submit"]:not([kind="primary"]):hover {
    background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(139, 92, 246, 0.5) !important;
}

/* Button text visibility - force white */
.main .stForm button[type="submit"] *,
.main .stForm button[type="submit"] span,
.main .stForm button[type="submit"] div,
.main .stForm button[type="submit"] p {
    color: #ffffff !important;
    font-weight: 700 !important;
}

/* Active/pressed state */
.main .stForm button[type="submit"]:active {
    transform: translateY(0px) !important;
    box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3) !important;
}

/* ADDITIONAL BUTTON TARGETING - More specific selectors */
/* Target all buttons in main content forms */
.main .stForm button,
.main [data-testid="stForm"] button {
    border-radius: 12px !important;
    padding: 0.8rem 1.5rem !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    color: #ffffff !important;
    border: none !important;
    transition: all 0.3s ease !important;
    width: 100% !important;
    cursor: pointer !important;
    min-height: 3rem !important;
}

/* Primary buttons - Update Profile */
.main .stForm button[kind="primary"],
.main [data-testid="stForm"] button[kind="primary"] {
    background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%) !important;
    box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4) !important;
}

.main .stForm button[kind="primary"]:hover,
.main [data-testid="stForm"] button[kind="primary"]:hover {
    background: linear-gradient(135deg, #6366f1 0%, #4338ca 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.5) !important;
}

/* Secondary buttons - Cancel, Generate New Workout */
.main .stForm button:not([kind="primary"]),
.main [data-testid="stForm"] button:not([kind="primary"]) {
    background: linear-gradient(135deg, #64748b 0%, #475569 100%) !important;
    box-shadow: 0 4px 15px rgba(100, 116, 139, 0.3) !important;
}

.main .stForm button:not([kind="primary"]):hover,
.main [data-testid="stForm"] button:not([kind="primary"]):hover {
    background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(139, 92, 246, 0.5) !important;
}

/* Force button text visibility with multiple selectors */
.main .stForm button *,
.main [data-testid="stForm"] button *,
.main .stForm button span,
.main .stForm button div,
.main .stForm button p,
.main [data-testid="stForm"] button span,
.main [data-testid="stForm"] button div,
.main [data-testid="stForm"] button p {
    color: #ffffff !important;
    font-weight: 700 !important;
}

/* CRITICAL OVERRIDE - Force all button elements to be visible */
/* Override any global text color rules */
.main button,
.main .stButton button,
.main [role="button"] {
    background: linear-gradient(135deg, #64748b 0%, #475569 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.8rem 1.5rem !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    transition: all 0.3s ease !important;
    cursor: pointer !important;
    min-height: 3rem !important;
}

.main button:hover,
.main .stButton button:hover,
.main [role="button"]:hover {
    background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(139, 92, 246, 0.5) !important;
}

/* Ensure button text is always white */
.main button *,
.main .stButton button *,
.main [role="button"] * {
    color: #ffffff !important;
    font-weight: 700 !important;
}

/* NUCLEAR BUTTON FIX - Force all buttons to be visible */
/* Target form submit buttons with extreme specificity */
.main form button,
.main form input[type="submit"],
.main [data-testid="stForm"] button,
.main [data-testid="stForm"] input[type="submit"] {
    background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.8rem 1.5rem !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    transition: all 0.3s ease !important;
    cursor: pointer !important;
    min-height: 3rem !important;
    width: 100% !important;
    box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4) !important;
}

.main form button:hover,
.main form input[type="submit"]:hover,
.main [data-testid="stForm"] button:hover,
.main [data-testid="stForm"] input[type="submit"]:hover {
    background: linear-gradient(135deg, #6366f1 0%, #4338ca 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.5) !important;
}

/* Force button text to be white with multiple selectors */
.main form button *,
.main form button span,
.main form button div,
.main [data-testid="stForm"] button *,
.main [data-testid="stForm"] button span,
.main [data-testid="stForm"] button div {
    color: #ffffff !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}

/* Input placeholder text for main content */
.main .stTextInput input::placeholder,
.main .stNumberInput input::placeholder {
    color: #64748b !important;
    opacity: 0.7 !important;
}

/* Selectbox arrow and icons for main content */
.main .stSelectbox svg {
    fill: #1a1a2e !important;
}

/* COMPREHENSIVE SELECTBOX FIXES FOR MAIN CONTENT */
/* Target all selectbox elements more specifically */
.main .stSelectbox > div > div {
    background: rgba(255, 255, 255, 0.95) !important;
    border: 3px solid var(--primary) !important;
    border-radius: 12px !important;
}

.main .stSelectbox > div > div > div {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 500 !important;
    padding: 0.5rem !important;
}

/* Selectbox button/arrow container */
.main .stSelectbox button {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
    border: 3px solid var(--primary) !important;
    border-radius: 12px !important;
}

/* Selectbox text content */
.main .stSelectbox span {
    color: #1a1a2e !important;
    font-weight: 500 !important;
}

/* Selectbox dropdown arrow */
.main .stSelectbox svg path {
    fill: #1a1a2e !important;
    stroke: #1a1a2e !important;
}

/* Selectbox when focused/active */
.main .stSelectbox:focus-within > div > div,
.main .stSelectbox:focus-within button {
    border-color: var(--secondary) !important;
    box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.3) !important;
}

/* DROPDOWN MENU STYLING */
/* Target the dropdown menu when opened */
.main .stSelectbox [role="listbox"] {
    background: rgba(255, 255, 255, 0.98) !important;
    border: 2px solid var(--primary) !important;
    border-radius: 8px !important;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15) !important;
    z-index: 9999 !important;
}

.main .stSelectbox [role="option"] {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
    padding: 0.75rem 1rem !important;
    font-weight: 500 !important;
    border-bottom: 1px solid rgba(59, 130, 246, 0.1) !important;
}

.main .stSelectbox [role="option"]:hover {
    background: #f8fafc !important;
    color: #1a1a2e !important;
}

.main .stSelectbox [role="option"][aria-selected="true"] {
    background: rgba(59, 130, 246, 0.1) !important;
    color: #1a1a2e !important;
    font-weight: 600 !important;
}

/* Additional dropdown targeting */
.main .stSelectbox [data-baseweb="menu"] {
    background: rgba(255, 255, 255, 0.98) !important;
    border: 2px solid var(--primary) !important;
    border-radius: 8px !important;
}

.main .stSelectbox [data-baseweb="menu"] li {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #1a1a2e !important;
    padding: 0.75rem 1rem !important;
}

.main .stSelectbox [data-baseweb="menu"] li:hover {
    background: #f8fafc !important;
    color: #1a1a2e !important;
}

/* --- Component Alignment & Spacing --- */

/* Flexbox for columns to control alignment */
[data-testid="stHorizontal"] {
    display: flex;
    align-items: flex-start; /* Prevent stretching */
    gap: 1rem;
    max-width: 100%;
    overflow-x: hidden;
}

/* Ensure columns take up available space without stretching */
[data-testid="column"] {
    flex: 1;
    min-width: 0;
    max-width: 100%;
}

/* --- Buttons --- */
.stButton > button {
    border-radius: 12px !important;
    padding: 0.7rem 1.2rem !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    background: linear-gradient(135deg, var(--secondary) 0%, var(--primary) 100%) !important;
    color: white !important;
    border: none !important;
    transition: all 0.3s ease !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4) !important;
}

/* --- Form Submit Buttons --- */
.stForm button[kind="primary"], .stForm button[kind="secondary"] {
    border-radius: 12px !important;
    padding: 0.8rem 1.5rem !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%) !important;
    color: white !important;
    border: none !important;
    transition: all 0.3s ease !important;
    width: 100% !important;
    box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3) !important;
}

.stForm button[kind="primary"]:hover, .stForm button[kind="secondary"]:hover {
    background: linear-gradient(135deg, var(--secondary) 0%, var(--accent) 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(59, 130, 246, 0.5) !important;
}

/* MAIN CONTENT FORM SUBMIT BUTTONS - Enhanced Styling */
.main .stForm button {
    border-radius: 12px !important;
    padding: 0.8rem 1.5rem !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    color: white !important;
    border: none !important;
    transition: all 0.3s ease !important;
    width: 100% !important;
    cursor: pointer !important;
}

/* Primary button (Update Profile) */
.main .stForm button[type="submit"][kind="primary"],
.main .stForm button[kind="primary"] {
    background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%) !important;
    box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3) !important;
}

.main .stForm button[type="submit"][kind="primary"]:hover,
.main .stForm button[kind="primary"]:hover {
    background: linear-gradient(135deg, #6366f1 0%, #4338ca 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.5) !important;
}

/* Secondary buttons (Cancel, Generate New Workout) */
.main .stForm button[type="submit"]:not([kind="primary"]),
.main .stForm button[kind="secondary"] {
    background: linear-gradient(135deg, #64748b 0%, #475569 100%) !important;
    box-shadow: 0 4px 15px rgba(100, 116, 139, 0.3) !important;
}

.main .stForm button[type="submit"]:not([kind="primary"]):hover,
.main .stForm button[kind="secondary"]:hover {
    background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(139, 92, 246, 0.5) !important;
}

/* Button text visibility */
.main .stForm button span,
.main .stForm button div,
.main .stForm button p {
    color: white !important;
    font-weight: 700 !important;
}

/* --- Tabs --- */
.stTabs [data-baseweb="tab-list"] {
    border-radius: 12px !important;
    padding: 0.5rem !important;
    gap: 0.5rem !important;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    padding: 0.6rem 1rem !important;
    font-size: 0.9rem !important;
}

.stTabs [aria-selected="true"] {
    background: var(--primary) !important;
}

/* REDUNDANT AND CONFLICTING RULES REMOVED */

/* Alerts - high contrast for all pages */
.stSuccess {
    background: rgba(150, 206, 180, 0.2) !important;
    color: #a5d6a7 !important;
    border: 2px solid var(--success) !important;
    border-left: 6px solid var(--success) !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 15px rgba(150, 206, 180, 0.3) !important;
}

.stError {
    background: rgba(253, 121, 168, 0.2) !important;
    color: #ffcdd2 !important;
    border: 2px solid var(--danger) !important;
    border-left: 6px solid var(--danger) !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 15px rgba(253, 121, 168, 0.3) !important;
}

.stWarning {
    background: rgba(255, 234, 167, 0.2) !important;
    color: #fff3c4 !important;
    border: 2px solid var(--warning) !important;
    border-left: 6px solid var(--warning) !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 15px rgba(255, 234, 167, 0.3) !important;
}

.stInfo {
    background: rgba(69, 183, 209, 0.2) !important;
    color: #bbdefb !important;
    border: 2px solid var(--accent) !important;
    border-left: 6px solid var(--accent) !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 15px rgba(69, 183, 209, 0.3) !important;
}

/* Expanders */
.streamlit-expanderHeader {
    background: var(--card-bg) !important;
    color: white !important;
    border: 2px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 1rem !important;
    font-weight: 600 !important;
    transition: all 0.3s ease !important;
}

.streamlit-expanderHeader:hover {
    border-color: var(--primary) !important;
    background: var(--card-hover) !important;
    box-shadow: 0 4px 15px rgba(59, 130, 246, 0.2) !important;
}

.streamlit-expanderContent {
    background: var(--card-bg) !important;
    border: 2px solid var(--border) !important;
    border-top: none !important;
    border-radius: 0 0 12px 12px !important;
    padding: 1.5rem !important;
}

/* Dataframes and tables - improved alignment */
.stDataFrame {
    background: var(--card-bg) !important;
    border-radius: 12px !important;
    border: 2px solid var(--border) !important;
    box-shadow: 0 4px 15px var(--shadow) !important;
    width: 100% !important;
    overflow-x: auto !important;
}

.stDataFrame table {
    width: 100% !important;
    border-collapse: collapse !important;
}

.stDataFrame th, .stDataFrame td {
    padding: 12px 16px !important;
    text-align: left !important;
    border-bottom: 1px solid var(--border) !important;
    color: white !important;
}

.stDataFrame th {
    background: var(--primary) !important;
    font-weight: 700 !important;
    color: white !important;
}

/* Column layout improvements */
.element-container {
    width: 100% !important;
}

/* Better spacing for columns */
.row-widget {
    display: flex !important;
    gap: 1rem !important;
    align-items: flex-start !important;
    max-width: 100% !important;
    overflow-x: hidden !important;
}

/* Ensure all content respects container boundaries */
* {
    box-sizing: border-box !important;
}

/* Prevent any element from causing horizontal overflow */
.main * {
    max-width: 100% !important;
    word-wrap: break-word !important;
}

/* Card-like containers */
.stContainer {
    background: var(--card-bg) !important;
    border-radius: 12px !important;
    border: 2px solid var(--border) !important;
    padding: 1.5rem !important;
    margin: 1rem 0 !important;
    box-shadow: 0 4px 15px var(--shadow) !important;
}

/* Metrics */
.stMetric {
    background: var(--card-bg) !important;
    border: 2px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 1rem !important;
    box-shadow: 0 4px 15px var(--shadow) !important;
}

.stMetric label {
    color: var(--primary) !important;
    font-weight: 700 !important;
}

.stMetric [data-testid="metric-value"] {
    color: white !important;
    font-weight: 800 !important;
}

/* Progress bars and BMI charts */
.stProgress > div > div > div {
    background: var(--primary) !important;
}

.stProgress {
    width: 100% !important;
    margin: 1rem 0 !important;
}

/* Plotly charts alignment */
.js-plotly-plot {
    width: 100% !important;
    margin: 0 auto !important;
}

/* Better spacing for content sections */
.stMarkdown > div {
    margin-bottom: 1rem !important;
}

/* Improved header spacing */
h1, h2, h3 {
    margin-top: 2rem !important;
    margin-bottom: 1rem !important;
}

/* First header no top margin */
.main .block-container h1:first-child,
.main .block-container h2:first-child,
.main .block-container h3:first-child {
    margin-top: 0 !important;
}

/* Better column alignment */
.stColumn {
    padding: 0 0.5rem !important;
}

.stColumn:first-child {
    padding-left: 0 !important;
}

.stColumn:last-child {
    padding-right: 0 !important;
}

/* Fix for main content being squeezed by sidebar */
.main > div {
    padding-left: 0 !important;
}

/* Ensure proper content width */
.main .block-container {
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 100% !important;
    width: 100% !important;
    box-sizing: border-box !important;
}

/* === BMI Analysis Section Improvements === */

/* BMI section container */
.stContainer > div {
    width: 100% !important;
    max-width: 100% !important;
    overflow-x: hidden !important;
}

/* Ensure columns don't overflow or stretch */
[data-testid="column"] {
    min-width: 0 !important;
    flex: 1 !important;
    overflow-x: hidden !important;
    align-self: flex-start !important;
    height: auto !important;
}

/* BMI content containers */
div[style*="background: rgba(30, 30, 60, 0.9)"] {
    max-width: 100% !important;
    box-sizing: border-box !important;
    overflow-x: hidden !important;
}

/* BMI columns alignment */
div[data-testid="column"]:has(.stMetric) {
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    align-items: flex-start !important;
    padding: 1rem !important;
}

/* BMI metric styling */
.stMetric {
    background: var(--card-bg) !important;
    border: 2px solid var(--primary) !important;
    border-radius: 16px !important;
    padding: 1.5rem !important;
    margin-bottom: 1rem !important;
    width: 100% !important;
    text-align: center !important;
}

.stMetric [data-testid="metric-value"] {
    font-size: 2.5rem !important;
    font-weight: 800 !important;
    color: var(--primary) !important;
}

.stMetric [data-testid="metric-label"] {
    font-size: 1.1rem !important;
    font-weight: 600 !important;
    color: var(--text) !important;
}

/* BMI Range column styling */
div[data-testid="column"]:has(.stProgress) {
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    padding: 1rem !important;
}

/* BMI Progress bar improvements */
.stProgress {
    width: 100% !important;
    height: 20px !important;
    margin: 1rem 0 !important;
    border-radius: 10px !important;
    overflow: hidden !important;
}

.stProgress > div > div > div {
    background: linear-gradient(90deg, #3498db 0%, #2ecc71 35%, #f39c12 65%, #e74c3c 100%) !important;
    height: 20px !important;
    border-radius: 10px !important;
}

/* BMI category display improvements */
h3[style*="color"] {
    text-align: center !important;
    padding: 0.5rem !important;
    border-radius: 8px !important;
    background: var(--card-bg) !important;
    border: 1px solid var(--border) !important;
    margin-top: 1rem !important;
}

/* Profile table improvements */
.dataframe {
    width: 100% !important;
    font-size: 0.9rem !important;
}

.dataframe th {
    background-color: var(--primary) !important;
    color: white !important;
    padding: 8px 12px !important;
    font-weight: 600 !important;
}

.dataframe td {
    padding: 8px 12px !important;
    color: white !important;
    background-color: var(--card-bg) !important;
}

/* Better spacing for workout plan sections */
.workout-section {
    margin: 2rem 0 !important;
    padding: 1.5rem !important;
    border-radius: 8px !important;
    background: var(--card-bg) !important;
    border: 1px solid var(--border) !important;
    margin-top: 1rem !important;
}

/* Professional Sidebar Button Styling */
.stSidebar .stButton > button {
    width: 100% !important;
    margin: 0.5rem 0 !important;
    padding: 0.75rem 1rem !important;
    text-align: left !important;
    background: linear-gradient(135deg, var(--card-bg) 0%, rgba(59, 130, 246, 0.05) 100%) !important;
    border: 2px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text) !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1) !important;
    position: relative !important;
    overflow: hidden !important;
}

.stSidebar .stButton > button:before {
    content: '' !important;
    position: absolute !important;
    top: 0 !important;
    left: -100% !important;
    width: 100% !important;
    height: 100% !important;
    background: linear-gradient(90deg, transparent, rgba(59, 130, 246, 0.1), transparent) !important;
    transition: left 0.5s !important;
}

.stSidebar .stButton > button:hover {
    background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%) !important;
    border-color: var(--primary) !important;
    color: white !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(59, 130, 246, 0.3) !important;
}

.stSidebar .stButton > button:hover:before {
    left: 100% !important;
}

.stSidebar .stButton > button:active {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4) !important;
}

/* Professional Sidebar Form Elements */
section[data-testid="stSidebar"] .stTextInput label,
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stNumberInput label {
    color: #f1f5f9 !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3) !important;
    margin-bottom: 0.5rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.5px !important;
}

section[data-testid="stSidebar"] .stTextInput > div > div > input,
section[data-testid="stSidebar"] .stNumberInput > div > div > input {
    background: #1e293b !important;
    border: 2px solid #3b82f6 !important;
    border-radius: 8px !important;
    color: #f1f5f9 !important;
    font-weight: 500 !important;
    padding: 0.8rem !important;
    transition: all 0.3s ease !important;
    box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.1) !important;
}

section[data-testid="stSidebar"] .stTextInput > div > div > input:focus,
section[data-testid="stSidebar"] .stNumberInput > div > div > input:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.3) !important;
    outline: none !important;
    background: #334155 !important;
    color: #f1f5f9 !important;
}

section[data-testid="stSidebar"] .stSelectbox > div > div > div {
    background: #1e293b !important;
    border: 2px solid #3b82f6 !important;
    border-radius: 8px !important;
    color: #f1f5f9 !important;
    font-weight: 500 !important;
    transition: all 0.3s ease !important;
    box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.1) !important;
}

/* Selectbox dropdown options */
section[data-testid="stSidebar"] .stSelectbox ul {
    background: #1e293b !important;
    border: 2px solid #3b82f6 !important;
    border-radius: 8px !important;
}

section[data-testid="stSidebar"] .stSelectbox li {
    background: #1e293b !important;
    color: #f1f5f9 !important;
    padding: 0.5rem !important;
}

section[data-testid="stSidebar"] .stSelectbox li:hover {
    background: #334155 !important;
    color: #f1f5f9 !important;
}

/* Input placeholder text */
section[data-testid="stSidebar"] .stTextInput input::placeholder,
section[data-testid="stSidebar"] .stNumberInput input::placeholder {
    color: #94a3b8 !important;
    opacity: 0.8 !important;
}

/* Selectbox arrow and icons */
section[data-testid="stSidebar"] .stSelectbox svg {
    fill: #f1f5f9 !important;
}

section[data-testid="stSidebar"] .stCheckbox label {
    color: #f1f5f9 !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3) !important;
}

/* Sidebar Form Container */
section[data-testid="stSidebar"] .stForm {
    background: rgba(30, 41, 59, 0.3) !important;
    border: 2px solid var(--border) !important;
    border-radius: 16px !important;
    padding: 1.5rem !important;
    margin: 1rem 0 !important;
    backdrop-filter: blur(10px) !important;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2) !important;
}

/* Professional Sidebar Scrollbar */
section[data-testid="stSidebar"]::-webkit-scrollbar {
    width: 8px !important;
}

section[data-testid="stSidebar"]::-webkit-scrollbar-track {
    background: rgba(51, 65, 85, 0.3) !important;
    border-radius: 4px !important;
}

section[data-testid="stSidebar"]::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, var(--primary) 0%, var(--secondary) 100%) !important;
    border-radius: 4px !important;
    transition: all 0.3s ease !important;
}

section[data-testid="stSidebar"]::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(180deg, var(--secondary) 0%, var(--accent) 100%) !important;
}

/* Sidebar Loading Animation */
@keyframes sidebarGlow {
    0% { box-shadow: 4px 0 20px rgba(0, 0, 0, 0.15); }
    50% { box-shadow: 4px 0 30px rgba(59, 130, 246, 0.2); }
    100% { box-shadow: 4px 0 20px rgba(0, 0, 0, 0.15); }
}

section[data-testid="stSidebar"][aria-expanded="true"]:hover {
    animation: sidebarGlow 3s ease-in-out infinite !important;
}

/* Elegant Professional Sidebar Button Styling */
section[data-testid="stSidebar"] .stButton > button,
section[data-testid="stSidebar"] button[kind="secondary"] {
    width: 100% !important;
    min-width: 100% !important;
    max-width: 100% !important;
    margin: 0.6rem 0 !important;
    padding: 1rem 0.8rem !important;
    background: rgba(248, 250, 252, 0.03) !important;
    border: 1px solid rgba(148, 163, 184, 0.1) !important;
    border-radius: 12px !important;
    color: var(--text-secondary) !important;
    font-weight: 500 !important;
    font-size: 0.9rem !important;
    text-align: center !important;
    transition: all 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94) !important;
    box-shadow: 
        0 1px 3px rgba(0, 0, 0, 0.12),
        0 1px 2px rgba(0, 0, 0, 0.24),
        inset 0 1px 0 rgba(255, 255, 255, 0.05) !important;
    position: relative !important;
    overflow: visible !important;
    backdrop-filter: blur(8px) !important;
    white-space: nowrap !important;
    text-overflow: ellipsis !important;
    box-sizing: border-box !important;
}

section[data-testid="stSidebar"] .stButton > button::before {
    content: '' !important;
    position: absolute !important;
    top: 0 !important;
    left: 0 !important;
    right: 0 !important;
    bottom: 0 !important;
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(99, 102, 241, 0.05) 100%) !important;
    opacity: 0 !important;
    transition: opacity 0.3s ease !important;
    border-radius: 16px !important;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(59, 130, 246, 0.08) !important;
    border-color: rgba(59, 130, 246, 0.2) !important;
    color: var(--text) !important;
    transform: translateY(-1px) !important;
    box-shadow: 
        0 4px 12px rgba(59, 130, 246, 0.15),
        0 2px 4px rgba(0, 0, 0, 0.1),
        inset 0 1px 0 rgba(255, 255, 255, 0.1) !important;
}

section[data-testid="stSidebar"] .stButton > button:hover::before {
    opacity: 1 !important;
}

section[data-testid="stSidebar"] .stButton > button:active {
    transform: translateY(0px) !important;
    box-shadow: 
        0 2px 8px rgba(59, 130, 246, 0.2),
        0 1px 2px rgba(0, 0, 0, 0.15),
        inset 0 1px 0 rgba(255, 255, 255, 0.05) !important;
}

/* Elegant Navigation Section Headers */
section[data-testid="stSidebar"] .stMarkdown div[style*="background: rgba(30, 41, 59"] {
    background: rgba(30, 41, 59, 0.4) !important;
    border: 1px solid rgba(148, 163, 184, 0.08) !important;
    border-radius: 20px !important;
    padding: 0.75rem 1rem !important;
    margin: 1rem 0 0.5rem 0 !important;
    backdrop-filter: blur(12px) !important;
    box-shadow: 
        0 2px 8px rgba(0, 0, 0, 0.1),
        inset 0 1px 0 rgba(255, 255, 255, 0.03) !important;
}

/* Elegant User Profile Section */
section[data-testid="stSidebar"] .stMarkdown div[style*="background: rgba(30, 30, 60"] {
    background: rgba(30, 41, 59, 0.6) !important;
    border: 1px solid rgba(148, 163, 184, 0.12) !important;
    border-radius: 24px !important;
    padding: 1.25rem !important;
    margin: 1.5rem 0 !important;
    backdrop-filter: blur(20px) !important;
    box-shadow: 
        0 8px 32px rgba(0, 0, 0, 0.12),
        0 2px 8px rgba(0, 0, 0, 0.08),
        inset 0 1px 0 rgba(255, 255, 255, 0.05) !important;
}

/* Refined Typography */
section[data-testid="stSidebar"] .stMarkdown h4,
section[data-testid="stSidebar"] .stMarkdown h5 {
    color: var(--text) !important;
    font-weight: 600 !important;
    font-size: 0.8rem !important;
    text-shadow: none !important;
    margin: 0 !important;
    display: flex !important;
    align-items: center !important;
    letter-spacing: 0.025em !important;
    opacity: 0.9 !important;
}

/* Elegant Welcome Message */
section[data-testid="stSidebar"] .stMarkdown p[style*="color: white"] {
    color: var(--text-secondary) !important;
    font-weight: 400 !important;
}

/* Fix text wrapping and layout issues in sidebar */
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] .stMarkdown div,
section[data-testid="stSidebar"] .stMarkdown span {
    word-wrap: break-word !important;
    overflow-wrap: break-word !important;
    hyphens: auto !important;
    white-space: normal !important;
    max-width: 100% !important;
    box-sizing: border-box !important;
    color: #f1f5f9 !important;
    font-weight: 500 !important;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3) !important;
}

/* Prevent text breaking in specific elements */
section[data-testid="stSidebar"] .stMarkdown span[style*="white-space: nowrap"] {
    white-space: nowrap !important;
    overflow: hidden !important;
    text-overflow: ellipsis !important;
}

/* Better column layout in sidebar */
section[data-testid="stSidebar"] [data-testid="column"] {
    min-width: 0 !important;
    flex: 1 !important;
    padding: 0.2rem !important;
    box-sizing: border-box !important;
}

/* Ensure sidebar buttons in columns have proper width */
section[data-testid="stSidebar"] [data-testid="column"] .stButton > button {
    width: 100% !important;
    min-width: 100% !important;
    max-width: 100% !important;
    padding: 0.8rem 0.3rem !important;
    font-size: 0.75rem !important;
    text-align: center !important;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
    box-sizing: border-box !important;
    line-height: 1.1 !important;
    min-height: 2.2rem !important;
    height: auto !important;
}

/* Override all conflicting button styles - FINAL RULE */
section[data-testid="stSidebar"] .stButton > button {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    word-wrap: break-word !important;
    overflow-wrap: break-word !important;
    hyphens: auto !important;
    min-width: 0 !important;
    flex-shrink: 0 !important;
}

/* Specific fix for sidebar button text visibility */
section[data-testid="stSidebar"] .stButton > button span,
section[data-testid="stSidebar"] .stButton > button div {
    width: 100% !important;
    text-align: center !important;
    white-space: normal !important;
    word-wrap: break-word !important;
    overflow-wrap: break-word !important;
    line-height: 1.2 !important;
}

/* Force proper button content display */
section[data-testid="stSidebar"] .stButton > button * {
    max-width: 100% !important;
    overflow: visible !important;
}

/* Ensure button text doesn't get cut off */
section[data-testid="stSidebar"] .stButton {
    width: 100% !important;
    max-width: 100% !important;
    overflow: visible !important;
}

/* Streamlit text elements in sidebar */
section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] .stText {
    word-wrap: break-word !important;
    overflow-wrap: break-word !important;
    max-width: 100% !important;
    font-size: 0.9rem !important;
    color: #f1f5f9 !important;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3) !important;
    opacity: 1 !important;
    line-height: 1.5 !important;
    font-weight: 500 !important;
}

/* Enhanced Progress Section */
section[data-testid="stSidebar"] .stProgress {
    margin: 1rem 0 !important;
    border-radius: 12px !important;
    overflow: hidden !important;
    background: rgba(30, 41, 59, 0.3) !important;
    box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.1) !important;
}

section[data-testid="stSidebar"] .stProgress > div > div > div {
    background: linear-gradient(90deg, #10b981 0%, #059669 100%) !important;
    border-radius: 12px !important;
    box-shadow: 0 2px 8px rgba(16, 185, 129, 0.3) !important;
}

/* CRITICAL LAYOUT FIXES FOR ALIGNMENT ISSUES */

/* Force proper sidebar width and prevent content overlap */
.css-1d391kg, .stSidebar {
    width: 320px !important;
    min-width: 280px !important;
    max-width: 320px !important;
    flex-shrink: 0 !important;
    transition: all 0.3s ease !important;
}

/* Ensure main content doesn't get squeezed and prevent overflow */
.main .block-container {
    margin-left: 0 !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    width: 100% !important;
    max-width: 100% !important;
    overflow-x: hidden !important;
    box-sizing: border-box !important;
}

/* Prevent content from overflowing horizontally */
.main .block-container > div {
    max-width: 100% !important;
    overflow-x: hidden !important;
    word-wrap: break-word !important;
}

/* Fix for content sections */
.stMarkdown, .stContainer, .element-container {
    max-width: 100% !important;
    overflow-x: hidden !important;
    box-sizing: border-box !important;
}

/* Fix for Streamlit's default layout */
.css-18e3th9, .css-1d391kg {
    padding-top: 1rem !important;
}

/* === COMPREHENSIVE ANTI-STRETCH RULES === */

/* Prevent all flex containers from stretching content */
.stApp, .main, [data-testid="stHorizontal"], .row-widget, 
[data-testid="column"], .element-container {
    align-items: flex-start !important;
    align-content: flex-start !important;
}

/* Force all flex items to maintain natural height */
.stApp > *, .main > *, [data-testid="stHorizontal"] > *,
.row-widget > *, [data-testid="column"] > * {
    align-self: flex-start !important;
    height: auto !important;
    min-height: auto !important;
}

/* Prevent stretching in specific components */
.stButton, .stSelectbox, .stTextInput, .stNumberInput,
.stTextArea, .stDataFrame, .stMetric, .stProgress {
    align-self: flex-start !important;
    height: auto !important;
}

/* Override any stretch rules in containers */
div[data-testid="stVerticalBlock"] > div {
    align-items: flex-start !important;
    height: auto !important;
}

/* === POST-LOGIN CONTENT FIXES === */

/* Prevent main content from stretching beyond viewport */
.main {
    width: calc(100vw - 280px) !important;
    max-width: calc(100vw - 280px) !important;
    overflow-x: hidden !important;
    overflow-y: auto !important;
}

/* Ensure all content containers respect viewport boundaries */
.main .block-container {
    width: 100% !important;
    max-width: 100% !important;
    padding: 1rem 2rem !important;
    box-sizing: border-box !important;
    overflow-x: hidden !important;
}

/* Fix for content sections after login */
.main .block-container > div {
    width: 100% !important;
    max-width: 100% !important;
    overflow-x: hidden !important;
    box-sizing: border-box !important;
}

/* Prevent columns from causing horizontal overflow */
[data-testid="column"] > div {
    width: 100% !important;
    max-width: 100% !important;
    overflow-x: hidden !important;
    word-wrap: break-word !important;
}

/* Fix for metric cards and components */
.stMetric, .stDataFrame, .stPlotlyChart {
    width: 100% !important;
    max-width: 100% !important;
    overflow-x: hidden !important;
}

/* Responsive design for tablets and smaller screens */
@media (max-width: 1024px) {
    section[data-testid="stSidebar"][aria-expanded="true"] {
        width: 280px !important;
        min-width: 280px !important;
        max-width: 280px !important;
    }
    
    .main {
        width: calc(100vw - 280px) !important;
    }
}

/* Responsive main content for mobile */
@media (max-width: 768px) {
    section[data-testid="stSidebar"][aria-expanded="true"] {
        width: 250px !important;
        min-width: 250px !important;
        max-width: 250px !important;
        position: fixed !important;
        left: 0 !important;
        top: 0 !important;
        z-index: 9999 !important;
        box-shadow: 4px 0 20px rgba(0, 0, 0, 0.3) !important;
    }
    
    .main {
        width: 100vw !important;
        margin-left: 0 !important;
    }
    
    .main .block-container {
        padding: 0.5rem 1rem !important;
    }
}

/* Very small screens - sidebar overlay */
@media (max-width: 480px) {
    section[data-testid="stSidebar"][aria-expanded="true"] {
        width: 100vw !important;
        min-width: 100vw !important;
        max-width: 100vw !important;
        position: fixed !important;
        left: 0 !important;
        top: 0 !important;
        z-index: 9999 !important;
        background: rgba(30, 41, 59, 0.98) !important;
    }
    
    .main {
        width: 100vw !important;
    }
    
    .main .block-container {
        padding: 0.25rem 0.5rem !important;
    }
}

/* Better table responsiveness */
.stDataFrame, .dataframe {
    overflow-x: auto !important;
    white-space: nowrap !important;
}

/* Improved BMI chart container */
.stPlotlyChart {
    width: 100% !important;
    height: auto !important;
}

/* Fix column gaps and alignment */
.row-widget.stHorizontal {
    gap: 1rem !important;
}

/* Ensure proper text wrapping */
.stMarkdown, .stText {
    word-wrap: break-word !important;
    overflow-wrap: break-word !important;
}

/* Hide debug messages in production */
.stMarkdown p:contains("DEBUG"),
.stText:contains("DEBUG"),
div:contains("DEBUG: Completed days count"),
div:contains("DEBUG: feedback_given") {
    display: none !important;
}

/* Better button container alignment */
.stColumns {
    gap: 1rem !important;
}

.stColumns > div {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
}

/* Nutrition buttons specific styling */
.stColumns .stButton {
    width: 100% !important;
    display: flex !important;
    justify-content: center !important;
}

/* Success/Info messages styling */
.stSuccess, .stInfo {
    margin: 1rem 0 !important;
    padding: 1rem !important;
    border-radius: 12px !important;
    max-width: 100% !important;
    overflow: hidden !important;
}

/* Workout schedule container */
.workout-schedule {
    background: var(--card-bg) !important;
    border-radius: 12px !important;
    border: 2px solid var(--border) !important;
    padding: 1.5rem !important;
    margin: 1rem 0 !important;
    overflow: hidden !important;
}

/* Checkboxes and radio buttons */
.stCheckbox label, .stRadio label {
    color: white !important;
    font-weight: 600 !important;
}

/* File uploader */
.stFileUploader label {
    color: white !important;
    font-weight: 700 !important;
}

.stFileUploader > div {
    background: var(--card-bg) !important;
    border: 2px solid var(--border) !important;
    border-radius: 12px !important;
}

/* Sliders */
.stSlider label {
    color: white !important;
    font-weight: 700 !important;
}

/* Columns and containers */
.stContainer, [data-testid="column"] {
    background: transparent !important;
}

/* Spinner */
.stSpinner {
    color: var(--primary) !important;
}

/* ===== RESPONSIVE DESIGN SYSTEM ===== */

/* Container and Layout */
.main-container {
    max-width: 1400px !important;
    margin: 0 auto !important;
    padding: 0 1rem !important;
}

.responsive-grid {
    display: grid !important;
    gap: 1.5rem !important;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)) !important;
}

.responsive-flex {
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 1rem !important;
    align-items: flex-start !important;
}

.responsive-flex > * {
    flex: 1 1 300px !important;
    min-width: 0 !important;
}

/* Card System */
.responsive-card {
    background: var(--card-bg) !important;
    border: 2px solid var(--border) !important;
    border-radius: 16px !important;
    padding: 1.5rem !important;
    box-shadow: 0 8px 32px var(--shadow) !important;
    backdrop-filter: blur(10px) !important;
    transition: all 0.3s ease !important;
    height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
}

.responsive-card:hover {
    transform: translateY(-4px) !important;
    box-shadow: 0 12px 40px var(--shadow) !important;
    border-color: var(--primary) !important;
}

.responsive-card h3, .responsive-card h4 {
    color: white !important;
    margin-bottom: 1rem !important;
    font-weight: 700 !important;
}

.responsive-card-content {
    flex: 1 !important;
    display: flex !important;
    flex-direction: column !important;
}

/* Form Layout */
.responsive-form {
    display: grid !important;
    gap: 1rem !important;
    grid-template-columns: 1fr !important;
}

.form-row {
    display: grid !important;
    gap: 1rem !important;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)) !important;
}

.form-group {
    display: flex !important;
    flex-direction: column !important;
    gap: 0.5rem !important;
}

/* Header System */
.page-header {
    text-align: center !important;
    margin-bottom: 2rem !important;
    padding: 2rem 1rem !important;
    background: linear-gradient(135deg, var(--secondary), var(--primary)) !important;
    border-radius: 20px !important;
    color: white !important;
    box-shadow: 0 8px 32px var(--shadow) !important;
}

.page-header h1 {
    font-size: clamp(1.8rem, 4vw, 2.5rem) !important;
    font-weight: 800 !important;
    margin-bottom: 0.5rem !important;
    text-shadow: 0 2px 4px rgba(0,0,0,0.5) !important;
}

.page-header p {
    font-size: clamp(1rem, 2vw, 1.2rem) !important;
    opacity: 0.9 !important;
    margin: 0 !important;
}

/* Section Headers */
.section-header {
    display: flex !important;
    align-items: center !important;
    gap: 0.5rem !important;
    margin-bottom: 1.5rem !important;
    padding-bottom: 0.5rem !important;
    border-bottom: 2px solid var(--border) !important;
}

.section-header h2, .section-header h3 {
    color: white !important;
    font-weight: 700 !important;
    margin: 0 !important;
    font-size: clamp(1.2rem, 3vw, 1.5rem) !important;
}

/* Metric Cards Responsive */
.metric-grid {
    display: grid !important;
    gap: 1rem !important;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)) !important;
    margin-bottom: 2rem !important;
}

/* Chart Containers */
.chart-container {
    background: var(--card-bg) !important;
    border: 2px solid var(--border) !important;
    border-radius: 16px !important;
    padding: 1.5rem !important;
    margin-bottom: 1.5rem !important;
    box-shadow: 0 8px 32px var(--shadow) !important;
    backdrop-filter: blur(10px) !important;
}

.chart-container h3, .chart-container h4 {
    color: white !important;
    margin-bottom: 1rem !important;
    font-weight: 700 !important;
    text-align: center !important;
}

/* Table Responsive */
.responsive-table {
    overflow-x: auto !important;
    background: var(--card-bg) !important;
    border-radius: 12px !important;
    border: 2px solid var(--border) !important;
    box-shadow: 0 4px 15px var(--shadow) !important;
}

/* Mobile Optimizations */
@media (max-width: 768px) {
    .main-container {
        padding: 0 0.5rem !important;
    }
    
    .responsive-grid {
        grid-template-columns: 1fr !important;
        gap: 1rem !important;
    }
    
    .responsive-flex {
        flex-direction: column !important;
    }
    
    .responsive-flex > * {
        flex: 1 1 auto !important;
    }
    
    .form-row {
        grid-template-columns: 1fr !important;
    }
    
    .metric-grid {
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)) !important;
    }
    
    .page-header {
        padding: 1.5rem 1rem !important;
    }
    
    .responsive-card {
        padding: 1rem !important;
    }
    
    /* Sidebar adjustments for mobile */
    .css-1d391kg, .stSidebar {
        width: 250px !important;
        min-width: 250px !important;
        max-width: 250px !important;
        position: fixed !important;
        z-index: 9999 !important;
    }
    
    /* Button adjustments */
    .stButton > button {
        width: 100% !important;
        padding: 1rem !important;
        font-size: 1rem !important;
    }
    
    /* Form input adjustments */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > div,
    .stNumberInput > div > div > input {
        font-size: 16px !important; /* Prevents zoom on iOS */
    }
}

@media (max-width: 480px) {
    .main-container {
        padding: 0 0.25rem !important;
    }
    
    .responsive-card {
        padding: 0.75rem !important;
        border-radius: 12px !important;
    }
    
    .page-header {
        padding: 1rem 0.5rem !important;
        border-radius: 12px !important;
    }
    
    .metric-grid {
        grid-template-columns: 1fr !important;
        gap: 0.5rem !important;
    }
    
    .chart-container {
        padding: 1rem !important;
        border-radius: 12px !important;
    }
}

/* Tablet Optimizations */
@media (min-width: 769px) and (max-width: 1024px) {
    .responsive-grid {
        grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)) !important;
    }
    
    .metric-grid {
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)) !important;
    }
    
    .form-row {
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)) !important;
    }
}

/* Large Screen Optimizations */
@media (min-width: 1200px) {
    .main-container {
        padding: 0 2rem !important;
    }
    
    .responsive-grid {
        grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)) !important;
        gap: 2rem !important;
    }
    
    .metric-grid {
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)) !important;
        gap: 1.5rem !important;
    }
    
    .responsive-card {
        padding: 2rem !important;
    }
    
    .chart-container {
        padding: 2rem !important;
    }
}

/* Print Styles */
@media print {
    .stApp {
        background: white !important;
        color: black !important;
    }
    
    .responsive-card {
        background: white !important;
        border: 1px solid #ccc !important;
        box-shadow: none !important;
    }
    
    .page-header {
        background: #f0f0f0 !important;
        color: black !important;
    }
}

/* Accessibility Enhancements */
@media (prefers-reduced-motion: reduce) {
    * {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}

/* High Contrast Mode */
@media (prefers-contrast: high) {
    :root {
        --border: #ffffff !important;
        --text: #ffffff !important;
        --primary: #00ffff !important;
        --secondary: #ffff00 !important;
    }
}

/* Focus Indicators */
*:focus {
    outline: 3px solid var(--primary) !important;
    outline-offset: 2px !important;
}

/* Streamlit Specific Responsive Fixes */
.stApp > .main > .block-container {
    padding-top: 1rem !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
    max-width: none !important;
}

@media (max-width: 768px) {
    .stApp > .main > .block-container {
        padding-left: 0.5rem !important;
        padding-right: 0.5rem !important;
    }
}

/* Column Responsive Behavior */
[data-testid="column"] {
    padding: 0.5rem !important;
}

@media (max-width: 768px) {
    [data-testid="column"] {
        padding: 0.25rem !important;
    }
}

/* === DEFINITIVE OVERFLOW & PERSISTENCE FIX === */

/* 1. Force Profile Table to be Contained and Scrollable */
/* This targets the specific container Streamlit uses for dataframes */
div[data-testid="stDataFrame"] {
    width: 100% !important;
    max-width: calc(100vw - 320px) !important; /* Max width = viewport - sidebar - padding */
    overflow-x: auto !important; /* CRITICAL: Makes the table scroll horizontally */
    box-sizing: border-box !important;
}

/* 2. Ensure BMI Cards and Other Columns Behave */
/* This prevents columns from expanding uncontrollably */
div[data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-wrap: wrap !important; /* Allows cards to wrap on smaller screens */
    gap: 1.5rem !important;
}

div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
    flex: 1 1 300px !important; /* Allows columns to grow but also wrap */
    min-width: 300px !important;
}


/* 3. Global Failsafe for ALL Content */
/* This is a powerful rule to prevent ANY element from causing overflow */
.main * {
    max-width: 100% !important;
    box-sizing: border-box !important;
    word-wrap: break-word !important;
}

/* === DEFINITIVE GLOBAL DATAFRAME FIX === */
/* This forces ALL dataframes to be contained and scrollable */
div[data-testid="stDataFrame"] {
    width: 100% !important;
    max-width: calc(100vw - 320px) !important;
    overflow-x: auto !important;
    box-sizing: border-box !important;
}

/* Additional fix for the dataframe table itself */
div[data-testid="stDataFrame"] > div {
    width: 100% !important;
    overflow-x: auto !important;
}

/* ULTIMATE OVERFLOW PREVENTION - FORCES ALL STREAMLIT COMPONENTS */
div[data-testid="stDataFrame"],
div[data-testid="stTable"],
div[data-testid="stMetric"],
div[data-testid="stPlotlyChart"],
div[data-testid="stVegaLiteChart"],
.stDataFrame,
.stTable,
.dataframe {
    width: 100% !important;
    max-width: 100% !important;
    overflow-x: auto !important;
    box-sizing: border-box !important;
}

/* Profile table container (legacy support) */
.profile-table-container {
    width: 100% !important;
    overflow-x: auto !important;
    padding-bottom: 10px;
}

</style>
""", unsafe_allow_html=True)

# Load exercise data
@st.cache_data
def load_exercise_data():
    with open("workout/dist/exercises.json", "r") as f:
        return json.load(f)

# Responsive layout helper functions
def create_responsive_container(content_type="default"):
    """Create responsive container with proper CSS classes"""
    if content_type == "page-header":
        return '<div class="page-header">'
    elif content_type == "section-header":
        return '<div class="section-header">'
    elif content_type == "responsive-grid":
        return '<div class="responsive-grid">'
    elif content_type == "responsive-card":
        return '<div class="responsive-card">'
    elif content_type == "metric-grid":
        return '<div class="metric-grid">'
    elif content_type == "chart-container":
        return '<div class="chart-container">'
    else:
        return '<div class="main-container">'

def close_responsive_container():
    """Close responsive container"""
    return '</div>'

def create_responsive_columns(num_cols, content_list):
    """Create responsive columns with proper content"""
    cols = st.columns(num_cols)
    for i, content in enumerate(content_list):
        if i < len(cols):
            with cols[i]:
                content()

def responsive_metric_card(title, value, delta=None, icon="📊"):
    """Create a responsive metric card"""
    delta_html = f'<div class="metric-trend">{delta}</div>' if delta else ''
    return f"""
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-label">{title}</div>
        {delta_html}
    </div>
    """

# Initialize session state variables
if 'page' not in st.session_state:
    st.session_state.page = 'home'

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    
if 'username' not in st.session_state:
    st.session_state.username = None
    
if 'workout_plan' not in st.session_state:
    st.session_state.workout_plan = None
    
if 'feedback_given' not in st.session_state:
    st.session_state.feedback_given = False

if 'generating_new_plan' not in st.session_state:
    st.session_state.generating_new_plan = False

# Always load user profile into session state if logged in and not already loaded
if st.session_state.logged_in and st.session_state.username and not hasattr(st.session_state, 'user_profile'):
    user_profile = get_user_profile(st.session_state.username)
    if user_profile:
        st.session_state.user_profile = user_profile

# Only reload workout plan if user doesn't have one loaded, or if explicitly requested
# This prevents overwriting manually loaded historical plans
if st.session_state.logged_in and not st.session_state.workout_plan:
    user_profile = get_user_profile(st.session_state.username)
    if user_profile:
        latest_workout_plan = get_workout_plan(user_profile['id'])
        if latest_workout_plan:
            # Build user_data from profile
            user_data_from_profile = {
                'Age': user_profile.get('age'),
                'Gender': user_profile.get('gender'),
                'Height_cm': user_profile.get('height'),
                'Weight_kg': user_profile.get('weight'),
                'Fitness_Level': user_profile.get('fitness_level'),
                'Goal': user_profile.get('goal'),
                'Diet_Preference': user_profile.get('diet'),
                'Cardiac_Issue': user_profile.get('cardiac_issue'),
                'Equipment_Access': user_profile.get('equipment')
            }
            
            st.session_state.workout_plan = {
                'id': latest_workout_plan['id'],
                'plan': latest_workout_plan['plan'],
                'schedule': latest_workout_plan['schedule'],
                'user_data': user_data_from_profile,
                'created_at': latest_workout_plan.get('created_at', '')
            }
            
            print(f"DEBUG: Auto-loaded latest workout plan - ID: {latest_workout_plan['id']}, Plan: {latest_workout_plan['plan']}")
        else:
            st.write("🔍 DEBUG: No workout plan found in database for this user")

# App title with custom styling
st.markdown("""
<style>
    .main-title {
        text-align: center;
        color: var(--text-color);
        background: linear-gradient(90deg, var(--primary-color) -20%, transparent);
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 30px;
    }
    .main-title h1 {
        margin: 0;
        font-size: 2.5em;
    }
</style>
<div class="main-title">
    <h1>FlexIT - AI Workout Planner</h1>
</div>
""", unsafe_allow_html=True)

# LOGIN PAGE
if st.session_state.page == 'login':
    tab1, tab2, tab3 = st.tabs(["Login", "Register", "🛡️ Admin"])
    
    with tab1:
        st.subheader("Login to Your Account")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit_button = st.form_submit_button("Login")
            
            if submit_button:
                if username and password:
                    success, result = login_user(username, password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.success("Login successful!")
                        
                        # Get user profile data
                        user_profile = get_user_profile(username)
                        if user_profile:
                            # Pre-fill the sidebar form with user data
                            st.session_state.user_profile = user_profile
                            
                            # Workout plan will be loaded by centralized logic at app startup
                        
                        st.session_state.page = 'workout'
                        st.rerun()
                    else:
                        st.error(result)
                else:
                    st.error("Please enter both username and password")
    
    with tab2:
        st.subheader("Create a New Account")
        
        with st.form("register_form"):
            new_username = st.text_input("Username", key="reg_username")
            email = st.text_input("Email")
            new_password = st.text_input("Password", type="password", key="reg_password")
            confirm_password = st.text_input("Confirm Password", type="password")
            submit_button = st.form_submit_button("Register")
            
            if submit_button:
                if new_username and email and new_password:
                    if new_password != confirm_password:
                        st.error("Passwords do not match")
                    else:
                        success, message = register_user(new_username, email, new_password)
                        if success:
                            st.success(message)
                            st.info("Please login with your new account")
                        else:
                            st.error(message)
                else:
                    st.error("Please fill in all fields")
    
    with tab3:
        st.subheader("🛡️ Admin Dashboard Login")
        st.info("🔒 Admin access required for dashboard management")
        
        with st.form("admin_login_form"):
            admin_username = st.text_input("👤 Admin Username or Email", placeholder="Enter admin username or email")
            admin_password = st.text_input("🔒 Admin Password", type="password", placeholder="Enter admin password")
            admin_submit = st.form_submit_button("🚀 Login to Admin Dashboard", use_container_width=True)
            
            if admin_submit:
                if admin_username and admin_password:
                    try:
                        from admin_auth import admin_auth
                        success, result = admin_auth.authenticate_admin(admin_username, admin_password)
                        
                        if success:
                            # Store admin session in Streamlit session state
                            st.session_state.admin_logged_in = True
                            st.session_state.admin_user = result
                            st.session_state.admin_session_token = result['session_token']
                            st.success("✅ Admin login successful! Redirecting to dashboard...")
                            st.session_state.page = 'admin_dashboard'
                            st.rerun()
                        else:
                            st.error(f"❌ Admin login failed: {result}")
                    except ImportError:
                        st.error("❌ Admin system not available. Please contact system administrator.")
                else:
                    st.warning("⚠️ Please enter both username and password")
        
        # Default admin credentials info
        st.markdown("---")
        with st.expander("🔧 Default Admin Credentials (First Time Setup)"):
            st.info("""
            **Default Admin Account:**
            - **Username:** `admin`
            - **Email:** `admin@flexit.com`
            - **Password:** `FlexIT@Admin2024`
            
            ⚠️ **IMPORTANT:** Change the default password immediately after first login!
            """)

# Sidebar for user input (always visible)
st.sidebar.header("Your Information")

# Function to calculate BMI and return category and color
def calculate_bmi(height_cm, weight_kg):
    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)
    
    if bmi < 18.5:
        category = "Underweight"
        color = "#3b82f6"  # professional blue
    elif 18.5 <= bmi < 25:
        category = "Normal weight"
        color = "#10b981"  # professional green
    elif 25 <= bmi < 30:
        category = "Overweight"
        color = "#f59e0b"  # professional amber
    else:
        category = "Obese"
        color = "#ef4444"  # professional red
        
    return bmi, category, color

# User input form - only show if no workout plan exists
if not st.session_state.workout_plan:
    with st.sidebar.form("user_input_form"):
        # Only show full form if user is logged in
        if st.session_state.logged_in:
            # If user has profile data, pre-fill the form
            if hasattr(st.session_state, 'user_profile'):
                profile = st.session_state.user_profile
                age = st.number_input("Age", min_value=16, max_value=80, value=profile.get('age', 30) or 30)
                gender = st.selectbox("Gender", options=["Male", "Female", "Other"], index=["Male", "Female", "Other"].index(profile.get('gender', "Male")) if profile.get('gender') else 0)
                height = st.number_input("Height (cm)", min_value=140.0, max_value=220.0, value=profile.get('height', 170.0) or 170.0)
                weight = st.number_input("Weight (kg)", min_value=40.0, max_value=150.0, value=profile.get('weight', 70.0) or 70.0)
                
                # Calculate and display BMI
                bmi, category, color = calculate_bmi(height, weight)
                st.markdown(f"**BMI: {bmi:.1f}** - <span style='color:{color}'>{category}</span>", unsafe_allow_html=True)
                
                fitness_level = st.selectbox("Fitness Level", options=["Beginner", "Intermediate", "Advanced"], index=["Beginner", "Intermediate", "Advanced"].index(profile.get('fitness_level', "Beginner")) if profile.get('fitness_level') else 0)
                goal = st.selectbox("Goal", options=["Strength", "Muscle Gain", "Fat Loss", "Endurance"], index=["Strength", "Muscle Gain", "Fat Loss", "Endurance"].index(profile.get('goal', "Strength")) if profile.get('goal') else 0)
                diet = st.selectbox("Diet Preference", options=["No Specific Preference", "Vegetarian", "Vegan", "Paleo", "Keto", "Omnivore"], index=["No Specific Preference", "Vegetarian", "Vegan", "Paleo", "Keto", "Omnivore"].index(profile.get('diet', "No Specific Preference")) if profile.get('diet') else 0)
                cardiac_issue = st.checkbox("Do you have any cardiac issues?", value=profile.get('cardiac_issue', False))
                equipment = st.selectbox("Equipment Access", options=["Gym Access", "Home Gym (Dumbbells/Bands)", "Limited Equipment", "Bodyweight Only"], index=["Gym Access", "Home Gym (Dumbbells/Bands)", "Limited Equipment", "Bodyweight Only"].index(profile.get('equipment', "Gym Access")) if profile.get('equipment') else 0)
            else:
                age = st.number_input("Age", min_value=16, max_value=80, value=30)
                gender = st.selectbox("Gender", options=["Male", "Female", "Other"])
                height = st.number_input("Height (cm)", min_value=140.0, max_value=220.0, value=170.0)
                weight = st.number_input("Weight (kg)", min_value=40.0, max_value=150.0, value=70.0)
                
                # Calculate and display BMI
                bmi, category, color = calculate_bmi(height, weight)
                st.markdown(f"**BMI: {bmi:.1f}** - <span style='color:{color}'>{category}</span>", unsafe_allow_html=True)
                
                fitness_level = st.selectbox("Fitness Level", options=["Beginner", "Intermediate", "Advanced"])
                goal = st.selectbox("Goal", options=["Strength", "Muscle Gain", "Fat Loss", "Endurance"])
                diet = st.selectbox("Diet Preference", options=["No Specific Preference", "Vegetarian", "Vegan", "Paleo", "Keto", "Omnivore"])
                cardiac_issue = st.checkbox("Do you have any cardiac issues?")
                equipment = st.selectbox("Equipment Access", options=["Gym Access", "Home Gym (Dumbbells/Bands)", "Limited Equipment", "Bodyweight Only"])
            
            submit_button = st.form_submit_button("Generate My Workout Plan")
        else:
            st.info("Please login or register to access workout generation features")
            submit_button = st.form_submit_button("Login to Continue")
            if submit_button:
                st.session_state.page = 'login'
                st.rerun()
else:
    # Responsive, fixed-width sidebar styles (replaces hover-based behavior)
    st.markdown("""
    <style>
    /* Improve color compatibility with Streamlit themes */
    :root { color-scheme: light dark; }
    /* Base sidebar width */
    [data-testid="stSidebar"] {
      width: 320px !important;
      min-width: 320px !important;
      background: var(--secondary-background-color, transparent);
      color: var(--text-color, inherit);
    }
    [data-testid="stSidebar"] * { color: #f1f5f9 !important; }
    [data-testid="stSidebar"] > div {
      padding: 1rem 0.75rem;
    }

    /* Sidebar components look */
    [data-testid="stSidebar"] .stExpander {
      border: 1px solid rgba(127,127,127,0.25);
      border-radius: 10px;
      background: var(--secondary-background-color, inherit);
      margin-bottom: 0.5rem;
    }
    /* Expander header text */
    [data-testid="stSidebar"] .stExpander summary {
      color: #f1f5f9 !important;
      font-weight: 700 !important;
      letter-spacing: 0.2px;
      text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3) !important;
    }
    /* Expander icon inherits theme */
    [data-testid="stSidebar"] .stExpander summary svg {
      fill: var(--text-color, currentColor);
      opacity: 0.75;
    }
    /* FORCE Sidebar Content Containment with Higher Specificity */
    section[data-testid="stSidebar"].stSidebar {
      width: 280px !important;
      min-width: 280px !important;
      max-width: 280px !important;
      overflow-x: hidden !important;
      overflow-y: auto !important;
      box-sizing: border-box !important;
      height: 100vh !important;
      flex-shrink: 0 !important;
    }
    
    section[data-testid="stSidebar"] div[data-testid="stSidebarContent"] {
      width: 100% !important;
      max-width: 100% !important;
      overflow-x: hidden !important;
      box-sizing: border-box !important;
      padding: 0.5rem !important;
      height: auto !important;
    }
    
    section[data-testid="stSidebar"] div[data-testid="stSidebarUserContent"] {
      width: 100% !important;
      max-width: 100% !important;
      overflow-x: hidden !important;
      box-sizing: border-box !important;
      padding: 0.3rem !important;
    }
    
    [data-testid="stSidebar"] .stMarkdown {
      width: 100% !important;
      max-width: 100% !important;
      overflow-x: hidden !important;
      word-wrap: break-word !important;
      box-sizing: border-box !important;
    }
    
    [data-testid="stSidebar"] .stMarkdown > div {
      width: 100% !important;
      max-width: 100% !important;
      overflow-x: hidden !important;
      box-sizing: border-box !important;
    }
    
    /* Force all HTML elements in sidebar to respect boundaries */
    section[data-testid="stSidebar"] * {
      max-width: 100% !important;
      box-sizing: border-box !important;
    }
    
    /* Ultra-compact sidebar elements */
    section[data-testid="stSidebar"] .stElementContainer {
      margin-bottom: 0.3rem !important;
      padding: 0 !important;
    }
    
    section[data-testid="stSidebar"] .stVerticalBlock {
      gap: 0.2rem !important;
    }
    
    section[data-testid="stSidebar"] .stHeading h2 {
      font-size: 1rem !important;
      margin: 0 0 0.5rem 0 !important;
      padding: 0 !important;
    }

    /* Compact Professional Sidebar Buttons */
    [data-testid="stSidebar"] .stButton > button {
      width: 100% !important;
      max-width: 100% !important;
      border-radius: 8px !important;
      background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%) !important;
      border: 2px solid #3b82f6 !important;
      color: #ffffff !important;
      font-weight: 600 !important;
      font-size: 0.9rem !important;
      padding: 0.8rem 0.6rem !important;
      margin: 0.3rem 0 !important;
      transition: all 0.3s ease !important;
      text-align: center !important;
      white-space: normal !important;
      overflow: visible !important;
      text-overflow: clip !important;
      box-sizing: border-box !important;
      height: auto !important;
      min-height: 2.5rem !important;
      line-height: 1.2 !important;
      text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3) !important;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
      background: linear-gradient(135deg, #6366f1 0%, #4338ca 100%) !important;
      border-color: #6366f1 !important;
      color: #ffffff !important;
      transform: translateY(-1px) !important;
      box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4) !important;
    }
    [data-testid="stSidebar"] .stButton > button:focus {
      outline: 2px solid #3b82f6 !important;
      outline-offset: 1px !important;
    }
    [data-testid="stSidebar"] .stButton > button:active {
      transform: translateY(0px) !important;
      box-shadow: 0 2px 6px rgba(59, 130, 246, 0.3) !important;
    }

    /* Theme-aware form controls (checkbox, radio, toggle) */
    :root { --accent: var(--primary-color, #2e7bf6); }
    [data-testid="stSidebar"] input[type="checkbox"],
    [data-testid="stSidebar"] input[type="radio"] {
      accent-color: var(--accent);
    }
    /* Streamlit toggle uses checkbox internally; ensure label contrast */
    [data-testid="stSidebar"] label {
      color: #f1f5f9 !important;
      font-weight: 600 !important;
      text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3) !important;
    }

    /* Tighter label and control spacing */
    [data-testid="stSidebar"] .stCheckbox, 
    [data-testid="stSidebar"] .stRadio, 
    [data-testid="stSidebar"] .stSelectbox {
      margin-bottom: 0.5rem;
    }

    /* Sidebar scrollbar styling */
    [data-testid="stSidebar"] ::-webkit-scrollbar { width: 10px; }
    [data-testid="stSidebar"] ::-webkit-scrollbar-track { background: transparent; }
    [data-testid="stSidebar"] ::-webkit-scrollbar-thumb { background: rgba(127,127,127,0.35); border-radius: 6px; }
    [data-testid="stSidebar"] ::-webkit-scrollbar-thumb:hover { background: rgba(127,127,127,0.5); }

    /* Main content area adjustments */
    .main {
      flex: 1 !important;
      min-width: 0 !important;
      overflow-x: hidden !important;
    }
    
    .main .block-container {
      width: 100% !important;
      max-width: 100% !important;
      padding-left: 1.5rem !important;
      padding-right: 1.5rem !important;
      box-sizing: border-box !important;
      overflow-x: hidden !important;
    }

    /* Responsive adjustments */
    @media (max-width: 1200px) {
      [data-testid="stSidebar"] { 
        width: 260px !important; 
        min-width: 260px !important; 
        max-width: 260px !important;
      }
      .main {
        flex: 1 !important;
        min-width: 0 !important;
      }
    }
    @media (max-width: 992px) {
      [data-testid="stSidebar"] { 
        width: 240px !important; 
        min-width: 240px !important; 
        max-width: 240px !important;
      }
      .main {
        flex: 1 !important;
        min-width: 0 !important;
      }
      [data-testid="stSidebar"] .stExpander { border-radius: 8px; }
    }
    @media (max-width: 768px) {
      [data-testid="stSidebar"] { 
        width: 220px !important; 
        min-width: 220px !important; 
        max-width: 220px !important;
      }
      .main {
        flex: 1 !important;
        min-width: 0 !important;
      }
      [data-testid="stSidebar"] > div { padding: 0.5rem 0.4rem; }
      [data-testid="stSidebar"] .stButton > button { 
        padding: 0.6rem 0.4rem !important; 
        font-size: 0.8rem !important; 
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        line-height: 1.2 !important;
        min-height: 2rem !important;
      }
      .main .block-container { padding-left: 1rem; padding-right: 1rem; }
    }
    @media (max-width: 480px) {
      [data-testid="stSidebar"] { 
        width: 200px !important; 
        min-width: 200px !important; 
        max-width: 200px !important;
      }
      .main {
        flex: 1 !important;
        min-width: 0 !important;
      }
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Sidebar content with professional styling
    with st.sidebar:
        if st.session_state.logged_in:
            user_profile = get_user_profile(st.session_state.username)
            
            # Ultra-Compact User Profile Card
            if user_profile:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(99, 102, 241, 0.15) 100%);
                    border: 2px solid rgba(59, 130, 246, 0.4);
                    border-radius: 12px;
                    padding: 1rem;
                    margin-bottom: 1rem;
                    text-align: center;
                    width: 100%;
                    max-width: 100%;
                    box-sizing: border-box;
                    overflow: hidden;
                ">
                    <div style="
                        background: rgba(59, 130, 246, 0.2);
                        border-radius: 50%;
                        width: 40px;
                        height: 40px;
                        margin: 0 auto 0.5rem auto;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        font-size: 1.3rem;
                    ">👤</div>
                    <h3 style="color: #3b82f6; margin: 0 0 0.3rem 0; font-size: 0.9rem;">Welcome back!</h3>
                    <h2 style="color: white; margin: 0 0 0.5rem 0; font-size: 1.1rem; font-weight: 700; word-wrap: break-word; overflow-wrap: break-word;">{user_profile['username']}</h2>
                    <div style="display: flex; justify-content: space-between; margin-top: 0.5rem; gap: 0.5rem;">
                        <div style="text-align: center; flex: 1; min-width: 0;">
                            <div style="color: #3b82f6; font-size: 0.75rem; font-weight: 600;">LEVEL</div>
                            <div style="color: white; font-size: 0.85rem; font-weight: 500; word-wrap: break-word;">{user_profile.get('fitness_level', 'N/A')}</div>
                        </div>
                        <div style="text-align: center; flex: 1; min-width: 0;">
                            <div style="color: #6366f1; font-size: 0.75rem; font-weight: 600;">GOAL</div>
                            <div style="color: white; font-size: 0.85rem; font-weight: 500; word-wrap: break-word;">{user_profile.get('goal', 'N/A')}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            # Enhanced Navigation Section
            st.markdown("""
            <div style="
                background: rgba(30, 41, 59, 0.6);
                border: 1px solid rgba(59, 130, 246, 0.2);
                border-radius: 8px;
                padding: 0.8rem;
                margin-bottom: 0.8rem;
                width: 100%;
                max-width: 100%;
                box-sizing: border-box;
                overflow: hidden;
            ">
                <h4 style="color: #3b82f6; margin: 0; font-size: 1rem; display: flex; align-items: center;">
                    🚀 <span style="margin-left: 0.5rem;">Quick Navigation</span>
                </h4>
            </div>
            """, unsafe_allow_html=True)
            
            # Enhanced Workout Section
            st.markdown("""
            <div style="
                background: rgba(30, 41, 59, 0.4);
                border-left: 4px solid #3b82f6;
                border-radius: 0 6px 6px 0;
                padding: 0.6rem;
                margin-bottom: 0.5rem;
                width: 100%;
                max-width: 100%;
                box-sizing: border-box;
                overflow: hidden;
            ">
                <h5 style="color: white; margin: 0; font-size: 0.9rem; display: flex; align-items: center;">
                    💪 <span style="margin-left: 0.5rem;">Workouts</span>
                </h5>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🎯 Today", use_container_width=True, key="nav_today"):
                    st.session_state.page = 'workout'
                    st.rerun()
            with col2:
                if st.button("📅 History", use_container_width=True, key="nav_history"):
                    st.session_state.page = 'workout_history'
                    st.rerun()
            
            # Enhanced Plan Management Section
            st.markdown("""
            <div style="
                background: rgba(30, 41, 59, 0.4);
                border-left: 4px solid #6366f1;
                border-radius: 0 6px 6px 0;
                padding: 0.6rem;
                margin-bottom: 0.5rem;
                width: 100%;
                max-width: 100%;
                box-sizing: border-box;
                overflow: hidden;
            ">
                <h5 style="color: white; margin: 0; font-size: 0.9rem; display: flex; align-items: center;">
                    📋 <span style="margin-left: 0.5rem;">Plan Management</span>
                </h5>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🆕 New Plan", use_container_width=True, key="nav_new_plan"):
                    st.session_state.workout_plan = None
                    st.session_state.feedback_given = False
                    st.session_state.generating_new_plan = True
                    st.rerun()
            with col2:
                if st.button("📊 Progress", use_container_width=True, key="nav_progress"):
                    st.session_state.page = 'workout_history'
                    st.rerun()
            
            # Enhanced Settings Section
            st.markdown("""
            <div style="
                background: rgba(30, 30, 60, 0.4);
                border-left: 4px solid #45b7d1;
                border-radius: 0 6px 6px 0;
                padding: 0.6rem;
                margin-bottom: 0.5rem;
                width: 100%;
                max-width: 100%;
                box-sizing: border-box;
                overflow: hidden;
            ">
                <h5 style="color: white; margin: 0; font-size: 0.9rem; display: flex; align-items: center;">
                    ⚙️ <span style="margin-left: 0.5rem;">Settings</span>
                </h5>
            </div>
            """, unsafe_allow_html=True)
            
            # First row - Profile and Admin
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✏️ Profile", use_container_width=True, key="nav_profile"):
                    st.session_state.page = 'edit_profile'
                    st.rerun()
            with col2:
                if st.button("🛡️ Admin", use_container_width=True, key="nav_admin_logged_in"):
                    st.session_state.page = 'admin_login'
                    st.rerun()
            
            # Add some spacing
            st.markdown("<div style='margin: 0.3rem 0;'></div>", unsafe_allow_html=True)
            
            # Second row - Logout (full width)
            if st.button("🚪 Logout", use_container_width=True, key="nav_logout"):
                st.session_state.logged_in = False
                st.session_state.username = None
                st.session_state.workout_plan = None
                st.session_state.page = 'home'
                st.rerun()
            
            # Professional Current Plan Status
            if st.session_state.workout_plan:
                plan_id = st.session_state.workout_plan.get('id')
                if plan_id and user_profile:
                    completed = get_completed_workouts(user_profile['id'], plan_id)
                    completion_rate = (len(completed) / 7) * 100
                    
                    # Show next workout if available
                    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                    next_workout = None
                    for day in days:
                        if not is_workout_completed(user_profile['id'], plan_id, day):
                            next_workout = day
                            break
                    
                    # Professional Current Plan Status - Hybrid approach
                    st.markdown("---")
                    
                    # Enhanced Current Plan Header
                    st.markdown("""
                    <div style="
                        background: linear-gradient(135deg, rgba(69, 183, 209, 0.15) 0%, rgba(150, 206, 180, 0.15) 100%);
                        border: 2px solid rgba(69, 183, 209, 0.4);
                        border-radius: 10px;
                        padding: 1rem;
                        margin-bottom: 0.8rem;
                        width: 100%;
                        max-width: 100%;
                        box-sizing: border-box;
                        overflow: hidden;
                    ">
                        <h4 style="color: #45b7d1; margin: 0; font-size: 1.1rem; text-align: center; font-weight: 600;">
                            📈 Current Plan
                        </h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Enhanced Progress display
                    st.markdown(f"""
                    <div style="
                        display: flex;
                        justify-content: space-between;
                        align-items: center;
                        margin-bottom: 0.8rem;
                        padding: 0.5rem;
                        background: rgba(30, 41, 59, 0.3);
                        border-radius: 8px;
                        width: 100%;
                        box-sizing: border-box;
                    ">
                        <span style="color: white; font-weight: 600; font-size: 1.1rem;">Progress</span>
                        <span style="color: #45b7d1; font-weight: 700; font-size: 1.2rem; white-space: nowrap;">{len(completed)}/7</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Progress bar with native Streamlit
                    st.progress(completion_rate / 100)
                    st.caption(f"**{completion_rate:.1f}% Complete**")
                    
                    # Enhanced Next workout display
                    if next_workout:
                        st.markdown(f"""
                        <div style="
                            background: rgba(150, 206, 180, 0.15);
                            border: 2px solid rgba(150, 206, 180, 0.4);
                            border-radius: 10px;
                            padding: 0.8rem;
                            text-align: center;
                            margin-top: 0.8rem;
                            width: 100%;
                            max-width: 100%;
                            box-sizing: border-box;
                            overflow: hidden;
                        ">
                            <div style="color: #96ceb4; font-size: 0.9rem; font-weight: 600;">NEXT WORKOUT</div>
                            <div style="color: white; font-size: 1.1rem; font-weight: 600; margin-top: 0.3rem; word-wrap: break-word;">{next_workout}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown("""
                        <div style="
                            background: rgba(150, 206, 180, 0.15);
                            border: 2px solid rgba(150, 206, 180, 0.4);
                            border-radius: 10px;
                            padding: 0.8rem;
                            text-align: center;
                            margin-top: 0.8rem;
                            width: 100%;
                            max-width: 100%;
                            box-sizing: border-box;
                            overflow: hidden;
                        ">
                            <div style="color: #96ceb4; font-size: 1rem; font-weight: 600;">🎉 All workouts completed!</div>
                        </div>
                        """, unsafe_allow_html=True)
            
        else:
            # Login/Register prompts for non-logged in users
            st.markdown("### 👋 Welcome to FlexIT")
            st.markdown("Please login or register to access your personalized workout plan.")
            
            # First row - Login and Register
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔑 Login", use_container_width=True, key="nav_login"):
                    st.session_state.page = 'login'
                    st.rerun()
            with col2:
                if st.button("📝 Register", use_container_width=True, key="nav_register"):
                    st.session_state.page = 'login'
                    st.rerun()
            
            # Add some spacing
            st.markdown("<div style='margin: 0.3rem 0;'></div>", unsafe_allow_html=True)
            
            # Second row - Admin (full width)
            if st.button("🛡️ Admin", use_container_width=True, key="nav_admin"):
                st.session_state.page = 'admin_login'
                st.rerun()
    
    # Initialize submit_button as False when form is hidden
    submit_button = False

# Process form submission
if submit_button:
    # Check if user is logged in
    if not st.session_state.logged_in:
        st.warning("Please login or register to access workout generation")
        st.session_state.page = 'login'
        st.rerun()
    else:
        # Prepare user data for prediction
        user_data = {
            'Age': age,
            'Gender': gender,
            'Height_cm': height,
            'Weight_kg': weight,
            'Fitness_Level': fitness_level,
            'Goal': goal,
            'Diet_Preference': diet,
            'Cardiac_Issue': cardiac_issue,
            'Equipment_Access': equipment
        }
        
        # Update user profile in database
        if st.session_state.logged_in:
            update_user_profile(
                st.session_state.username, age, gender, height, weight, 
                fitness_level, goal, diet, cardiac_issue, equipment
            )
            # Refresh user profile in session state after updating
            st.session_state.user_profile = get_user_profile(st.session_state.username)
        
        # Make prediction
        model = load_model()
        plan = predict_plan(model, user_data)
        
        # Generate workout schedule
        exercises = load_exercise_data()
        workout_schedule = generate_workout_schedule(plan, user_data, exercises)

        # Save the new workout plan to the database
        workout_plan_id = None
        if st.session_state.logged_in and 'id' in st.session_state.user_profile:
            user_id = st.session_state.user_profile['id']
            workout_plan_id = save_workout_plan(user_id, plan, workout_schedule)
        
        # Store in session state with workout plan ID
        st.session_state.workout_plan = {
            'id': workout_plan_id,
            'plan': plan,
            'schedule': workout_schedule,
            'user_data': user_data
        }
        st.session_state.feedback_given = False
        st.session_state.generating_new_plan = False
        st.session_state.page = 'workout'
        st.rerun()

# HOME PAGE
if st.session_state.page == 'home':
    # Dark theme CSS with maximum visibility
    st.markdown("""
    <style>
    /* Dark theme base - force dark mode for maximum visibility */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%) !important;
        min-height: 100vh !important;
        color: white !important;
    }

    /* Color palette for dark theme */
    :root {
        --primary: #3b82f6;
        --secondary: #6366f1;
        --accent: #8b5cf6;
        --success: #10b981;
        --warning: #f59e0b;
        --danger: #ef4444;
        --background: #0f172a;
        --background-alt: rgba(30, 41, 59, 0.9);
        --text: #f1f5f9;
        --text-light: rgba(241, 245, 249, 0.8);
        --border: rgba(59, 130, 246, 0.3);
        --shadow: rgba(0, 0, 0, 0.3);
        --card-bg: rgba(30, 41, 59, 0.9);
        --card-hover: rgba(59, 130, 246, 0.1);
    }

    /* Force all text to be white with high contrast */
    h1, h2, h3, h4, h5, h6, p, span, div, label {
        color: white !important;
        text-shadow: 0 1px 2px rgba(0,0,0,0.5) !important;
    }

    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
        color: white !important;
        font-weight: 700 !important;
        text-shadow: 0 2px 4px rgba(0,0,0,0.5) !important;
    }

    .stMarkdown p, .stMarkdown div, .stMarkdown span {
        color: rgba(255, 255, 255, 0.9) !important;
    }

    /* Form inputs - high visibility */
    .stTextInput label, .stSelectbox label, .stNumberInput label, .stTextArea label {
        color: white !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        text-shadow: 0 1px 2px rgba(0,0,0,0.5) !important;
    }

    .stTextInput > div > div > input, .stNumberInput > div > div > input, .stTextArea > div > div > textarea {
        background: rgba(255, 255, 255, 0.95) !important;
        color: #1a1a2e !important;
        border: 3px solid var(--primary) !important;
        border-radius: 12px !important;
        padding: 1rem !important;
        font-size: 1.1rem !important;
        font-weight: 500 !important;
        transition: all 0.3s ease !important;
    }

    .stTextInput > div > div > input:focus, .stNumberInput > div > div > input:focus, .stTextArea > div > div > textarea:focus {
        border-color: var(--secondary) !important;
        box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.3) !important;
        outline: none !important;
        background: white !important;
    }

    .stSelectbox > div > div > div {
        background: rgba(255, 255, 255, 0.95) !important;
        color: #1a1a2e !important;
        border: 3px solid var(--primary) !important;
        border-radius: 12px !important;
        font-weight: 500 !important;
    }

    /* Buttons - vibrant and visible */
    .stButton > button {
        background: linear-gradient(135deg, var(--secondary) 0%, var(--primary) 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.8rem 1.5rem !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        transition: all 0.3s ease !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4) !important;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(59, 130, 246, 0.5) !important;
    }

    /* Sidebar - dark with bright accents */
    .css-1d391kg {
        background: linear-gradient(180deg, #2d3748 0%, #1a202c 100%) !important;
        border-right: 2px solid var(--border) !important;
    }

    .css-1d391kg .stButton > button {
        background: var(--card-bg) !important;
        color: white !important;
        border: 2px solid var(--border) !important;
        border-radius: 12px !important;
        margin: 0.5rem 0 !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }

    .css-1d391kg .stButton > button:hover {
        background: var(--card-hover) !important;
        border-color: var(--primary) !important;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3) !important;
    }

    /* Alerts - high contrast */
    .stSuccess {
        background: rgba(150, 206, 180, 0.2) !important;
        color: #a5d6a7 !important;
        border: 2px solid var(--success) !important;
        border-left: 6px solid var(--success) !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 15px rgba(150, 206, 180, 0.3) !important;
    }

    .stError {
        background: rgba(253, 121, 168, 0.2) !important;
        color: #ffcdd2 !important;
        border: 2px solid var(--danger) !important;
        border-left: 6px solid var(--danger) !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 15px rgba(253, 121, 168, 0.3) !important;
    }

    .stWarning {
        background: rgba(255, 234, 167, 0.2) !important;
        color: #fff3c4 !important;
        border: 2px solid var(--warning) !important;
        border-left: 6px solid var(--warning) !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 15px rgba(255, 234, 167, 0.3) !important;
    }

    .stInfo {
        background: rgba(69, 183, 209, 0.2) !important;
        color: #bbdefb !important;
        border: 2px solid var(--accent) !important;
        border-left: 6px solid var(--accent) !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 15px rgba(69, 183, 209, 0.3) !important;
    }

    /* Professional Metrics Dashboard */
    .dashboard-overview {
        margin-bottom: 2rem;
    }
    
    .dashboard-overview h2 {
        color: var(--text);
        font-size: 1.75rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    
    .overview-subtitle {
        color: var(--text-light);
        font-size: 1rem;
    }

    [data-testid="column"] {
        background: transparent !important;
    }

    [data-testid="stHorizontalBlock"] {
        gap: 1rem;
    }

    .metric-card {
        background: var(--card-bg) !important;
        border: 2px solid var(--border) !important;
        border-radius: 16px !important;
        padding: 1.5rem 1rem !important;
        margin: 0.5rem 0 !important;
        text-align: center !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 8px 32px var(--shadow) !important;
        height: auto !important;
        min-height: 150px !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        backdrop-filter: blur(10px) !important;
    }

    .metric-card > div {
        width: 100% !important;
    }

    .metric-card:hover {
        transform: translateY(-4px) !important;
        box-shadow: 0 12px 40px var(--shadow) !important;
        border-color: var(--primary) !important;
        background: var(--card-hover) !important;
    }

    .metric-icon {
        font-size: 3rem !important;
        color: var(--primary) !important;
        margin-bottom: 1rem !important;
        transition: transform 0.3s ease !important;
        display: block !important;
        filter: drop-shadow(0 4px 8px rgba(0,0,0,0.3)) !important;
    }

    .metric-card:hover .metric-icon {
        transform: scale(1.2) !important;
    }

    .metric-value {
        font-size: 2.8rem !important;
        font-weight: 800 !important;
        color: white !important;
        line-height: 1 !important;
        margin: 0.5rem 0 !important;
        transition: color 0.3s ease !important;
        display: block !important;
        text-shadow: 0 2px 4px rgba(0,0,0,0.5) !important;
    }

    .metric-card:hover .metric-value {
        color: var(--primary) !important;
    }

    .metric-label {
        font-size: 1.1rem !important;
        font-weight: 600 !important;
        color: white !important;
        margin: 0.5rem 0 !important;
        display: block !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
    }

    .metric-trend {
        font-size: 1rem !important;
        color: var(--text-light) !important;
        padding: 0.5rem 1rem !important;
        background: var(--background-alt) !important;
        border-radius: 8px !important;
        margin-top: 1rem !important;
        transition: all 0.3s ease !important;
        display: inline-block !important;
        font-weight: 600 !important;
    }

    .metric-card:hover .metric-trend {
        background: var(--primary) !important;
        color: white !important;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4) !important;
    }

    /* Main container styles */
    .stApp {
        background-color: var(--background);
    }

    /* Professional Hero section with depth */
    .hero-section {
        background: linear-gradient(135deg, var(--secondary), var(--primary)) !important;
        padding: 4rem 2rem !important;
        border-radius: 20px !important;
        margin: 1rem 0 3rem 0 !important;
        color: white !important;
        text-align: center !important;
        box-shadow: 0 12px 40px var(--shadow) !important;
        position: relative !important;
        overflow: hidden !important;
        border: 2px solid rgba(255, 255, 255, 0.1) !important;
        backdrop-filter: blur(10px) !important;
    }

    .hero-section * {
        color: white !important;
        text-shadow: 0 2px 4px rgba(0,0,0,0.5) !important;
    }

    .hero-section::before {
        content: '' !important;
        position: absolute !important;
        top: 0 !important;
        left: 0 !important;
        right: 0 !important;
        bottom: 0 !important;
        background: linear-gradient(45deg, rgba(255,255,255,0.1), transparent) !important;
        pointer-events: none !important;
    }

    .hero-section > * {
        position: relative !important;
        z-index: 1 !important;
    }

    .welcome-text {
        font-size: 2.5rem !important;
        font-weight: 800 !important;
        color: white !important;
        text-shadow: 0 4px 8px rgba(0,0,0,0.5) !important;
        margin-bottom: 1rem !important;
    }

    /* Enhanced feature cards */
    .feature-card {
        background: var(--card-bg) !important;
        padding: 2rem !important;
        border-radius: 16px !important;
        border: 2px solid var(--border) !important;
        margin-bottom: 1.5rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 8px 32px var(--shadow) !important;
        backdrop-filter: blur(10px) !important;
    }

    .feature-card:hover {
        box-shadow: 0 12px 40px var(--shadow) !important;
        border-color: var(--primary) !important;
        transform: translateY(-6px) !important;
        background: var(--card-hover) !important;
    }

    .feature-card h4 {
        color: white !important;
        margin-bottom: 1rem !important;
        font-weight: 700 !important;
        font-size: 1.3rem !important;
    }

    .feature-card p, .feature-card li {
        color: var(--text-light) !important;
        font-size: 1rem !important;
        line-height: 1.6 !important;
    }

    /* Calendar Header and Section Styles */
    .calendar-header {
        background: var(--card-bg);
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        border: 1px solid var(--border);
        box-shadow: 0 2px 8px var(--shadow);
    }

    .calendar-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: var(--text) !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.5rem;
    }

    .calendar-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        background: rgba(74, 222, 128, 0.1);
        color: #4ade80;
        padding: 0.25rem 0.75rem;
        border-radius: 4px;
        font-size: 0.8rem;
        font-weight: 500;
        margin: 0.5rem 0;
        border: 1px solid rgba(74, 222, 128, 0.2);
    }

    .calendar-badge.pending {
        background: rgba(251, 191, 36, 0.1);
        color: #fbbf24;
        border-color: rgba(251, 191, 36, 0.2);
    }

    /* Professional stat cards with enhanced interaction */
    .stat-card {
        background: var(--card-bg);
        color: var(--text);
        padding: 1.5rem;
        border-radius: 6px;
        text-align: center;
        margin: 0.5rem 0;
        border: 1px solid var(--border);
        transition: all 0.2s ease;
        cursor: default;
    }

    .stat-card:hover {
        border-color: var(--accent);
        box-shadow: 0 2px 4px var(--shadow);
        transform: translateY(-2px);
    }

    .stat-card .icon {
        font-size: 2rem;
        color: var(--primary);
        margin-bottom: 0.75rem;
        transition: transform 0.2s ease;
    }

    .stat-card:hover .icon {
        transform: scale(1.1);
    }

    .stat-card .value {
        font-size: 1.75rem;
        font-weight: 600;
        color: var(--text);
        margin: 0.5rem 0;
        transition: color 0.2s ease;
    }

    .stat-card:hover .value {
        color: var(--primary);
    }

    .stat-card .label {
        font-size: 0.875rem;
        color: var(--text-light);
        transition: color 0.2s ease;
    }

    .stat-card:hover .label {
        color: var(--secondary);
    }

    /* Professional welcome text with impact */
    .welcome-text {
        font-size: 2.75rem;
        font-weight: 600;
        margin-bottom: 1rem;
        color: white;
        line-height: 1.2;
        letter-spacing: -0.5px;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }

    .welcome-text span {
        color: rgba(255,255,255,0.9);
        font-weight: 400;
    }

    /* Professional exercise cards */
    .exercise-card {
        background: var(--card-bg);
        border-radius: 6px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        border: 1px solid var(--border);
        transition: all 0.2s ease;
    }

    .exercise-card:hover {
        box-shadow: 0 4px 6px var(--shadow);
    }

    /* Clean tech icons */
    .tech-icon {
        font-size: 1.75rem;
        margin-bottom: 0.75rem;
        color: var(--primary);
    }

    /* Professional CTA button */
    .cta-button {
        background: var(--primary);
        border-radius: 6px;
        padding: 1rem 2rem;
        color: white;
        text-align: center;
        transition: all 0.2s ease;
        border: none;
        font-weight: 500;
    }

    .cta-button:hover {
        background: var(--secondary);
        box-shadow: 0 2px 4px var(--shadow);
    }

    /* Professional Exercise and Workout Sections */
    .workout-section {
        margin: 2rem 0;
    }

    .workout-header {
        display: flex;
        align-items: center;
        gap: 1rem;
        padding: 1rem;
        background: var(--background-alt);
        border-radius: 8px;
        margin-bottom: 1.5rem;
    }

    .workout-number {
        font-size: 1.25rem;
        font-weight: 600;
        color: var(--primary);
    }

    .workout-focus {
        font-size: 1.1rem;
        color: var(--text);
        padding: 0.25rem 0.75rem;
        background: var(--background);
        border-radius: 4px;
    }

    .exercise-card {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: all 0.2s ease;
    }

    .exercise-card:hover {
        border-color: var(--primary);
        box-shadow: 0 2px 4px var(--shadow);
    }

    .exercise-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }

    .exercise-name {
        font-size: 1.1rem;
        font-weight: 500;
        color: var(--text);
        margin: 0;
    }

    .exercise-meta {
        display: flex;
        gap: 1rem;
    }

    .meta-item {
        font-size: 0.9rem;
        color: var(--text-light);
        padding: 0.25rem 0.5rem;
        background: var(--background-alt);
        border-radius: 4px;
    }

    .exercise-images {
        margin: 1.5rem 0;
        border-radius: 8px;
        overflow: hidden;
    }

    .instruction-steps {
        display: flex;
        flex-direction: column;
        gap: 1rem;
        padding: 1rem 0;
    }

    .instruction-step {
        display: flex;
        gap: 1rem;
        padding: 1rem;
        background: var(--background-alt);
        border-radius: 6px;
        transition: all 0.2s ease;
    }

    .instruction-step:hover {
        background: var(--background);
        box-shadow: 0 2px 4px var(--shadow);
    }

    .step-number {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 24px;
        height: 24px;
        background: var(--primary);
        color: white;
        border-radius: 50%;
        font-size: 0.875rem;
        font-weight: 500;
    }

    .step-text {
        flex: 1;
        color: var(--text);
        line-height: 1.5;
    }

    /* Professional typography */
    h1, h2, h3, h4, h5, h6 {
        color: var(--text);
        font-weight: 600;
        margin: 1.5rem 0 1rem 0;
        line-height: 1.3;
    }

    h3 {
        font-size: 1.5rem;
        color: var(--primary);
    }

    h4 {
        font-size: 1.25rem;
        color: var(--text);
    }

    /* Clean image styling */
    img {
        border-radius: 6px;
        border: 1px solid var(--border);
        transition: all 0.2s ease;
    }

    img:hover {
        box-shadow: 0 2px 4px var(--shadow);
    }

    /* Professional list styling */
    ul {
        padding-left: 1.25rem;
        color: var(--text);
    }

    li {
        margin: 0.5rem 0;
        line-height: 1.5;
        color: var(--text-light);
    }

    /* Clean button styling */
    .stButton > button {
        background: var(--primary);
        color: white;
        border: none;
        padding: 0.6rem 1.2rem;
        border-radius: 4px;
        font-weight: 500;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        background: var(--secondary);
        box-shadow: 0 2px 4px var(--shadow);
    }

    /* Professional containers */
    .main .block-container {
        padding: 2rem 1rem;
        max-width: 1200px;
        margin: 0 auto;
    }

    /* Clean dividers */
    hr {
        border: none;
        border-top: 1px solid var(--border);
        margin: 2rem 0;
    }

    /* Professional text styles */
    p {
        color: var(--text-light);
        line-height: 1.6;
        margin-bottom: 1rem;
    }

    /* Clean metrics */
    .metric-value {
        font-size: 1.5rem;
        font-weight: 600;
        color: var(--primary);
    }

    .metric-label {
        font-size: 0.875rem;
        color: var(--text-light);
    }

    /* Professional alerts with subtle interaction */
    .stAlert {
        border-radius: 4px;
        border: 1px solid var(--border);
        transition: all 0.2s ease;
    }

    .stAlert:hover {
        border-color: var(--accent);
        box-shadow: 0 2px 4px var(--shadow);
    }

    /* Clean progress bars with animation */
    .stProgress > div > div {
        background-color: var(--primary);
        transition: all 0.3s ease;
    }

    .stProgress:hover > div > div {
        background-color: var(--accent);
    }

    /* Professional data display with hover states */
    .dataframe {
        border: 1px solid var(--border);
        border-radius: 4px;
        transition: all 0.2s ease;
    }

    .dataframe:hover {
        border-color: var(--accent);
        box-shadow: 0 2px 4px var(--shadow);
    }

    .dataframe th {
        background-color: var(--background);
        font-weight: 500;
        transition: background-color 0.2s ease;
    }

    .dataframe:hover th {
        background-color: var(--background-alt);
    }

    /* Gym-themed Calendar Styles */
    .workout-history-tabs {
        margin-top: 0.75rem;
        background: #121212;
        border-radius: 8px;
        padding: 1rem;
    }
    
    /* Calendar Grid Layout */
    .calendar-grid {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        gap: 0.5rem;
        margin-top: 0.5rem;
        background: #1a1a1a;
        padding: 0.5rem;
        border-radius: 6px;
    }
    
    /* Day Headers */
    .day-header {
        text-align: center;
        padding: 0.5rem;
        background: #242424;
        border-radius: 4px;
        color: #fff;
        font-weight: 600;
        font-size: 0.9rem;
        letter-spacing: 0.5px;
    }
    
    /* Calendar Cells */
    .calendar-cell {
        background: linear-gradient(145deg, #1a1a1a, #222);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 6px;
        padding: 0.75rem;
        min-height: 100px;
        transition: all 0.2s ease;
        text-align: center;
        display: flex;
        flex-direction: column;
        justify-content: center;
        color: #fff;
        position: relative;
        overflow: hidden;
    }

    .calendar-cell::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(45deg, transparent, rgba(255, 255, 255, 0.03));
        pointer-events: none;
    }
    
    /* Completed Cell Style */
    .calendar-cell.completed {
        background: linear-gradient(145deg, #1c3928, #234732);
        border-color: #2d5a3f;
    }
    
    /* Pending Cell Style */
    .calendar-cell.pending {
        background: linear-gradient(145deg, #1f2937, #1a202c);
        border-color: #2d3748;
    }

    .calendar-cell:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        border-color: rgba(255, 255, 255, 0.1);
    }

    .calendar-cell:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 6px var(--shadow);
    }

    /* Calendar Cell Content */
    .cell-content {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 0.25rem;
        position: relative;
        z-index: 1;
    }

    .cell-icon {
        font-size: 1.25rem;
        margin-bottom: 0.15rem;
        opacity: 0.9;
        color: #4ade80;
        text-shadow: 0 0 10px rgba(74, 222, 128, 0.3);
    }

    .cell-date {
        font-weight: 600;
        font-size: 0.85rem;
        color: #fff;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .cell-status {
        font-size: 0.75rem;
        font-weight: 500;
        color: rgba(255, 255, 255, 0.9);
        background: rgba(0, 0, 0, 0.3);
        padding: 0.15rem 0.4rem;
        border-radius: 3px;
        margin: 0.15rem 0;
        backdrop-filter: blur(4px);
    }

    .cell-details {
        display: flex;
        flex-direction: column;
        gap: 0.15rem;
        margin-top: 0.15rem;
        text-align: center;
    }

    .detail-item {
        font-size: 0.7rem;
        color: rgba(255, 255, 255, 0.9);
        background: rgba(0, 0, 0, 0.3);
        padding: 0.1rem 0.3rem;
        border-radius: 3px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        backdrop-filter: blur(4px);
    }

    /* Gym-themed Tab Styles */
    .workout-tab {
        background: #1a1a1a;
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 6px;
        padding: 0.75rem;
        margin-bottom: 0.75rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
    }

    .workout-tab-header {
        color: #fff;
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .workout-stat {
        background: rgba(0, 0, 0, 0.3);
        padding: 0.4rem;
        border-radius: 4px;
        color: #fff;
        margin: 0.2rem 0;
        display: flex;
        justify-content: space-between;
        align-items: center;
        backdrop-filter: blur(4px);
        border: 1px solid rgba(255, 255, 255, 0.05);
    }

    /* Exercise and Status Indicators */
    .exercise-count {
        font-size: 0.7rem;
        color: #4ade80;
        background: rgba(74, 222, 128, 0.1);
        padding: 0.1rem 0.3rem;
        border-radius: 3px;
        margin: 0.1rem 0;
    }

    .status-badge {
        font-size: 0.7rem;
        font-weight: 600;
        padding: 0.1rem 0.3rem;
        border-radius: 3px;
        text-transform: uppercase;
    }

    .status-badge.completed {
        background: rgba(74, 222, 128, 0.2);
        color: #4ade80;
        border: 1px solid rgba(74, 222, 128, 0.3);
    }

    .status-badge.pending {
        background: rgba(251, 191, 36, 0.2);
        color: #fbbf24;
        border: 1px solid rgba(251, 191, 36, 0.3);
    }

    /* Professional tech stack cards */
    .tech-card {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.3s ease;
        height: 100%;
        box-shadow: 0 2px 8px var(--shadow);
    }

    .tech-card:hover {
        border-color: var(--accent);
        box-shadow: 0 8px 24px var(--shadow);
        transform: translateY(-4px);
    }

    .tech-card .icon {
        font-size: 2rem;
        color: var(--primary);
        margin-bottom: 1rem;
        transition: transform 0.3s ease;
    }

    .tech-card:hover .icon {
        transform: scale(1.1);
    }

    .tech-card h4 {
        color: var(--text) !important;
        font-size: 1.125rem;
        font-weight: 500;
        margin-bottom: 1rem;
        transition: color 0.3s ease;
    }

    .tech-card:hover h4 {
        color: var(--primary) !important;
    }

    .tech-card ul {
        list-style: none;
        padding: 0;
        margin: 0;
    }

    .tech-card li {
        color: var(--text-light) !important;
        font-size: 0.875rem;
        margin: 0.5rem 0;
        transition: color 0.3s ease;
    }

    .tech-card:hover li {
        color: var(--text) !important;
    }
    </style>
    """, unsafe_allow_html=True)

    # Hero Section
    if st.session_state.logged_in:
        user_profile = get_user_profile(st.session_state.username)
        if user_profile:
            st.markdown(f"""
            <div class="hero-section">
                <div class="welcome-text">👋 Welcome back, {user_profile['username']}!</div>
                <p style="font-size: 1.4rem; margin: 1.5rem 0; font-weight: 300;">Your Personal AI Fitness Journey</p>
                <div style="display: flex; justify-content: center; gap: 2rem; margin: 2rem 0;">
                    <div style="text-align: center;">
                        <div style="font-size: 2.5rem;">🎯</div>
                        <div style="font-size: 1.1rem; font-weight: 600;">{user_profile.get('goal', 'Set Goal')}</div>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-size: 2.5rem;">💪</div>
                        <div style="font-size: 1.1rem; font-weight: 600;">{user_profile.get('fitness_level', 'Set Level')}</div>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-size: 2.5rem;">🏋️‍♂️</div>
                        <div style="font-size: 1.1rem; font-weight: 600;">{user_profile.get('equipment', 'Set Equipment')}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="hero-section">
                <div class="welcome-text">👋 Welcome back, {st.session_state.username}!</div>
                <p style="font-size: 1.2rem; opacity: 0.9;">Continue your fitness journey with FlexIT</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="hero-section">
            <div class="welcome-text">Professional Fitness Management</div>
            <p style="font-size: 1.25rem; margin: 1rem 0; font-weight: 400; color: rgba(255,255,255,0.9);">Transform your fitness journey with enterprise-grade AI technology</p>
            <div style="display: flex; justify-content: center; gap: 3rem; margin: 3rem 0;">
                <div class="stat-card" style="background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2);">
                    <div class="icon">🎯</div>
                    <div class="value" style="color: white;">Smart Goals</div>
                    <div class="label" style="color: rgba(255,255,255,0.8);">Personalized Plans</div>
                </div>
                <div class="stat-card" style="background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2);">
                    <div class="icon">🤖</div>
                    <div class="value" style="color: white;">AI-Powered</div>
                    <div class="label" style="color: rgba(255,255,255,0.8);">Advanced Analytics</div>
                </div>
                <div class="stat-card" style="background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2);">
                    <div class="icon">📈</div>
                    <div class="value" style="color: white;">Real-time</div>
                    <div class="label" style="color: rgba(255,255,255,0.8);">Progress Tracking</div>
                </div>
            </div>
            <div style="margin-top: 2rem;">
                <button class="cta-button" style="background: white; color: var(--primary); padding: 0.8rem 2.5rem; font-size: 1.1rem; border-radius: 4px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);" onclick="document.querySelector('[data-testid=\'stSidebar\'] button[key=\'nav_login\']').click()">
                    Get Started 
                    <span style="margin-left: 0.5rem;">→</span>
                </button>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Interactive Features Section
    st.markdown("### 🚀 Your Fitness Journey Starts Here")
    
    # How It Works - Interactive Cards
    st.markdown("#### How It Works")
    process_cols = st.columns(5)
    
    process_steps = [
        {"icon": "👤", "title": "Profile Analysis", "desc": "Smart profile creation based on your goals"},
        {"icon": "🤖", "title": "AI Prediction", "desc": "Advanced ML model analyzes your data"},
        {"icon": "📋", "title": "Custom Plan", "desc": "Get your 7-day personalized schedule"},
        {"icon": "🎯", "title": "Detailed Guide", "desc": "Visual instructions for perfect form"},
        {"icon": "📈", "title": "Track Progress", "desc": "Continuous improvement with AI"}
    ]
    
    for col, step in zip(process_cols, process_steps):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <div style="font-size: 2rem; text-align: center;">{step['icon']}</div>
                <h4 style="text-align: center; margin: 0.5rem 0;">{step['title']}</h4>
                <p style="text-align: center; font-size: 0.9rem;">{step['desc']}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Key Features with Icons
    st.markdown("#### 💪 Key Features")
    feature_cols = st.columns(3)
    
    features = [
        {
            "icon": "🎯",
            "title": "Smart Personalization",
            "points": [
                "AI-driven workout plans",
                "Adapts to your fitness level",
                "Goal-specific training"
            ]
        },
        {
            "icon": "⚡",
            "title": "Advanced Technology",
            "points": [
                "Machine learning algorithms",
                "Real-time plan adjustments",
                "Progress tracking"
            ]
        },
        {
            "icon": "🛡️",
            "title": "Health & Safety",
            "points": [
                "Form guidance with images",
                "Health condition consideration",
                "Equipment flexibility"
            ]
        }
    ]
    
    for col, feature in zip(feature_cols, features):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <div style="font-size: 2.5rem; text-align: center;">{feature['icon']}</div>
                <h4 style="text-align: center; margin: 0.5rem 0;">{feature['title']}</h4>
                <ul style="list-style-type: none; padding-left: 0;">
                    {"".join(f'<li style="margin: 0.5rem 0;"><i class="fas fa-check"></i> {point}</li>' for point in feature['points'])}
                </ul>
            </div>
            """, unsafe_allow_html=True)
    
    # Call to Action for non-logged in users
    if not st.session_state.logged_in:
        st.markdown("""
        <div style="text-align: center; margin: 2rem 0;">
            <div class="feature-card cta-button">
                <h3>Ready to Start Your Fitness Journey?</h3>
                <p>Create your account now to get your personalized AI-powered workout plan!</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🚀 Join FlexIT Now", use_container_width=True):
                st.session_state.page = 'login'
                st.rerun()
    
    # Exercise Showcase Section
    st.markdown("#### 🏋️‍♂️ Featured Exercises")
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <p>Explore our comprehensive database of professional exercises with detailed instructions and visual guidance.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Display 3 random exercises as examples
    exercises = load_exercise_data()
    import random
    sample_exercises = random.sample(exercises, 3)
    
    exercise_cols = st.columns(3)
    for col, exercise in zip(exercise_cols, sample_exercises):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <h4 style="text-align: center; color: var(--primary) !important;">{exercise['name']}</h4>
                <p style="text-align: center; color: var(--text-light) !important;"><strong>Level:</strong> {exercise['level'].title()}</p>
                <p style="text-align: center; color: var(--text-light) !important;"><strong>Target:</strong> {', '.join(exercise['primaryMuscles'])}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Display exercise images with enhanced styling
            if 'images' in exercise and exercise['images']:
                if len(exercise['images']) > 0:
                    image_path1 = os.path.join("workout/exercises", exercise['images'][0])
                    if os.path.exists(image_path1):
                        image1 = Image.open(image_path1)
                        st.image(image1, use_column_width=True, caption="Starting Position")
                
                if len(exercise['images']) > 1:
                    image_path2 = os.path.join("workout/exercises", exercise['images'][1])
                    if os.path.exists(image_path2):
                        image2 = Image.open(image_path2)
                        st.image(image2, use_column_width=True, caption="Ending Position")
    
    # Technology and AI Section
    st.markdown("---")
    st.markdown("#### 🤖 Powered by Advanced AI")
    
    # Get and display model accuracy
    accuracy = get_model_accuracy()
    accuracy_percentage = f"{accuracy:.1%}"
    
    tech_metrics_cols = st.columns(4)
    
    # Display key metrics in styled cards
    metrics = [
        {"icon": "🎯", "value": accuracy_percentage, "label": "Model Accuracy"},
        {"icon": "💪", "value": "1000+", "label": "Exercise Database"},
        {"icon": "🧠", "value": "Advanced ML", "label": "AI Technology"},
        {"icon": "📈", "value": "Real-time", "label": "Adaptations"}
    ]
    
    for col, metric in zip(tech_metrics_cols, metrics):
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div style="font-size: 2rem;">{metric['icon']}</div>
                <div style="font-size: 1.5rem; font-weight: bold;">{metric['value']}</div>
                <div style="font-size: 0.9rem;">{metric['label']}</div>
            </div>
            """, unsafe_allow_html=True)
    
    # Technology Stack Details
    st.markdown("#### 🛠️ Technology Stack")
    tech_cols = st.columns(4)
    
    tech_stack = [
        {
            "icon": "📊",
            "title": "Data Processing",
            "items": ["Pandas", "NumPy", "Custom Datasets"]
        },
        {
            "icon": "🤖",
            "title": "Machine Learning",
            "items": ["Scikit-learn", "Random Forest", f"{accuracy_percentage} Accuracy"]
        },
        {
            "icon": "🔄",
            "title": "Real-time Analysis",
            "items": ["NLP Processing", "Feedback Analysis", "Adaptive Planning"]
        },
        {
            "icon": "🛡️",
            "title": "Security",
            "items": ["Secure Auth", "Data Protection", "Profile Privacy"]
        }
    ]
    
    for col, tech in zip(tech_cols, tech_stack):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <div class="tech-icon">{tech['icon']}</div>
                <h4 style="text-align: center;">{tech['title']}</h4>
                <ul style="list-style-type: none; padding-left: 0;">
                    {"".join(f'<li style="margin: 0.3rem 0; text-align: center;">{item}</li>' for item in tech['items'])}
                </ul>
            </div>
            """, unsafe_allow_html=True)
    

    
    # Call to action
    st.markdown("### Ready to Get Started?")
    if not st.session_state.logged_in:
        st.markdown("Create an account or log in to save your personalized workout plans!")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Register Now"):
                st.session_state.page = 'login'
                st.rerun()
        with col2:
            if st.button("Login"):
                st.session_state.page = 'login'
                st.rerun()
    else:
        # Enhanced personalized call to action for logged-in users
        user_profile = get_user_profile(st.session_state.username)
        if user_profile:
            st.markdown(f"**{user_profile['username']}**, you're all set! Fill out your information in the sidebar and click 'Generate My Workout Plan' to create your personalized fitness routine!")
        else:
            st.markdown(f"**{st.session_state.username}**, you're all set! Fill out your information in the sidebar and click 'Generate My Workout Plan' to create your personalized fitness routine!")
        
        if st.button("Create My Workout Plan", key="home_create_workout_btn"):
            st.session_state.page = 'workout'
            st.rerun()

# WORKOUT PLAN PAGE
elif st.session_state.page == 'workout':
    if not st.session_state.logged_in:
        st.warning("Please login or register to access your workout plan")
        st.session_state.page = 'login'
        st.rerun()
        
    # Force reload workout plan from database to ensure we have the latest
    if st.session_state.logged_in:
        user_profile = get_user_profile(st.session_state.username)
        if user_profile:
            latest_workout_plan = get_workout_plan(user_profile['id'])
            if latest_workout_plan:
                # Preserve user_data if it exists in current session
                existing_user_data = None
                if hasattr(st.session_state, 'workout_plan') and st.session_state.workout_plan:
                    existing_user_data = st.session_state.workout_plan.get('user_data')
                
                st.session_state.workout_plan = latest_workout_plan
                
                # Restore user_data if it was preserved
                if existing_user_data:
                    st.session_state.workout_plan['user_data'] = existing_user_data
                
                print(f"DEBUG: Reloaded latest workout plan - ID: {latest_workout_plan['id']}, Plan: {latest_workout_plan['plan']}")
    
    if st.session_state.workout_plan:
        st.header(f"Your Personalized Workout Plan: {st.session_state.workout_plan['plan']}")
        
        # Display user profile summary
        st.subheader("Your Profile")
        
        # Get current user profile data for BMI calculation
        current_user_profile = get_user_profile(st.session_state.username)
        
        if current_user_profile and 'height' in current_user_profile and 'weight' in current_user_profile:
            # Use current user profile data
            user_data_for_display = {
                'Age': current_user_profile.get('age', 'N/A'),
                'Gender': current_user_profile.get('gender', 'N/A'),
                'Height_cm': current_user_profile.get('height', 170),
                'Weight_kg': current_user_profile.get('weight', 70),
                'Fitness_Level': current_user_profile.get('fitness_level', 'N/A'),
                'Goal': current_user_profile.get('goal', 'N/A'),
                'Diet_Preference': current_user_profile.get('diet', 'N/A'),
                'Cardiac_Issue': current_user_profile.get('cardiac_issue', False),
                'Equipment_Access': current_user_profile.get('equipment', 'N/A')
            }
            
            user_profile_df = pd.DataFrame([user_data_for_display])
            st.markdown('<div class="profile-table-container">', unsafe_allow_html=True)
            st.dataframe(user_profile_df)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Calculate and display detailed BMI information using current profile
            bmi, category, color = calculate_bmi(current_user_profile['height'], current_user_profile['weight'])
        else:
            # Fallback: try to use workout plan user_data if available
            workout_user_data = st.session_state.workout_plan.get('user_data', {})
            if workout_user_data and 'Height_cm' in workout_user_data and 'Weight_kg' in workout_user_data:
                user_profile_df = pd.DataFrame([workout_user_data])
                st.dataframe(user_profile_df)
                bmi, category, color = calculate_bmi(workout_user_data['Height_cm'], workout_user_data['Weight_kg'])
            else:
                # No valid data available
                st.info("Profile data not available. Please update your profile to see BMI analysis.")
                bmi, category, color = 25.0, "Normal", "#2ecc71"  # Default values
        
        st.subheader("Your BMI Analysis")
        
        # Create a more balanced layout with better spacing
        col1, col2 = st.columns([1, 1], gap="large")
        
        with col1:
            # Enhanced BMI value display
            st.markdown("""
            <div style="background: rgba(30, 41, 59, 0.9); border: 2px solid #3b82f6; border-radius: 16px; padding: 2rem; text-align: center; margin-bottom: 1rem;">
                <h4 style="color: #3b82f6; margin-bottom: 0.5rem;">BMI Value</h4>
                <h1 style="color: #3b82f6; font-size: 3rem; font-weight: 800; margin: 0;">{:.1f}</h1>
            </div>
            """.format(bmi), unsafe_allow_html=True)
            
            # Category display with better styling
            st.markdown(f"""
            <div style="background: rgba(30, 41, 59, 0.9); border: 2px solid {color}; border-radius: 12px; padding: 1rem; text-align: center; margin-top: 1rem;">
                <h3 style="color: {color}; margin: 0;">Category: {category}</h3>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            # Enhanced BMI Range visualization
            st.markdown("""
            <div style="background: rgba(30, 41, 59, 0.9); border: 2px solid rgba(59, 130, 246, 0.3); border-radius: 16px; padding: 2rem;">
                <h4 style="color: white; text-align: center; margin-bottom: 1.5rem;">BMI Range</h4>
            """, unsafe_allow_html=True)
            
            # Calculate position in BMI range (from 15 to 40)
            bmi_min, bmi_max = 15, 40
            bmi_range = bmi_max - bmi_min
            bmi_position = min(max((bmi - bmi_min) / bmi_range, 0), 1)
            
            # Display the enhanced progress bar
            st.progress(bmi_position)
            
            # Display BMI range markers with better styling
            st.markdown("""
            <div style="display: flex; justify-content: space-between; margin-top: 0.5rem; font-size: 0.9rem; color: #ffffff;">
                <span>15</span>
                <span>18.5</span>
                <span>25</span>
                <span>30</span>
                <span>40</span>
            </div>
            """, unsafe_allow_html=True)
            
            # Display BMI category ranges with improved design
            st.markdown("""
            <div style="display: flex; justify-content: space-between; margin-top: 1rem; border-radius: 8px; overflow: hidden;">
                <div style="flex: 1; text-align: center; background-color: #3498db; color: white; font-size: 0.75em; padding: 8px 4px;">Underweight</div>
                <div style="flex: 1; text-align: center; background-color: #2ecc71; color: white; font-size: 0.75em; padding: 8px 4px;">Normal</div>
                <div style="flex: 1; text-align: center; background-color: #f39c12; color: white; font-size: 0.75em; padding: 8px 4px;">Overweight</div>
                <div style="flex: 1; text-align: center; background-color: #e74c3c; color: white; font-size: 0.75em; padding: 8px 4px;">Obese</div>
            </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Health recommendations based on BMI
        st.subheader("Health Recommendations")
        if bmi < 18.5:
            st.info("Consult consulting with a nutritionist about healthy weight gain strategies. Focus on strength training and adequate protein intake.")
        elif 18.5 <= bmi < 25:
            st.success("Your BMI is in the healthy range. Continue with your current fitness routine and balanced diet.")
        elif 25 <= bmi < 30:
            st.warning("Consider incorporating more cardio exercises and monitoring caloric intake to achieve a healthier weight.")
        else:
            st.error("Please consult with a healthcare provider. Focus on low-impact exercises and gradual, sustainable weight loss.")
        
        # Nutrition Section - AI-Powered Meal Planning
        st.markdown("---")
        st.subheader("🍎 Nutrition & Meal Planning (AI-Powered)")
        
        # Initialize session state for meal plan
        if 'meal_plan' not in st.session_state:
            st.session_state.meal_plan = None
        if 'meal_plan_loading' not in st.session_state:
            st.session_state.meal_plan_loading = False
        
        # Check if Gemini is available
        gemini_available = gemini_nutrition_client.is_available()
        if not gemini_available:
            st.warning("⚠️ AI meal planning requires Google API key. Set GOOGLE_API_KEY in secrets.")
            st.info("💡 Using basic meal suggestions instead.")
            
            # Debug section for troubleshooting
            with st.expander("🔧 Debug Information", expanded=False):
                st.write("**Current Status:**")
                st.write(f"• API Key Available: {gemini_nutrition_client.api_key is not None}")
                st.write(f"• Model Initialized: {gemini_nutrition_client.model is not None}")
                st.write(f"• Current Model: {gemini_nutrition_client.get_current_model_name()}")
                st.write(f"• Client Available: {gemini_nutrition_client.is_available()}")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button("🔍 List Models", key="debug_models"):
                        with st.spinner("Checking available models..."):
                            available_models = gemini_nutrition_client.list_available_models()
                            if available_models:
                                st.success("✅ Available models:")
                                for model in available_models:
                                    st.write(f"• {model}")
                            else:
                                st.error("❌ No models available or API key issue")
                
                with col2:
                    if st.button("🔄 Reinitialize", key="debug_reinit"):
                        with st.spinner("Reinitializing client..."):
                            success = gemini_nutrition_client.reinitialize()
                            if success:
                                st.success("✅ Client reinitialized successfully!")
                                st.rerun()
                            else:
                                st.error("❌ Reinitialization failed")
                
                with col3:
                    if st.button("🧪 Test Model", key="debug_test"):
                        if gemini_nutrition_client.is_available():
                            try:
                                with st.spinner("Testing model..."):
                                    test_response = gemini_nutrition_client.model.generate_content("Hello, test message")
                                    st.success("✅ Model test successful!")
                                    st.write(f"Response: {test_response.text[:100]}...")
                            except Exception as e:
                                st.error(f"❌ Model test failed: {str(e)}")
                        else:
                            st.error("❌ Client not available for testing")
        
        # Generate Meal Plan Button
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🤖 Generate AI Meal Plan", use_container_width=True, key="generate_meals_main"):
                if st.session_state.workout_plan:
                    st.session_state.meal_plan_loading = True
                    with st.spinner("🧠 AI is creating your personalized meal plan..."):
                        st.session_state.meal_plan = gemini_nutrition_client.generate_weekly_meal_plan(
                            current_user_profile, st.session_state.workout_plan
                        )
                    st.session_state.meal_plan_loading = False
                    st.success("✅ Meal plan generated!")
                    st.rerun()
                else:
                    st.warning("Generate a workout plan first to get aligned meal suggestions!")
        
        with col2:
            if st.button("🍽️ Today's Nutrition", use_container_width=True, key="todays_nutrition_main"):
                if st.session_state.workout_plan:
                    # Get today's workout for nutrition advice
                    from datetime import datetime
                    today = datetime.now().strftime('%A')
                    today_workout = st.session_state.workout_plan.get('schedule', {}).get(today, [])
                    
                    if today_workout:
                        advice = gemini_nutrition_client.get_nutrition_advice(current_user_profile, today_workout[0])
                        st.markdown("**Today's Nutrition Advice:**")
                        st.markdown(advice)
                    else:
                        st.info("No workout scheduled for today - focus on recovery nutrition!")
                else:
                    st.warning("Generate a workout plan first!")
        
        # Display Meal Plan if available
        if st.session_state.meal_plan and not st.session_state.meal_plan_loading:
            meal_data = st.session_state.meal_plan
            
            # Meal Plan Overview
            st.markdown("#### 📅 This Week's Meal Plan")
            
            # Show current day's meals
            from datetime import datetime
            today = datetime.now().strftime('%A')
            
            if today in meal_data.get('meal_plan', {}):
                today_meals = meal_data['meal_plan'][today]
                st.markdown(f"**Today ({today}):**")
                
                # Display today's meals in a compact format
                meal_cols = st.columns(3)
                meals = ['breakfast', 'lunch', 'dinner']
                
                for i, meal_type in enumerate(meals):
                    if meal_type in today_meals:
                        meal = today_meals[meal_type]
                        with meal_cols[i]:
                            st.markdown(f"**{meal_type.title()}**")
                            st.caption(f"{meal['name']}")
                            st.caption(f"🔥 {meal.get('calories', 'N/A')} cal")
            
            # Meal Plan Tabs
            tab1, tab2, tab3 = st.tabs(["📋 Full Plan", "🛒 Grocery List", "🔄 Alternatives"])
            
            with tab1:
                # Show full week meal plan
                days_meal = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                selected_day = st.selectbox("Select Day:", days_meal, index=days_meal.index(today) if today in days_meal else 0)
                
                if selected_day in meal_data.get('meal_plan', {}):
                    day_meals = meal_data['meal_plan'][selected_day]
                    
                    for meal_type in ['breakfast', 'lunch', 'dinner']:
                        if meal_type in day_meals:
                            meal = day_meals[meal_type]
                            with st.container():
                                st.markdown(f"**{meal_type.title()}:** {meal['name']}")
                                col1, col2, col3, col4 = st.columns(4)
                                with col1:
                                    st.caption(f"🔥 {meal.get('calories', 'N/A')} cal")
                                with col2:
                                    st.caption(f"🥩 {meal.get('protein', 'N/A')}g protein")
                                with col3:
                                    st.caption(f"🍞 {meal.get('carbs', 'N/A')}g carbs")
                                with col4:
                                    st.caption(f"🥑 {meal.get('fat', 'N/A')}g fat")
                                
                                # Meal swap functionality
                                if st.button(f"🔄 Get alternatives", key=f"swap_main_{selected_day}_{meal_type}"):
                                    dietary_restrictions = []
                                    if current_user_profile.get('diet') and current_user_profile['diet'] != 'No Specific Preference':
                                        dietary_restrictions.append(current_user_profile['diet'])
                                    
                                    alternatives = gemini_nutrition_client.get_meal_swaps(
                                        meal['name'], 
                                        dietary_restrictions, 
                                        current_user_profile.get('goal', 'General Health')
                                    )
                                    
                                    if alternatives:
                                        st.markdown("**Alternatives:**")
                                        for alt in alternatives:
                                            st.markdown(f"• {alt}")
                    
                    # Show snacks if available
                    if 'snacks' in day_meals and day_meals['snacks']:
                        st.markdown("**Snacks:**")
                        for snack in day_meals['snacks']:
                            st.markdown(f"• {snack['name']} ({snack.get('calories', 'N/A')} cal)")
            
            with tab2:
                # Grocery List
                grocery_list = meal_data.get('grocery_list', {})
                st.markdown("#### 🛒 Weekly Grocery List")
                
                for category, items in grocery_list.items():
                    if items:
                        st.markdown(f"**{category.title()}:**")
                        for item in items:
                            st.markdown(f"• {item}")
                        st.markdown("")
            
            with tab3:
                # Meal Alternatives
                alternatives = meal_data.get('meal_alternatives', {})
                st.markdown("#### 🔄 Meal Alternatives")
                
                for meal_type, options in alternatives.items():
                    if options:
                        st.markdown(f"**{meal_type.replace('_', ' ').title()}:**")
                        for option in options:
                            st.markdown(f"• {option}")
                        st.markdown("")
            
            # Nutrition Tips
            if 'nutrition_tips' in meal_data and meal_data['nutrition_tips']:
                st.markdown("#### 💡 Nutrition Tips")
                for tip in meal_data['nutrition_tips']:
                    st.info(tip)
            
            # Clear meal plan option
            if st.button("🗑️ Clear Meal Plan", key="clear_meals_main"):
                st.session_state.meal_plan = None
                st.rerun()
        
        # Display weekly schedule
        st.markdown("---")
        st.subheader("Your 7-Day Workout Schedule")
        
        # Create tabs for each day
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        tabs = st.tabs(days)
        
        # Get user profile and workout plan info for completion tracking
        user_profile = get_user_profile(st.session_state.username)
        user_id = user_profile['id'] if user_profile else None
        
        # Ensure we have a workout_plan_id and fetch completed days
        plan_id = st.session_state.workout_plan.get('id') if st.session_state.workout_plan else None
        completed_days = get_completed_workouts(user_id, plan_id) if (user_id and plan_id) else []
        
        for i, tab in enumerate(tabs):
            with tab:
                current_day = days[i]
                day_schedule = st.session_state.workout_plan['schedule'][current_day]
                
                # Check if this day is completed
                is_completed = current_day in completed_days
                
                # Display completion status
                if is_completed:
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.success(f"✅ {current_day} workout completed!")
                    with col2:
                        if st.button("👁️ View Workout", key=f"view_{current_day}"):
                            st.session_state[f'show_{current_day}_details'] = True
                else:
                    st.info(f"📋 {current_day} workout")
                
                # Show workout details either if it's not completed or if view button was clicked
                show_details = not is_completed or st.session_state.get(f'show_{current_day}_details', False)
                if show_details:
                    # For completed workouts, add a hide button
                    if is_completed:
                        if st.button("🔼 Hide Workout Details", key=f"hide_{current_day}"):
                            st.session_state[f'show_{current_day}_details'] = False
                            st.rerun()
                    
                    for j, workout in enumerate(day_schedule):
                        with st.container():
                            st.markdown(f"**Workout {j+1}: {workout['focus']}**")
                            
                            for exercise in workout['exercises']:
                                st.markdown(f"* **{exercise['name']}**: {exercise['sets']} sets × {exercise['reps']} reps")
                                
                                # Display both exercise images if available
                                if 'images' in exercise and exercise['images']:
                                    image_col1, image_col2 = st.columns(2)
                                    
                                    # Display first image
                                    if len(exercise['images']) > 0:
                                        image_path1 = os.path.join("workout/exercises", exercise['images'][0])
                                        if os.path.exists(image_path1):
                                            with image_col1:
                                                image1 = Image.open(image_path1)
                                                st.image(image1, width=300, caption=f"{exercise['name']} - Starting Position")
                                    
                                    # Display second image
                                    if len(exercise['images']) > 1:
                                        image_path2 = os.path.join("workout/exercises", exercise['images'][1])
                                        if os.path.exists(image_path2):
                                            with image_col2:
                                                image2 = Image.open(image_path2)
                                                st.image(image2, width=300, caption=f"{exercise['name']} - Ending Position")
                                
                                # Display instructions
                                if 'instructions' in exercise and exercise['instructions']:
                                    with st.expander("Instructions"):
                                        for step in exercise['instructions']:
                                            st.write(step)
                
                st.markdown("---")
                
                # Workout completion button and feedback logic
                if not is_completed:
                    # Show complete button for incomplete workouts
                    if st.button(f"Complete {current_day} Workout", key=f"complete_{current_day}"):
                        user_id = st.session_state.user_profile['id']
                        workout_plan_id = st.session_state.workout_plan.get('id')

                        # Mark workout as completed
                        if workout_plan_id:
                            if mark_workout_completed(user_id, workout_plan_id, current_day):
                                st.success(f"{current_day} workout marked as completed!")
                                
                                # Check if this is the last day (Sunday) and show feedback
                                if current_day == "Sunday":
                                    st.session_state.show_feedback = True
                                
                                st.rerun()
                            else:
                                st.error("Failed to mark workout as completed. Please try again.")
                        else:
                            st.error("Workout Plan ID not found. Cannot mark as completed.")
                else:
                    st.success(f"✅ {current_day} workout already completed")
                    
                    # If all workouts are completed, show feedback section
        # Show feedback section after all workouts completed
        st.write(f"🔍 DEBUG: Completed days count: {len(completed_days)}/7")
        st.write(f"🔍 DEBUG: Completed days: {completed_days}")
        st.write(f"🔍 DEBUG: feedback_given: {st.session_state.get('feedback_given', False)}")
        
        st.write(f"🔍 DEBUG: Condition check - len(completed_days) == 7: {len(completed_days) == 7}")
        st.write(f"🔍 DEBUG: Condition check - not feedback_given: {not st.session_state.get('feedback_given', False)}")
        st.write(f"🔍 DEBUG: Overall condition: {len(completed_days) == 7 and not st.session_state.get('feedback_given', False)}")
        
        if len(completed_days) == 7 and not st.session_state.get('feedback_given', False):
            st.write("🔍 DEBUG: First condition passed!")
            # Check if feedback was already submitted to avoid showing both sections
            st.write(f"🔍 DEBUG: hasattr feedback_submitted: {hasattr(st.session_state, 'feedback_submitted')}")
            st.write(f"🔍 DEBUG: feedback_submitted value: {st.session_state.get('feedback_submitted', 'Not set')}")
            feedback_submitted_check = not hasattr(st.session_state, 'feedback_submitted') or not st.session_state.feedback_submitted
            st.write(f"🔍 DEBUG: feedback_submitted check: {feedback_submitted_check}")
            
            # Show feedback section regardless of feedback_submitted status for now
            st.write("🔍 DEBUG: Showing feedback section...")
            st.markdown("---")
            st.subheader("Workout Feedback")
            st.write("After completing your full week workout, please provide feedback to help us improve your plan:")
            
            feedback = st.text_area("How was your workout experience? Was it too easy, too hard, or just right?", key="final_feedback")
            if st.button("Submit Feedback", key="submit_final_feedback"):
                if feedback:
                    # Analyze feedback
                    feedback_result = analyze_feedback(feedback)
                    
                    # Save feedback to database
                    user_profile = get_user_profile(st.session_state.username)
                    if user_profile and st.session_state.workout_plan:
                        from auth import save_feedback_analysis
                        st.write(f"🔍 DEBUG: Saving feedback - user_id: {user_profile['id']}, workout_plan_id: {st.session_state.workout_plan['id']}")
                        feedback_saved = save_feedback_analysis(
                            user_profile['id'], 
                            st.session_state.workout_plan['id'], 
                            feedback, 
                            feedback_result
                        )
                        st.write(f"🔍 DEBUG: Feedback save result: {feedback_saved}")
                        if not feedback_saved:
                            st.error("⚠️ Warning: Failed to save feedback to database")
                    else:
                        st.error("⚠️ Warning: Cannot save feedback - missing user profile or workout plan")
                    
                    # Store feedback analysis in session state for persistence
                    st.session_state.feedback_analysis = feedback_result
                    st.session_state.feedback_submitted = True
                    # Set feedback_given to False initially so analysis section shows
                    st.session_state.feedback_given = False
                    
                    # Show success message
                    st.success("✅ Thank you for your feedback! Your feedback has been submitted successfully.")
                    st.rerun()  # Refresh to show analysis
                else:
                    st.warning("Please enter feedback before submitting.")
        
        # Show feedback analysis and new workout generation if feedback was submitted  
        st.write(f"🔍 DEBUG: Checking feedback section conditions...")
        st.write(f"🔍 DEBUG: hasattr feedback_submitted = {hasattr(st.session_state, 'feedback_submitted')}")
        st.write(f"🔍 DEBUG: feedback_submitted value = {st.session_state.get('feedback_submitted', 'Not set')}")
        st.write(f"🔍 DEBUG: feedback_given value = {st.session_state.get('feedback_given', 'Not set')}")
        
        # Check if feedback was submitted but analysis hasn't been processed yet
        feedback_submitted = st.session_state.get('feedback_submitted', False)
        feedback_given = st.session_state.get('feedback_given', False)
        feedback_processed = st.session_state.get('feedback_analysis_processed', False)
        
        st.write(f"🔍 DEBUG: feedback_submitted={feedback_submitted}, feedback_given={feedback_given}, feedback_processed={feedback_processed}")
        
        # Show analysis section if feedback was submitted but not yet processed into a new workout
        if feedback_submitted and not feedback_processed:
            feedback_result = st.session_state.get('feedback_analysis', {})
            
            st.markdown("---")
            st.subheader("📊 Feedback Analysis")
            
            # If analysis is missing or empty, inform the user and show debug
            if not isinstance(feedback_result, dict) or len(feedback_result) == 0:
                st.warning("No analysis data received from the feedback analyzer. Please try submitting your feedback again.")
                with st.expander("Show analysis details (for debugging)", expanded=False):
                    st.write(feedback_result)
            # Display feedback analysis (error-aware)
            elif feedback_result.get('error', False):
                # Show exact error within the analysis section
                error_message = feedback_result.get('message') or 'An unknown error occurred during feedback analysis.'
                st.error(f"Feedback analysis failed: {error_message}")
                # Provide optional debug details to help diagnose
                with st.expander("Show analysis details (for debugging)", expanded=False):
                    st.json(feedback_result)
            else:
                st.write("**Analysis Summary:**")
                sentiment_info = feedback_result.get('sentiment', {})
                sentiment_label = sentiment_info.get('sentiment', 'NEUTRAL')
                sentiment_conf_raw = sentiment_info.get('confidence', 0)
                # Safely coerce confidence to a float between 0 and 1
                try:
                    sentiment_conf = float(sentiment_conf_raw)
                except Exception:
                    sentiment_conf = 0.0
                sentiment_conf = max(0.0, min(1.0, sentiment_conf))
                st.write(f"- **Sentiment**: {sentiment_label} (Confidence: {sentiment_conf:.1%})")

                emotion_info = feedback_result.get('emotion', {})
                primary_emotion = str(emotion_info.get('primary_emotion', 'neutral')).title()
                st.write(f"- **Primary Emotion**: {primary_emotion}")

                # Display recommendations
                recommendations = feedback_result.get('recommendations', [])
                # Ensure recommendations is a list
                if isinstance(recommendations, dict):
                    recommendations = [recommendations]
                if isinstance(recommendations, list) and len(recommendations) > 0:
                    st.write("**🎯 Recommendations for your next workout:**")
                    for i, rec in enumerate(recommendations[:3], 1):  # Show top 3 recommendations
                        action_txt = rec.get('action', 'Continue current plan') if isinstance(rec, dict) else str(rec)
                        st.write(f"{i}. **{action_txt}**")
                        if isinstance(rec, dict) and rec.get('specific_changes'):
                            for change in rec['specific_changes'][:2]:  # Show top 2 specific changes
                                st.write(f"   • {change}")
                else:
                    st.info("No specific recommendations generated. You can still proceed to generate your next week's workout.")

                # Optional: show raw analysis for debugging
                with st.expander("Show analysis details (for debugging)", expanded=False):
                    st.json(feedback_result)
                
                # Generate new workout plan based on feedback
                st.markdown("---")
                st.subheader("🔄 Generate Your Next Week Workout")
                st.write("Click below to generate a new workout plan based on your feedback:")
                
                # Add unique key to avoid duplicate button IDs
                generate_button = st.button("🚀 Generate New Workout Based on Feedback", key="generate_feedback_workout_btn")
                
                # Debug: Show if button was clicked
                if generate_button:
                    st.write("🔍 DEBUG: Button clicked detected!")
                    st.balloons()  # Immediate visual feedback
                
                if generate_button:
                    # Immediate visual feedback
                    with st.spinner("🔄 Generating your new workout plan..."):
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        try:
                            status_text.text("Step 1/5: Initializing...")
                            progress_bar.progress(20)
                            
                            # Get current user profile
                            status_text.text("Step 2/5: Loading your profile...")
                            progress_bar.progress(40)
                            user_profile = get_user_profile(st.session_state.username)
                        
                            if not user_profile:
                                st.error("Could not retrieve user profile. Please try again.")
                                st.stop()
                                
                            # Get feedback recommendations
                            feedback_analysis = st.session_state.get('feedback_analysis')
                            if not feedback_analysis:
                                st.error("No feedback analysis found. Please provide feedback first.")
                                st.stop()
                            
                            # Validate feedback analysis structure
                            if not isinstance(feedback_analysis, dict):
                                st.error(f"Invalid feedback analysis format: {type(feedback_analysis)}")
                                st.stop()
                        
                            # Extract recommendations from feedback analysis
                            status_text.text("Step 3/5: Processing your feedback...")
                            progress_bar.progress(60)
                            recommendations = st.session_state.feedback_analysis.get('recommendations', [])
                            
                            # Generate new workout plan
                            status_text.text("Step 4/5: Creating your personalized workout...")
                            progress_bar.progress(80)
                            new_plan = generate_workout_plan(
                                user_profile['age'],
                                user_profile['gender'],
                                user_profile['height'],
                                user_profile['weight'],
                                user_profile['fitness_level'],
                                user_profile['goal'],
                                user_profile['diet'],
                                user_profile['cardiac_issue'],
                                user_profile['equipment'],
                                feedback_recommendations=recommendations
                            )
                        
                            if new_plan and isinstance(new_plan, dict) and 'plan' in new_plan and 'schedule' in new_plan:
                                status_text.text("Step 5/5: Saving your new workout plan...")
                                progress_bar.progress(100)
                                
                                # Save the new plan directly
                                user_id = user_profile['id']
                                
                                # DON'T delete the old workout plan - preserve workout completion history
                                # The old plan and its completions should remain in the database for historical tracking
                                st.write("🔍 DEBUG: Preserving old workout plan and completion history")
                                
                                # Save the new plan
                                st.write(f"🔍 DEBUG: Attempting to save workout plan for user_id: {user_id}")
                                st.write(f"🔍 DEBUG: Plan type: {new_plan['plan']}")
                                st.write(f"🔍 DEBUG: Schedule keys: {list(new_plan['schedule'].keys())}")
                                
                                plan_saved = save_workout_plan(user_id, new_plan['plan'], new_plan['schedule'])
                                st.write(f"🔍 DEBUG: save_workout_plan returned: {plan_saved}")
                            
                                if plan_saved:
                                    # Clear progress indicators
                                    progress_bar.empty()
                                    status_text.empty()
                                    
                                    # Show immediate success feedback
                                    st.balloons()
                                    st.success("🎉 New workout plan generated and saved successfully!")
                                    st.success(f"✅ Your new {new_plan['plan']} workout is now active!")
                                    st.info(f"📊 Applied {len(recommendations)} feedback recommendations")
                                    
                                    # Update session state with new plan immediately
                                    st.session_state.workout_plan = {
                                        'id': plan_saved,
                                        'plan': new_plan['plan'],
                                        'schedule': new_plan['schedule'],
                                        'user_data': {
                                            'Age': user_profile['age'],
                                            'Gender': user_profile['gender'],
                                            'Height_cm': user_profile['height'],
                                            'Weight_kg': user_profile['weight'],
                                            'Fitness_Level': user_profile['fitness_level'],
                                            'Goal': user_profile['goal'],
                                            'Diet_Preference': user_profile['diet'],
                                            'Cardiac_Issue': user_profile['cardiac_issue'],
                                            'Equipment_Access': user_profile['equipment']
                                        }
                                    }
                                    
                                    # Clear feedback states for new week but preserve workout completion history
                                    st.session_state.feedback_submitted = False
                                    st.session_state.feedback_given = True
                                    # Keep feedback_analysis in session for debugging, but mark as processed
                                    if 'feedback_analysis' in st.session_state:
                                        st.session_state['feedback_analysis_processed'] = True
                                    if 'final_feedback' in st.session_state:
                                        del st.session_state['final_feedback']
                                    # DON'T delete workout_completions - preserve completion history for the old plan
                                    # This ensures users can see their progress history even after getting a new plan
                                    st.write("🔍 DEBUG: Preserving workout completion history in session state")
                                    
                                    # Wait 2 seconds to show success message
                                    import time
                                    time.sleep(2)
                                    
                                    # Force reload workout plan from database to ensure consistency
                                    updated_workout_plan = get_workout_plan(user_id)
                                    if updated_workout_plan:
                                        st.session_state.workout_plan = updated_workout_plan
                                        st.write(f"🔍 DEBUG: Reloaded workout plan from database - ID: {updated_workout_plan.get('id', 'No ID')}")
                                    
                                    # Navigate to workout page to show new plan
                                    st.session_state.page = 'workout'
                                    st.rerun()
                                else:
                                    st.error("Failed to save the new workout plan. Please try again.")
                                    st.error("🔍 DEBUG: save_workout_plan returned None - check console for database errors")
                            else:
                                st.error(f"Failed to generate new workout plan. Received: {type(new_plan)} - {new_plan}")
                                
                        except Exception as e:
                            st.error(f"Error generating new workout plan: {str(e)}")
                            st.error(f"Exception type: {type(e).__name__}")
                            import traceback
                            with st.expander("Show error details (for debugging)", expanded=False):
                                st.code(traceback.format_exc())
                else:
                    # If analysis encountered an error, surface the exact error; otherwise prompt to proceed
                    if feedback_result.get('error', False):
                        error_message = feedback_result.get('message') or 'An unknown error occurred during feedback analysis.'
                        st.error(f"Feedback analysis failed: {error_message}")
                    else:
                        st.info("Review the analysis above, then click the button to generate your next week's workout.")
    
    else:
        # Check if the user's profile is complete
        from auth import get_user_profile, is_profile_complete
        user_profile = get_user_profile(st.session_state.username)
        if user_profile and is_profile_complete(user_profile['id']):
            st.success("Your profile is already complete! You can generate your workout plan or edit your details in the sidebar.")
        else:
            st.info("👈 Please fill out your information in the sidebar to get started with your personalized workout plan!")

# EDIT PROFILE PAGE
elif st.session_state.page == 'edit_profile':
    if not st.session_state.logged_in:
        st.warning("Please login to edit your profile")
        st.session_state.page = 'login'
        st.rerun()
    
    st.header("Edit Your Profile")
    st.write("Update your personal information and fitness preferences below:")
    # Late-loading, page-scoped CSS overrides to fix invisible selectbox text on this page only
    st.markdown(
        """
        <style>
        /* Scope to the edit profile form only */
        [data-testid="stForm"] .stSelectbox [data-baseweb="select"] [role="combobox"],
        [data-testid="stForm"] .stSelectbox [role="combobox"] {
            background: #ffffff !important;
            color: #0f172a !important;
            border: 3px solid #3b82f6 !important;
            border-radius: 12px !important;
            min-height: 44px !important;
            display: flex !important;
            align-items: center !important;
            padding: 6px 10px !important;
        }

        /* Selected value container and text */
        [data-testid="stForm"] .stSelectbox [role="combobox"] > div,
        [data-testid="stForm"] .stSelectbox [role="combobox"] span,
        [data-testid="stForm"] .stSelectbox [data-baseweb="select"] [role="combobox"] > div,
        [data-testid="stForm"] .stSelectbox [data-baseweb="select"] [role="combobox"] span {
            color: #0f172a !important;
            opacity: 1 !important;
        }

        /* Force text on any nested elements to be dark and visible */
        [data-testid="stForm"] .stSelectbox * {
            color: #0f172a !important;
            opacity: 1 !important;
            visibility: visible !important;
            text-shadow: none !important;
        }

        /* Arrow/icon color */
        [data-testid="stForm"] .stSelectbox svg, 
        [data-testid="stForm"] .stSelectbox svg path {
            fill: #0f172a !important;
            stroke: #0f172a !important;
        }

        /* Dropdown menu (opened) */
        [data-testid="stForm"] .stSelectbox [role="listbox"],
        [data-testid="stForm"] .stSelectbox [data-baseweb="menu"] {
            background: #ffffff !important;
            border: 2px solid #3b82f6 !important;
            border-radius: 10px !important;
            box-shadow: 0 10px 24px rgba(0,0,0,0.15) !important;
            z-index: 10000 !important;
        }

        [data-testid="stForm"] .stSelectbox [role="option"],
        [data-testid="stForm"] .stSelectbox [data-baseweb="menu"] li {
            background: #ffffff !important;
            color: #0f172a !important;
            padding: 10px 12px !important;
        }

        [data-testid="stForm"] .stSelectbox [role="option"]:hover,
        [data-testid="stForm"] .stSelectbox [data-baseweb="menu"] li:hover {
            background: #f0f9ff !important;
            color: #0f172a !important;
        }

        /* Inputs in this form (age/height/weight) to ensure readable text */
        [data-testid="stForm"] .stTextInput > div > div > input,
        [data-testid="stForm"] .stNumberInput > div > div > input {
            background: rgba(255,255,255,0.96) !important;
            color: #0f172a !important;
            border: 3px solid #3b82f6 !important;
            border-radius: 12px !important;
            padding: 10px 12px !important;
        }

        [data-testid="stForm"] .stTextInput input::placeholder,
        [data-testid="stForm"] .stNumberInput input::placeholder {
            color: #475569 !important;
            opacity: 0.9 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    
    # Get current user profile
    user_profile = get_user_profile(st.session_state.username)
    
    if user_profile:
        with st.form("edit_profile_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Personal Information")
                age = st.number_input("Age", min_value=16, max_value=80, value=user_profile.get('age', 30) or 30)
                gender = st.selectbox("Gender", options=["Male", "Female", "Other"], 
                                    index=["Male", "Female", "Other"].index(user_profile.get('gender', "Male")) if user_profile.get('gender') else 0)
                height = st.number_input("Height (cm)", min_value=140.0, max_value=220.0, 
                                       value=user_profile.get('height', 170.0) or 170.0)
                weight = st.number_input("Weight (kg)", min_value=40.0, max_value=150.0, 
                                       value=user_profile.get('weight', 70.0) or 70.0)
                
                # Calculate and display BMI
                bmi, category, color = calculate_bmi(height, weight)
                st.markdown(f"**BMI: {bmi:.1f}** - <span style='color:{color}'>{category}</span>", unsafe_allow_html=True)
            
            with col2:
                st.subheader("Fitness Preferences")
                fitness_level = st.selectbox("Fitness Level", options=["Beginner", "Intermediate", "Advanced"], 
                                           index=["Beginner", "Intermediate", "Advanced"].index(user_profile.get('fitness_level', "Beginner")) if user_profile.get('fitness_level') else 0)
                goal = st.selectbox("Goal", options=["Strength", "Muscle Gain", "Fat Loss", "Endurance"], 
                                  index=["Strength", "Muscle Gain", "Fat Loss", "Endurance"].index(user_profile.get('goal', "Strength")) if user_profile.get('goal') else 0)
                diet = st.selectbox("Diet Preference", options=["No Specific Preference", "Vegetarian", "Vegan", "Paleo", "Keto", "Omnivore"], 
                                  index=["No Specific Preference", "Vegetarian", "Vegan", "Paleo", "Keto", "Omnivore"].index(user_profile.get('diet', "No Specific Preference")) if user_profile.get('diet') else 0)
                cardiac_issue = st.checkbox("Do you have any cardiac issues?", value=user_profile.get('cardiac_issue', False))
                equipment = st.selectbox("Equipment Access", options=["Gym Access", "Home Gym (Dumbbells/Bands)", "Limited Equipment", "Bodyweight Only"], 
                                       index=["Gym Access", "Home Gym (Dumbbells/Bands)", "Limited Equipment", "Bodyweight Only"].index(user_profile.get('equipment', "Gym Access")) if user_profile.get('equipment') else 0)
            
            st.markdown("---")
            col1, col2, col3 = st.columns([1, 1, 1])
            
            with col1:
                update_button = st.form_submit_button("Update Profile", type="primary")
            with col2:
                if st.form_submit_button("Cancel"):
                    st.session_state.page = 'home'
                    st.rerun()
            with col3:
                if st.form_submit_button("Generate New Workout Plan"):
                    # Update profile first, then generate new plan
                    update_user_profile(
                        st.session_state.username, age, gender, height, weight, 
                        fitness_level, goal, diet, cardiac_issue, equipment
                    )
                    st.session_state.user_profile = get_user_profile(st.session_state.username)
                    st.session_state.workout_plan = None  # Clear existing plan
                    st.session_state.feedback_given = False
                    st.session_state.page = 'workout'
                    st.rerun()
        
        # Handle profile update
        if update_button:
            try:
                # Update user profile in database
                update_user_profile(
                    st.session_state.username, age, gender, height, weight, 
                    fitness_level, goal, diet, cardiac_issue, equipment
                )
                
                # Refresh user profile in session state
                st.session_state.user_profile = get_user_profile(st.session_state.username)
                
                st.success("✅ Profile updated successfully!")
                st.info("Your changes have been saved. You can now generate a new workout plan with your updated information.")
                
                # Show updated profile summary
                st.subheader("Updated Profile Summary")
                profile_data = {
                    'Age': age,
                    'Gender': gender,
                    'Height (cm)': height,
                    'Weight (kg)': weight,
                    'BMI': f"{bmi:.1f} ({category})",
                    'Fitness Level': fitness_level,
                    'Goal': goal,
                    'Diet Preference': diet,
                    'Cardiac Issues': 'Yes' if cardiac_issue else 'No',
                    'Equipment Access': equipment
                }
                
                profile_df = pd.DataFrame([profile_data]).T
                profile_df.columns = ['Value']
                st.dataframe(profile_df, use_container_width=True)
                
            except Exception as e:
                st.error(f"❌ Failed to update profile: {str(e)}")
                st.info("Please try again or contact support if the problem persists.")
    
    else:
        st.error("Could not load your profile. Please try logging in again.")
        st.session_state.page = 'login'
        st.rerun()

# WORKOUT HISTORY PAGE
elif st.session_state.page == 'workout_history':
    if not st.session_state.logged_in:
        st.warning("Please login to view your workout history")
        st.session_state.page = 'login'
        st.rerun()
    
    st.markdown("""
        <div class="section-header">
            <h1>📊 Workout Analytics Dashboard</h1>
            <p class="subtitle">Comprehensive tracking and analysis of your fitness journey</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Get user profile for workout history
    user_profile = get_user_profile(st.session_state.username)
    
    if user_profile:
        user_id = user_profile['id']
        
        # Get all workout plans for comprehensive history
        all_workout_plans = get_all_workout_plans(user_id)
        all_completed_workouts = get_all_completed_workouts(user_id)
        
        # Get current workout plan data
        current_workout_plan = st.session_state.workout_plan if st.session_state.workout_plan else None
        current_workout_plan_id = current_workout_plan.get('id') if current_workout_plan else None
        
        # Get completed workouts for current plan only
        completed_days = get_completed_workouts(user_id, current_workout_plan_id) if current_workout_plan_id else []

        # Show quick summary cards
        # Display the performance overview header
        st.markdown("""
        <div class="dashboard-overview">
            <h2>🎯 Performance Overview</h2>
            <p class="overview-subtitle">Track your progress and achievements</p>
        </div>
        """, unsafe_allow_html=True)
        
        if all_workout_plans:
            # Calculate metrics
            total_plans = len(all_workout_plans)
            total_completions = len(all_completed_workouts)
            avg_per_plan = total_completions/total_plans if total_plans > 0 else 0
            achievement_level = min(round(total_completions/7), 10)
            
            # Display metrics in columns for better layout
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown("""
                <div class="metric-card">
                    <div class="metric-icon">📋</div>
                    <div class="metric-value">{}</div>
                    <div class="metric-label">Total Plans</div>
                    <div class="metric-trend">📈 Active</div>
                </div>
                """.format(total_plans), unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div class="metric-card">
                    <div class="metric-icon">✅</div>
                    <div class="metric-value">{}</div>
                    <div class="metric-label">Workouts Done</div>
                    <div class="metric-trend">💪 Complete</div>
                </div>
                """.format(total_completions), unsafe_allow_html=True)
            
            with col3:
                st.markdown("""
                <div class="metric-card">
                    <div class="metric-icon">📊</div>
                    <div class="metric-value">{:.1f}</div>
                    <div class="metric-label">Avg/Plan</div>
                    <div class="metric-trend">🎯 Goal: 7.0</div>
                </div>
                """.format(avg_per_plan), unsafe_allow_html=True)
            
            with col4:
                st.markdown("""
                <div class="metric-card">
                    <div class="metric-icon">🏆</div>
                    <div class="metric-value">{}</div>
                    <div class="metric-label">Level</div>
                    <div class="metric-trend">⭐ {}/10</div>
                </div>
                """.format(achievement_level, achievement_level), unsafe_allow_html=True)
            
            # Professional Workout Plans History
            st.markdown("""
                <div class="section-title">
                    <h2>📅 Workout Plan History</h2>
                    <p class="section-subtitle">Track your progress across all workout plans</p>
                </div>
            """, unsafe_allow_html=True)
            
            for i, plan in enumerate(all_workout_plans):
                plan_completions = [comp for comp in all_completed_workouts if comp['workout_plan_id'] == plan['id']]
                completion_count = len(plan_completions)
                completion_percent = (completion_count / 7) * 100
                
                status_color = "#28a745" if completion_percent == 100 else "#ffc107" if completion_percent > 50 else "#dc3545"
                status_icon = "🏆" if completion_percent == 100 else "🔄" if completion_percent > 50 else "🎯"
                
                plan_header = f"""
                <div class="plan-header" style="color: var(--text); margin-bottom: 0.5rem;">
                    <div class="plan-title">
                        <span style="font-size: 1.2rem; font-weight: 500;">Plan {i+1}: {plan['plan']}</span>
                        <span class="plan-status" style="color: {status_color};">
                            {status_icon} {completion_count}/7 workouts
                        </span>
                    </div>
                    <div class="plan-date" style="color: var(--text-light); font-size: 0.9rem;">
                        Created: {plan['created_at'][:10]}
                    </div>
                </div>
                """
                
                st.markdown(plan_header, unsafe_allow_html=True)
                
                with st.expander("View Details", expanded=(i == 0)):
                    
                    plan_col1, plan_col2 = st.columns([2, 1])
                    
                    with plan_col1:
                        st.write(f"**Plan Type:** {plan['plan']}")
                        st.write(f"**Created:** {plan['created_at']}")
                        st.write(f"**Completed Workouts:** {completion_count}/7")
                        
                        if plan_completions:
                            st.write("**Completed Days:**")
                            completed_days_list = [comp['day_name'] for comp in plan_completions]
                            for day in completed_days_list:
                                day_col1, day_col2 = st.columns([3, 1])
                                with day_col1:
                                    st.write(f"• ✅ {day}")
                                with day_col2:
                                    if st.button("👁️ View", key=f"view_hist_{plan['id']}_{day}"):
                                        # Show workout details for this day
                                        st.session_state[f'show_hist_{plan["id"]}_{day}'] = True
                                
                                # If view button was clicked, show the workout details
                                if st.session_state.get(f'show_hist_{plan["id"]}_{day}', False):
                                    schedule = plan['schedule'].get(day, [])
                                    with st.container():
                                        if st.button("🔼 Hide Details", key=f"hide_hist_{plan['id']}_{day}"):
                                            st.session_state[f'show_hist_{plan["id"]}_{day}'] = False
                                            st.rerun()
                                        
                                        for j, workout in enumerate(schedule):
                                            st.markdown(f"""
                                            <div class="workout-section">
                                                <div class="workout-header">
                                                    <span class="workout-number">Workout {j+1}</span>
                                                    <span class="workout-focus">{workout['focus']}</span>
                                                </div>
                                            </div>
                                            """, unsafe_allow_html=True)
                                            
                                            for exercise in workout['exercises']:
                                                st.markdown(f"""
                                                <div class="exercise-card">
                                                    <div class="exercise-header">
                                                        <h3 class="exercise-name">{exercise['name']}</h3>
                                                        <div class="exercise-meta">
                                                            <span class="meta-item">🔄 {exercise['sets']} sets</span>
                                                            <span class="meta-item">🎯 {exercise['reps']} reps</span>
                                                        </div>
                                                    </div>
                                                </div>
                                                """, unsafe_allow_html=True)
                                                
                                                # Display exercise images if available
                                                if 'images' in exercise and exercise['images']:
                                                    st.markdown('<div class="exercise-images">', unsafe_allow_html=True)
                                                    img_col1, img_col2 = st.columns(2)
                                                    
                                                    if len(exercise['images']) > 0:
                                                        image_path1 = os.path.join("workout/exercises", exercise['images'][0])
                                                        if os.path.exists(image_path1):
                                                            with img_col1:
                                                                image1 = Image.open(image_path1)
                                                                st.image(image1, caption="Starting Position", use_column_width=True)
                                                    
                                                    if len(exercise['images']) > 1:
                                                        image_path2 = os.path.join("workout/exercises", exercise['images'][1])
                                                        if os.path.exists(image_path2):
                                                            with img_col2:
                                                                image2 = Image.open(image_path2)
                                                                st.image(image2, caption="Ending Position", use_column_width=True)
                                                    
                                                    st.markdown('</div>', unsafe_allow_html=True)
                                                
                                                # Display instructions with improved styling
                                                if 'instructions' in exercise and exercise['instructions']:
                                                    with st.expander("📝 Detailed Instructions"):
                                                        st.markdown("""
                                                        <div class="instruction-steps">
                                                        """, unsafe_allow_html=True)
                                                        
                                                        for i, step in enumerate(exercise['instructions']):
                                                            st.markdown(f"""
                                                            <div class="instruction-step">
                                                                <div class="step-number">{i+1}</div>
                                                                <div class="step-text">{step}</div>
                                                            </div>
                                                            """, unsafe_allow_html=True)
                                                        
                                                        st.markdown("</div>", unsafe_allow_html=True)
                                        st.markdown("---")
                    
                    with plan_col2:
                        completion_rate = (completion_count / 7) * 100
                        st.progress(completion_rate / 100)
                        st.write(f"{completion_rate:.1f}% Complete")
                        
                        if plan['id'] == current_workout_plan_id:
                            st.success("🔄 Current Plan")
                        else:
                            if st.button(f"Switch to Plan {i+1}", key=f"switch_plan_{plan['id']}"):
                                # Load this plan as current
                                st.session_state.workout_plan = {
                                    'id': plan['id'],
                                    'plan': plan['plan'],
                                    'schedule': plan['schedule'],
                                    'user_data': {}  # We don't store user_data in old plans
                                }
                                st.success(f"Switched to {plan['plan']} plan!")
                                st.rerun()
            
            st.markdown("---")
        
        if completed_days and current_workout_plan:
            # Current Plan Statistics
            st.subheader("📈 Current Plan Progress")
            
            total_days = 7  # Weekly plan
            completed_count = len(completed_days)
            completion_percentage = (completed_count / total_days) * 100
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Workouts Completed", completed_count, f"{completed_count} out of {total_days}")
            
            with col2:
                st.metric("Completion Rate", f"{completion_percentage:.1f}%", 
                         f"{'+' if completion_percentage > 50 else ''}{completion_percentage - 50:.1f}% vs 50%")
            
            with col3:
                remaining_days = total_days - completed_count
                st.metric("Remaining Workouts", remaining_days, 
                         f"{'-' if remaining_days < 4 else '+'}{4 - remaining_days} vs target")
            
            with col4:
                # Calculate streak (consecutive days)
                days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                current_streak = 0
                for day in days_order:
                    if day in completed_days:
                        current_streak += 1
                    else:
                        break
                st.metric("Current Streak", f"{current_streak} days", 
                         f"{'+' if current_streak > 3 else ''}{current_streak - 3} vs 3 day target")
            
            # Progress Bar Visualization
            st.subheader("🎯 Weekly Progress")
            progress_col1, progress_col2 = st.columns([3, 1])
            
            with progress_col1:
                st.progress(completion_percentage / 100)
                st.write(f"**{completed_count}/{total_days} workouts completed ({completion_percentage:.1f}%)**")
            
            with progress_col2:
                if completion_percentage == 100:
                    st.success("🏆 Week Complete!")
                elif completion_percentage >= 75:
                    st.info("🔥 Almost there!")
                elif completion_percentage >= 50:
                    st.warning("💪 Keep going!")
                else:
                    st.error("📅 Let's get started!")
            
            # Detailed Day-by-Day History
            st.subheader("📅 Detailed Workout History")
            
            # Create tabs for different views
            tab1, tab2, tab3, tab4 = st.tabs(["📅 Calendar View", "📋 Daily Overview", "📊 Analytics", "🏆 Achievements"])
            
            with tab1:
                st.write("**Weekly Workout Calendar:**")
                st.write("Visual calendar showing your workout completion status")
                
                # Create calendar-style layout
                st.markdown("---")
                
                # Calendar header
                cal_col1, cal_col2, cal_col3, cal_col4, cal_col5, cal_col6, cal_col7 = st.columns(7)
                
                # Day headers
                headers = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                header_cols = [cal_col1, cal_col2, cal_col3, cal_col4, cal_col5, cal_col6, cal_col7]
                
                for i, (col, day) in enumerate(zip(header_cols, headers)):
                    with col:
                        st.markdown(f"<h4 style='text-align: center; margin: 0; padding: 10px; background-color: #f0f2f6; border-radius: 5px;'>{day[:3]}</h4>", unsafe_allow_html=True)
                
                # Calendar body with workout status
                cal_body_cols = st.columns(7)
                
                for i, (col, day) in enumerate(zip(cal_body_cols, days_order)):
                    with col:
                        is_completed = day in completed_days
                        
                        # Create calendar cell
                        if is_completed:
                            # Completed workout - green background
                            cell_html = f"""
                            <div class="calendar-cell completed">
                                <div class="cell-content">
                                    <div class="cell-icon">✅</div>
                                    <div class="cell-date">{day}</div>
                                    <div class="cell-status">Completed</div>
                                    <div class="cell-details">
                                        <span class="detail-item">🎯 Goal Met</span>
                                        <span class="detail-item">💪 Great work!</span>
                                    </div>
                                </div>
                            </div>
                            """
                        else:
                            # Pending workout - clean design
                            cell_html = f"""
                            <div class="calendar-cell pending">
                                <div class="cell-content">
                                    <div class="cell-icon">📅</div>
                                    <div class="cell-date">{day}</div>
                                    <div class="cell-status">Scheduled</div>
                                    <div class="cell-details">
                                        <span class="detail-item">⏰ Coming up</span>
                                        <span class="detail-item">🎯 Ready</span>
                                    </div>
                                </div>
                            </div>
                            """
                        
                        st.markdown(cell_html, unsafe_allow_html=True)
                        
                        # Add workout details below each day
                        if st.session_state.workout_plan and 'schedule' in st.session_state.workout_plan:
                            day_schedule = st.session_state.workout_plan['schedule'].get(day, [])
                            if day_schedule:
                                workout_count = len(day_schedule)
                                total_exercises = sum(len(workout['exercises']) for workout in day_schedule)
                                
                                if is_completed:
                                    st.success(f"🏋️ {workout_count} workouts\n💪 {total_exercises} exercises")
                                else:
                                    st.info(f"📅 {workout_count} planned\n💪 {total_exercises} exercises")
                
                st.markdown("---")
                
                # Calendar legend
                st.subheader("🗺️ Calendar Legend")
                legend_col1, legend_col2, legend_col3 = st.columns(3)
                
                with legend_col1:
                    st.markdown("""
                    <div style="
                        background-color: #d4edda;
                        border: 2px solid #28a745;
                        border-radius: 5px;
                        padding: 10px;
                        text-align: center;
                    ">
                        <div style="font-size: 1.5em;">✅</div>
                        <div style="font-weight: bold; color: #155724;">Completed</div>
                        <div style="font-size: 0.8em; color: #155724;">Workout finished</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with legend_col2:
                    st.markdown("""
                    <div style="
                        background-color: #fff3cd;
                        border: 2px solid #ffc107;
                        border-radius: 5px;
                        padding: 10px;
                        text-align: center;
                    ">
                        <div style="font-size: 1.5em;">⏳</div>
                        <div style="font-weight: bold; color: #856404;">Pending</div>
                        <div style="font-size: 0.8em; color: #856404;">Not yet completed</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with legend_col3:
                    st.markdown("""
                    <div style="background: #f8f9fa; border: 2px solid #6c757d; border-radius: 5px; padding: 10px; text-align: center;">
                        <div style="font-size: 1.5em;">📊</div>
                        <div style="font-weight: bold; color: #495057;">Progress</div>
                        <div style="font-size: 0.8em; color: #495057;">{completed_count}/{total_days} days</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Quick action buttons
                st.markdown("---")
                st.subheader("⚡ Quick Actions")
                
                action_col1, action_col2, action_col3 = st.columns(3)
                
                with action_col1:
                    if st.button("🏃‍♂️ Go to Workouts", key="cal_goto_workouts"):
                        st.session_state.page = 'workout'
                        st.rerun()
                
                with action_col2:
                    if st.button("📝 Edit Profile", key="cal_edit_profile"):
                        st.session_state.page = 'edit_profile'
                        st.rerun()
                
                with action_col3:
                    if st.button("🔄 Generate New Plan", key="cal_new_plan"):
                        st.session_state.workout_plan = None
                        st.session_state.feedback_given = False
                        st.session_state.generating_new_plan = True
                        st.session_state.page = 'workout'
                        st.rerun()
            
            with tab2:
                st.write("**Daily Workout Completion Status:**")
                
                days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                
                for day in days_order:
                    with st.expander(f"{day} - {'✅ Completed' if day in completed_days else '⏳ Pending'}", 
                                   expanded=day in completed_days):
                        
                        if day in completed_days:
                            st.success(f"🎉 {day} workout completed successfully!")
                            
                            # Show workout details if available
                            if st.session_state.workout_plan and 'schedule' in st.session_state.workout_plan:
                                day_schedule = st.session_state.workout_plan['schedule'].get(day, [])
                                
                                if day_schedule:
                                    st.write("**Workout Details:**")
                                    
                                    for j, workout in enumerate(day_schedule):
                                        st.markdown(f"**Workout {j+1}: {workout['focus']}**")
                                        
                                        exercise_data = []
                                        for exercise in workout['exercises']:
                                            # Handle both string and integer reps values
                                            reps_value = exercise['reps']
                                            if isinstance(reps_value, str):
                                                # Extract number from string like "10 reps" or "8-12"
                                                reps_parts = reps_value.split()
                                                if reps_parts and reps_parts[0].isdigit():
                                                    reps_num = int(reps_parts[0])
                                                else:
                                                    reps_num = 'N/A'
                                            elif isinstance(reps_value, int):
                                                reps_num = reps_value
                                            else:
                                                reps_num = 'N/A'
                                            
                                            # Calculate total volume
                                            if isinstance(reps_num, int) and isinstance(exercise['sets'], int):
                                                total_volume = exercise['sets'] * reps_num
                                                volume_display = f"{exercise['sets']} × {reps_num} = {total_volume}"
                                            else:
                                                volume_display = f"{exercise['sets']} × {reps_value} = N/A"
                                            
                                            exercise_data.append({
                                                'Exercise': exercise['name'],
                                                'Sets': exercise['sets'],
                                                'Reps': exercise['reps'],
                                                'Total Volume': volume_display
                                            })
                                        
                                        if exercise_data:
                                            exercise_df = pd.DataFrame(exercise_data)
                                            st.dataframe(exercise_df, use_container_width=True)
                                
                                # Estimated calories burned (rough calculation)
                                estimated_calories = len(day_schedule) * 150  # Rough estimate
                                st.info(f"🔥 Estimated calories burned: ~{estimated_calories} calories")
                            
                            # Completion timestamp (simulated since we don't store actual timestamps)
                            st.caption("✅ Completed on your workout schedule")
                        
                        else:
                            st.info(f"⏳ {day} workout is still pending")
                            st.write("Complete this workout to see detailed statistics here.")
                            
                            # Show preview of what's planned
                            if st.session_state.workout_plan and 'schedule' in st.session_state.workout_plan:
                                day_schedule = st.session_state.workout_plan['schedule'].get(day, [])
                                if day_schedule:
                                    st.write("**Planned Workout:**")
                                    for j, workout in enumerate(day_schedule):
                                        st.markdown(f"• **{workout['focus']}** ({len(workout['exercises'])} exercises)")
            
            with tab2:
                st.write("**Workout Analytics & Insights:**")
                
                # Weekly completion pattern
                st.subheader("📊 Weekly Completion Pattern")
                
                days_data = []
                for day in days_order:
                    days_data.append({
                        'Day': day,
                        'Status': 'Completed' if day in completed_days else 'Pending',
                        'Completed': 1 if day in completed_days else 0
                    })
                
                days_df = pd.DataFrame(days_data)
                
                # Create a simple bar chart visualization
                st.bar_chart(days_df.set_index('Day')['Completed'])
                
                # Workout focus analysis
                if st.session_state.workout_plan and 'schedule' in st.session_state.workout_plan:
                    st.subheader("🎯 Workout Focus Distribution")
                    
                    focus_count = {}
                    total_exercises = 0
                    
                    for day in completed_days:
                        day_schedule = st.session_state.workout_plan['schedule'].get(day, [])
                        for workout in day_schedule:
                            focus = workout['focus']
                            focus_count[focus] = focus_count.get(focus, 0) + 1
                            total_exercises += len(workout['exercises'])
                    
                    if focus_count:
                        focus_df = pd.DataFrame(list(focus_count.items()), columns=['Focus Area', 'Sessions Completed'])
                        st.dataframe(focus_df, use_container_width=True)
                        
                        st.metric("Total Exercises Completed", total_exercises)
                
                # Performance insights
                st.subheader("💡 Performance Insights")
                
                if completion_percentage >= 80:
                    st.success("🏆 Excellent consistency! You're maintaining a great workout routine.")
                elif completion_percentage >= 60:
                    st.info("💪 Good progress! Try to maintain this momentum.")
                elif completion_percentage >= 40:
                    st.warning("📈 You're on track, but there's room for improvement.")
                else:
                    st.error("🎯 Let's focus on building a consistent routine.")
                
                # Recommendations
                st.subheader("📋 Personalized Recommendations")
                
                if current_streak >= 5:
                    st.success("🔥 Amazing streak! Consider adding variety to prevent burnout.")
                elif current_streak >= 3:
                    st.info("💪 Great consistency! Keep up the momentum.")
                else:
                    st.warning("📅 Focus on building a daily habit. Start with 3 consecutive days.")
            
            with tab3:
                st.write("**Your Fitness Achievements:**")
                
                # Achievement badges
                achievements = []
                
                if completed_count >= 1:
                    achievements.append({"badge": "🏃‍♂️", "title": "First Step", "description": "Completed your first workout"})
                
                if completed_count >= 3:
                    achievements.append({"badge": "💪", "title": "Consistency Builder", "description": "Completed 3 workouts"})
                
                if completed_count >= 5:
                    achievements.append({"badge": "🔥", "title": "Dedication", "description": "Completed 5 workouts"})
                
                if completed_count == 7:
                    achievements.append({"badge": "🏆", "title": "Week Champion", "description": "Completed full week workout plan"})
                
                if current_streak >= 3:
                    achievements.append({"badge": "⚡", "title": "Streak Master", "description": f"{current_streak} day streak"})
                
                if completion_percentage >= 80:
                    achievements.append({"badge": "🎯", "title": "High Achiever", "description": "80%+ completion rate"})
                
                if achievements:
                    st.subheader("🏅 Earned Badges")
                    
                    for achievement in achievements:
                        col1, col2 = st.columns([1, 4])
                        with col1:
                            st.markdown(f"<h1 style='text-align: center; margin: 0;'>{achievement['badge']}</h1>", unsafe_allow_html=True)
                        with col2:
                            st.markdown(f"**{achievement['title']}**")
                            st.write(achievement['description'])
                        st.markdown("---")
                
                # Next milestones
                st.subheader("🎯 Next Milestones")
                
                if completed_count < 7:
                    remaining = 7 - completed_count
                    st.info(f"🏆 Complete {remaining} more workout{'s' if remaining > 1 else ''} to earn the 'Week Champion' badge!")
                
                if current_streak < 7:
                    needed = 7 - current_streak
                    st.info(f"⚡ Complete {needed} more consecutive day{'s' if needed > 1 else ''} for the 'Perfect Week' streak!")
                
                if completion_percentage < 100:
                    st.info(f"🎯 Reach 100% completion rate to unlock the 'Perfectionist' achievement!")
        
        # Enhanced detailed workout completion history with gym theme
        if user_id:
            st.markdown("---")
            
            # Add gym-themed styling
            st.markdown('''
            <style>
                /* Dark, gym-themed container */
                .workout-history-container {
                    background: #121212;
                    border-radius: 8px;
                    padding: 1rem;
                    margin: 1rem 0;
                    border: 1px solid rgba(255,255,255,0.05);
                    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
                    transition: transform 0.2s ease;
                }
                
                /* Professional header styling */
                .workout-header {
                    background: linear-gradient(145deg, #1a1a1a, #222);
                    border-radius: 6px;
                    padding: 1rem;
                    margin-bottom: 1rem;
                    border-bottom: 2px solid #4ade80;
                }
                
                .workout-title {
                    color: #fff;
                    font-size: 1.25rem;
                    font-weight: 600;
                    margin-bottom: 0.5rem;
                }
                
                .workout-subtitle {
                    color: rgba(255,255,255,0.7);
                    font-size: 0.9rem;
                }
                
                /* Compact grid layout */
                .workout-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
                    gap: 0.75rem;
                    padding: 0.5rem;
                }
                
                /* Exercise cards with modern design */
                .exercise-card {
                    background: linear-gradient(145deg, #1c1c1c, #242424);
                    border: 1px solid rgba(255,255,255,0.05);
                    border-radius: 6px;
                    padding: 0.75rem;
                    transition: transform 0.2s ease;
                }
                
                .exercise-card:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 4px 8px rgba(0,0,0,0.3);
                }
                
                /* Exercise details styling */
                .exercise-name {
                    color: #4ade80;
                    font-weight: 600;
                    font-size: 0.9rem;
                    margin-bottom: 0.25rem;
                }
                
                .exercise-details {
                    color: rgba(255,255,255,0.8);
                    font-size: 0.8rem;
                    line-height: 1.4;
                }
                
                .status-badge {
                    padding: 0.25rem 0.5rem;
                    border-radius: 4px;
                    font-size: 0.75rem;
                    margin-top: 0.5rem;
                    display: inline-block;
                }
                
                .status-badge.completed {
                    background: rgba(74, 222, 128, 0.1);
                    color: #4ade80;
                    border: 1px solid rgba(74, 222, 128, 0.2);
                }
                
                .status-badge.pending {
                    background: rgba(255,255,255,0.1);
                    color: rgba(255,255,255,0.8);
                    padding: 0.25rem 0.5rem;
                    border-radius: 4px;
                    font-size: 0.75rem;
                    margin-top: 0.5rem;
                    display: inline-block;
                }
            </style>
            ''', unsafe_allow_html=True)
            
            st.markdown('''
                <div class="workout-summary-container">
                    <div style="background: linear-gradient(to right, rgba(0,0,0,0.3), rgba(0,0,0,0.1)); border-radius: 10px; padding: 1.25rem; margin-bottom: 1.5rem; border: 1px solid rgba(255,255,255,0.1); box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                            <div>
                                <div style="font-size: 1.5rem; font-weight: 600; color: #fff; margin-bottom: 0.25rem;">
                                    &#128202; Workout History
                                </div>
                                <div style="font-size: 0.875rem; color: rgba(255,255,255,0.7);">
                                    Plan C &bull; Started Sep 14, 2025
                                </div>
                            </div>
                            <div style="background: rgba(74, 222, 128, 0.1); padding: 0.5rem 1rem; border-radius: 20px; border: 1px solid rgba(74, 222, 128, 0.2);">
                                <span style="color: #4ade80; font-weight: 600;">100% Complete</span>
                            </div>
                        </div>
                    </div>
                </div>
            ''', unsafe_allow_html=True)
                    
            all_completed = get_all_completed_workouts(user_id)
            if all_completed:
                # Add compact grid container
                st.markdown('''
                    <style>
                        .history-grid {
                            display: grid;
                            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
                            gap: 0.75rem;
                            padding: 0.5rem;
                            background: #121212;
                            border-radius: 8px;
                            margin-top: 1rem;
                        }
                    </style>
                ''', unsafe_allow_html=True)
                
                # Group completions by workout plan
                completions_by_plan = {}
                for completion in all_completed:
                    # Handle both dict and tuple formats
                    if isinstance(completion, dict):
                        plan_id = completion.get('workout_plan_id')
                    else:
                        plan_id = completion[0] if len(completion) > 0 else None
                    
                    if plan_id:
                        if plan_id not in completions_by_plan:
                            completions_by_plan[plan_id] = []
                        completions_by_plan[plan_id].append(completion)
                
                # Display each plan's completion details in a grid layout
                for plan_id, completions in completions_by_plan.items():
                    # Get plan details
                    plan_info = get_workout_plan_by_id(user_id, plan_id)
                    if plan_info:
                        plan_name = plan_info['plan']
                        plan_created = plan_info['created_at'][:10] if plan_info['created_at'] else "Unknown"
                        schedule = plan_info.get('schedule', {})
                        completion_rate = (len(completions) / 7) * 100
                        
                        # Plan card with modern gym theme
                        st.markdown(f'''
                        <div style="background: linear-gradient(145deg, #1a1a1a, #222); border: 1px solid rgba(255,255,255,0.05); border-radius: 8px; padding: 1rem; margin: 0.5rem 0; box-shadow: 0 4px 6px rgba(0,0,0,0.2);">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
                                <div>
                                    <div style="font-size: 1.1rem; font-weight: 600; color: #fff; margin-bottom: 0.25rem;">
                                        &#128203; {plan_name}
                                    </div>
                                    <div style="font-size: 0.8rem; color: rgba(255,255,255,0.7);">
                                        Created: {plan_created}
                                    </div>
                                </div>
                                <div class="status-badge {'completed' if completion_rate == 100 else 'pending'}">
                                    {len(completions)}/7 workouts
                                </div>
                            </div>
                            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.5rem; margin: 0.75rem 0;">
                                <div style="background: rgba(0,0,0,0.2); padding: 0.5rem; border-radius: 6px; text-align: center; border: 1px solid rgba(255,255,255,0.05);">
                                    <div style="font-size: 1.25rem; font-weight: 600; color: #4ade80;">
                                        {len(completions)}
                                    </div>
                                    <div style="font-size: 0.75rem; color: rgba(255,255,255,0.7);">
                                        Completed
                                    </div>
                                </div>
                                <div style="background: rgba(0,0,0,0.2); padding: 0.5rem; border-radius: 6px; text-align: center; border: 1px solid rgba(255,255,255,0.05);">
                                    <div style="font-size: 1.25rem; font-weight: 600; color: #4ade80;">
                                        {completion_rate:.1f}%
                                    </div>
                                    <div style="font-size: 0.75rem; color: rgba(255,255,255,0.7);">
                                        Rate
                                    </div>
                                </div>
                            </div>
                        </div>
                        ''', unsafe_allow_html=True)
                        
                        # Add duration metric
                        if completions:
                            # Handle both dict and tuple formats for date extraction
                            def get_completed_at(completion):
                                if isinstance(completion, dict):
                                    return completion.get('completed_at', '')
                                else:
                                    return completion[2] if len(completion) > 2 else ''
                                    
                                    completion_dates = [get_completed_at(c) for c in completions if get_completed_at(c)]
                                    if completion_dates:
                                        first_workout = min(completion_dates)[:10]
                                        last_workout = max(completion_dates)[:10]
                                        st.metric("Duration", f"{first_workout} to {last_workout}")
                                    else:
                                        st.metric("Duration", "Unknown")
                            
                            st.markdown("---")
                            
                            # Close previous metrics div
                            st.markdown('''
                                </div>
                            </div>
                            ''', unsafe_allow_html=True)
                            
                            # Detailed workout breakdown with gym theme
                            st.markdown('''
                            <div style="background: rgba(0,0,0,0.2); border-radius: 6px; margin-top: 1rem; overflow: hidden;">
                                <div style="background: rgba(74,222,128,0.1); padding: 0.5rem 1rem; border-bottom: 1px solid rgba(74,222,128,0.2);">
                                    <span style="color: #4ade80; font-weight: 600; font-size: 0.9rem;">
                                        🏋️ Workout Details
                                    </span>
                                </div>
                                <div style="padding: 1rem;">
                            ''', unsafe_allow_html=True)
                            
                            # Sort completions by day order
                            day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                            def get_day_name(completion):
                                if isinstance(completion, dict):
                                    return completion.get('day_name', 'Unknown')
                                else:
                                    return completion[1] if len(completion) > 1 else 'Unknown'
                            
                            sorted_completions = sorted(completions, key=lambda x: day_order.index(get_day_name(x)) if get_day_name(x) in day_order else 7)
                            
                            for completion in sorted_completions:
                                # Handle both dict and tuple formats
                                if isinstance(completion, dict):
                                    day_name = completion.get('day_name', 'Unknown')
                                    completed_at = completion.get('completed_at', '')
                                else:
                                    day_name = completion[1] if len(completion) > 1 else 'Unknown'
                                    completed_at = completion[2] if len(completion) > 2 else ''
                                
                                completed_date = completed_at[:10] if completed_at else "Unknown"
                                completed_time = completed_at[11:16] if len(completed_at) > 16 else ""
                                
                                # Get workout details for this day from the SAME plan data
                                day_workout = schedule.get(day_name, [])
                                st.write(f"🔍 DEBUG: History section - {day_name} workout: {len(day_workout) if isinstance(day_workout, list) else 'Not a list'} items")
                                
                                # Create a gym-themed day container
                                st.markdown(f'''
                                    <div style="background: linear-gradient(145deg, #1a1a1a, #222); border: 1px solid rgba(255,255,255,0.05); border-radius: 6px; padding: 0.75rem; margin-bottom: 0.75rem;">
                                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                                            <div style="
                                                font-size: 1rem;
                                                font-weight: 600;
                                                color: #fff;
                                            ">
                                                &#128197; {day_name}
                                            </div>
                                            <div style="
                                                font-size: 0.8rem;
                                                color: rgba(255,255,255,0.7);
                                            ">
                                                {completed_date} {completed_time}
                                            </div>
                                        </div>
                                    ''', unsafe_allow_html=True)
                                    
                                if day_workout:
                                    for i, workout in enumerate(day_workout):
                                        if isinstance(workout, dict):
                                            focus = workout.get('focus', 'General')
                                            exercises = workout.get('exercises', [])
                                            
                                            st.markdown(f'''
                                                <div style="background: rgba(0,0,0,0.2);
                                                    border-radius: 4px;
                                                    padding: 0.5rem;
                                                    margin: 0.5rem 0;
                                                    border: 1px solid rgba(255,255,255,0.05);
                                                ">
                                                    <div style="
                                                                        font-size: 0.9rem;
                                                                        color: #4ade80;
                                                                        font-weight: 500;
                                                                        margin-bottom: 0.5rem;
                                                                    ">
                                                                        &#127919; Focus: {focus}
                                                                    </div>
                                                                    
                                                                ''', unsafe_allow_html=True)
                                                            
                                            # Initialize exercise_data list
                                            exercise_data = []
                                            
                                            if exercises:
                                                # Create exercise details in a modern grid
                                                for j, exercise in enumerate(exercises, 1):
                                                    if isinstance(exercise, dict):
                                                        name = exercise.get('name', 'Unknown Exercise')
                                                        sets = exercise.get('sets', 'N/A')
                                                        reps = exercise.get('reps', 'N/A')
                                                        duration = exercise.get('duration', '')
                                                        muscle = exercise.get('muscle', 'General')
                                                        equipment = exercise.get('equipment', 'None')
                                                        
                                                        # Format sets/reps display
                                                        if duration:
                                                            sets_reps = f"{sets} × {duration}"
                                                        else:
                                                            sets_reps = f"{sets} × {reps}"
                                                        
                                                        exercise_data.append({
                                                            "Exercise": f"{j}. {name}",
                                                            "Sets × Reps/Duration": sets_reps,
                                                            "Target Muscle": muscle.title(),
                                                            "Equipment": equipment.title()
                                                        })
                                            
                                            if exercise_data:
                                                # Display as a nice table
                                                exercise_df = pd.DataFrame(exercise_data)
                                                st.dataframe(exercise_df, use_container_width=True, hide_index=True)
                                            else:
                                                st.info("No exercise details available for this workout.")
                                            
                                            # Close the workout container div
                                            st.markdown('</div>', unsafe_allow_html=True)
                                        else:
                                            st.warning(f"Invalid workout data format for {day_name}")
                                
                                # Close the day container div
                                st.markdown('</div>', unsafe_allow_html=True)
                                
                                if not day_workout:
                                    st.info(f"No workout schedule found for {day_name}")
            
            # Close the main workout details container
            st.markdown('</div></div>', unsafe_allow_html=True)
            
            st.markdown("---")
    
    # Plan summary
    # Safely resolve a schedule object. "schedule" may not be defined in some branches.
    schedule_to_summarize = None
    try:
        # Use local variable if it exists
        schedule_to_summarize = schedule  # type: ignore[name-defined]
    except Exception:
        schedule_to_summarize = None

    if not schedule_to_summarize:
        # Try to pull from plan_info if present
        if 'plan_info' in locals() and isinstance(plan_info, dict):
            schedule_to_summarize = plan_info.get('schedule', {})
        # Fallback to current session workout plan
        elif st.session_state.get('workout_plan'):
            schedule_to_summarize = st.session_state.workout_plan.get('schedule', {})

    if schedule_to_summarize:
        st.markdown("**📈 Plan Overview:**")
        total_exercises = 0
        muscle_groups = set()
        equipment_used = set()
        
        for day, workouts in schedule_to_summarize.items():
            if isinstance(workouts, list):
                for workout in workouts:
                    if isinstance(workout, dict):
                        exercises = workout.get('exercises', [])
                        total_exercises += len(exercises)
                        for exercise in exercises:
                            if isinstance(exercise, dict):
                                muscle_groups.add(exercise.get('muscle', 'General'))
                                equipment_used.add(exercise.get('equipment', 'None'))
                                
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.info(f"**Total Exercises:** {total_exercises}")
                                with col2:
                                    st.info(f"**Muscle Groups:** {len(muscle_groups)}")
                                with col3:
                                    st.info(f"**Equipment Types:** {len(equipment_used)}")
                                
                                if muscle_groups:
                                    st.markdown(f"**🎯 Targeted Muscles:** {', '.join(sorted(muscle_groups))}")
                                if equipment_used:
                                    st.markdown(f"**🏋️ Equipment Used:** {', '.join(sorted(equipment_used))}")
                    
                    st.markdown("---")
                
                # Overall completion summary
                st.subheader("📊 Overall Completion Summary")
                
                # Create summary dataframe
                summary_data = []
                # Ensure completions_by_plan exists (it should be defined above, but guard against scope issues)
                if 'completions_by_plan' in locals() and completions_by_plan:
                    for plan_id, completions in completions_by_plan.items():
                        plan_info = get_workout_plan_by_id(user_id, plan_id)
                        if plan_info:
                            summary_data.append({
                                "Plan": plan_info['plan'],
                                "Created": plan_info['created_at'][:10] if plan_info['created_at'] else "Unknown",
                                "Workouts Completed": len(completions),
                                "Completion Rate": f"{(len(completions) / 7) * 100:.1f}%",
                                "Status": "✅ Complete" if len(completions) == 7 else f"🔄 {len(completions)}/7"
                            })
                
                if summary_data:
                    summary_df = pd.DataFrame(summary_data)
                    st.dataframe(summary_df, use_container_width=True, hide_index=True)
                
            else:
                st.info("🏃‍♂️ No workout history yet. Complete your first workout to see detailed tracking here!")
                st.markdown("**What you'll see here once you start:**")
                st.markdown("- 📋 Detailed breakdown of each completed workout")
                st.markdown("- 🏋️ Exercise names, sets, reps, and target muscles")
                st.markdown("- 📊 Progress tracking across multiple workout plans")
                st.markdown("- 🎯 Equipment usage and muscle group analysis")
                st.markdown("- 📈 Completion rates and achievement tracking")
    
    else:
        st.error("Could not load your profile. Please try logging in again.")
        st.session_state.page = 'login'
        st.rerun()

# ADMIN LOGIN PAGE
elif st.session_state.page == 'admin_login':
    # Import admin dashboard functions
    try:
        from admin_dashboard import show_admin_login
        from admin_auth import admin_auth
        
        # Check if admin is already logged in
        if 'admin_logged_in' in st.session_state and st.session_state.admin_logged_in:
            st.session_state.page = 'admin_dashboard'
            st.rerun()
        else:
            show_admin_login()
    except ImportError as e:
        st.error(f"Admin system not available: {str(e)}")
        st.info("Please ensure admin_dashboard.py and admin_auth.py are properly configured.")
        if st.button("← Back to Home"):
            st.session_state.page = 'home'
            st.rerun()

# ADMIN DASHBOARD PAGE
elif st.session_state.page == 'admin_dashboard':
    # Check if admin is logged in
    if 'admin_logged_in' not in st.session_state or not st.session_state.admin_logged_in:
        st.warning("Please login as admin to access the dashboard")
        st.session_state.page = 'admin_login'
        st.rerun()
    else:
        try:
            # Import and run admin dashboard
            from admin_dashboard import main as admin_main
            
            # Add logout button in sidebar
            with st.sidebar:
                st.markdown("---")
                if st.button("🚪 Logout Admin", use_container_width=True):
                    # Clear admin session
                    st.session_state.admin_logged_in = False
                    st.session_state.admin_user = None
                    st.session_state.admin_session_token = None
                    st.session_state.page = 'home'
                    st.success("✅ Logged out successfully!")
                    st.rerun()
                
                if st.button("🏠 Back to FlexIT", use_container_width=True):
                    st.session_state.page = 'home'
                    st.rerun()
            
            # Run the admin dashboard
            admin_main()
            
        except ImportError as e:
            st.error(f"Admin dashboard not available: {str(e)}")
            st.info("Please ensure admin_dashboard.py is properly configured.")
            if st.button("← Back to Home"):
                st.session_state.page = 'home'
                st.rerun()