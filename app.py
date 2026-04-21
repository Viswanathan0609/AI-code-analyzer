import streamlit as st
import traceback
import contextlib
import io
import ast
import difflib
import re

st.set_page_config(page_title="Next-Gen AI Code Assistant", layout="wide")

# ---------- FUNCTIONS ----------

# 1. Pre Error Detection
def pre_error_detection(code):
    try:
        ast.parse(code)
        return "✅ No syntax issues detected before execution"
    except SyntaxError as e:
        return f"⚠️ Possible Syntax Issue: {e}"


# 2. Auto Code Correction
def auto_correct_code(code):
    corrected = code

    # Fix: print hello world → print("hello world")
    pattern = r'print\s+([a-zA-Z0-9_ ]+)'
    matches = re.findall(pattern, code)

    for match in matches:
        corrected = corrected.replace(f"print {match}", f'print("{match}")')

    # Fix missing colon
    corrected = re.sub(r'(for .* in .*|if .*|while .*)\n', r'\1:\n', corrected)

    # Fix indentation
    lines = corrected.split("\n")
    fixed_lines = []
    indent_next = False

    for line in lines:
        if indent_next and line.strip():
            fixed_lines.append("    " + line)
            indent_next = False
        else:
            fixed_lines.append(line)

        if line.strip().endswith(":"):
            indent_next = True

    corrected = "\n".join(fixed_lines)

    return corrected


# 3. Smart Error Fix Suggestions
def smart_error_fix(error_text, code):
    fixes = []

    if "SyntaxError" in error_text:
        fixes.append("Add missing ':' or check brackets.")

    if "NameError" in error_text:
        words = code.split()
        suggestion = difflib.get_close_matches(words[-1], words, n=1)
        if suggestion:
            fixes.append(f"Did you mean '{suggestion[0]}'?")

    if "TypeError" in error_text:
        fixes.append("Convert variables using int(), str(), list() appropriately.")

    if not fixes:
        fixes.append("Check logic near the error line.")

    return "\n".join(fixes)


# 4. Code Quality Score
def code_quality_score(code):
    score = 100
    if len(code) < 20:
        score -= 20
    if "print" not in code:
        score -= 10
    if "def" not in code:
        score -= 10
    return max(score, 0)


# 5. Run Code
def run_code(code):
    buffer = io.StringIO()
    error = None
    try:
        with contextlib.redirect_stdout(buffer):
            exec(code, {})
    except Exception:
        error = traceback.format_exc()
    return buffer.getvalue(), error


# 6. AI Code Explanation
def explain_code(code):
    explanation = []
    lines = code.split("\n")

    for line in lines:
        line = line.strip()

        if line.startswith("print"):
            explanation.append("Prints output to the console.")

        elif line.startswith("for"):
            explanation.append("Loop that repeats a block of code.")

        elif line.startswith("if"):
            explanation.append("Conditional statement (decision making).")

        elif line.startswith("def"):
            explanation.append("Defines a function.")

        elif "=" in line:
            explanation.append("Assigns value to a variable.")

    if not explanation:
        return "Basic script. No major constructs detected."

    return "\n".join(set(explanation))


# 7. Real-time Correction Trigger
def update_correction():
    st.session_state.corrected = auto_correct_code(st.session_state.code_input)


# ---------- SESSION STATE ----------
if "corrected" not in st.session_state:
    st.session_state.corrected = ""


# ---------- UI ----------
st.title("🚀 Next-Gen AI Code Assistant")

code = st.text_area(
    "Enter Python Code",
    key="code_input",
    height=300,
    on_change=update_correction,
    value="print hello world\nfor i in range(5)\nprint(i)"
)

col1, col2 = st.columns(2)

# ---------- LEFT SIDE ----------
with col1:
    st.subheader("🧾 Your Code")

    if st.button("🔍 Pre-Check Errors"):
        st.info(pre_error_detection(code))

    if st.button("▶ Run Code"):
        output, error = run_code(code)

        if output:
            st.success("Execution Success")
            st.code(output)

        if error:
            st.error("Error Detected")
            st.code(error)

            st.subheader("🤖 Smart Fix Suggestions")
            st.warning(smart_error_fix(error, code))


# ---------- RIGHT SIDE ----------
with col2:
    st.subheader("✨ Live Auto-Corrected Code")
    st.code(st.session_state.corrected, language="python")

    st.subheader("🧠 AI Explanation")
    if st.button("Explain Code"):
        explanation = explain_code(code)
        st.info(explanation)

    st.subheader("📊 Code Quality Score")
    score = code_quality_score(st.session_state.corrected)
    st.metric("Quality Score", f"{score}/100")
