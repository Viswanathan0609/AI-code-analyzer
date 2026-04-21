import streamlit as st
import traceback
import contextlib
import io
import ast
import difflib

st.set_page_config(page_title="Next-Gen AI Code Assistant", layout="wide")

# ---------- Unique Proposed Features ----------
# 1. Predict error BEFORE execution using AST
# 2. Auto-fix suggestions using similarity matching
# 3. Code quality scoring
# 4. Smart debugging hints

# ---------- Functions ----------

def pre_error_detection(code):
    try:
        ast.parse(code)
        return "✅ No syntax issues detected before execution"
    except SyntaxError as e:
        return f"⚠️ Possible Syntax Issue: {e}"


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


def code_quality_score(code):
    score = 100
    if len(code) < 20:
        score -= 20
    if "print" not in code:
        score -= 10
    if "def" not in code:
        score -= 10
    return max(score, 0)


def run_code(code):
    buffer = io.StringIO()
    error = None
    try:
        with contextlib.redirect_stdout(buffer):
            exec(code, {})
    except Exception:
        error = traceback.format_exc()
    return buffer.getvalue(), error


# ---------- UI ----------
st.title("🚀 Next-Gen AI Code Assistant (Proposed System)")
st.write("This system predicts errors BEFORE execution and suggests smart fixes.")

code = st.text_area("Enter Python Code", height=300, value="for i in range(5)\n    print(i)")

col1, col2 = st.columns(2)

with col1:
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

with col2:
    if st.button("📊 Code Quality Score"):
        score = code_quality_score(code)
        st.metric("Quality Score", f"{score}/100")

st.divider()
st.subheader("💡 Why This is Unique?")
st.write("""
- Predicts errors BEFORE execution (rare in basic projects)
- Suggests fixes using similarity logic
- Gives code quality score
- Combines static + runtime analysis
""")

st.subheader("🚀 Run App")
st.code("streamlit run app.py")
