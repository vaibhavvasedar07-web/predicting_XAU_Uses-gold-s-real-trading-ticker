import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components

API = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AURA // Gold Price Predictor",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# 1. Inject Futuristic Neon CSS + Fonts
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Rajdhani:wght@400;600;700&display=swap');

    /* Global dark background & font */
    .stApp {
        background: radial-gradient(circle at 20% 20%, #0d1226 0%, #05070e 55%, #090314 100%);
        color: #e0f7ff;
        font-family: 'Rajdhani', sans-serif;
    }

    /* Hide default Streamlit header/footer clutter */
    #MainMenu, footer, header {
        visibility: hidden;
    }

    /* Keep Streamlit content layered above the interactive canvas */
    .block-container {
        position: relative;
        z-index: 2;
        padding-top: 2rem;
    }

    /* Futuristic glowing title */
    .cyber-title {
        font-family: 'Orbitron', sans-serif;
        font-size: 3rem;
        font-weight: 900;
        text-transform: uppercase;
        letter-spacing: 3px;
        text-align: center;
        background: linear-gradient(90deg, #00f3ff, #ffd700, #ff00ea, #00f3ff);
        background-size: 300% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: neonShift 6s linear infinite;
        text-shadow: 0 0 25px rgba(0, 243, 255, 0.35);
        margin-bottom: 0.2rem;
    }

    .cyber-subtitle {
        font-family: 'Rajdhani', sans-serif;
        text-align: center;
        color: #7eeeff;
        font-size: 1.15rem;
        letter-spacing: 4px;
        text-transform: uppercase;
        margin-bottom: 2rem;
        opacity: 0.85;
    }

    @keyframes neonShift {
        0% { background-position: 0% center; }
        100% { background-position: 300% center; }
    }

    /* Glassmorphism Neon Form Card */
    [data-testid="stForm"] {
        background: rgba(10, 15, 35, 0.65);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(0, 243, 255, 0.45);
        border-radius: 18px;
        padding: 1.8rem;
        box-shadow: 0 0 25px rgba(0, 243, 255, 0.15), inset 0 0 20px rgba(255, 0, 234, 0.08);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }

    [data-testid="stForm"]:hover {
        box-shadow: 0 0 35px rgba(0, 243, 255, 0.32), inset 0 0 25px rgba(255, 0, 234, 0.16);
        border-color: #00f3ff;
    }

    /* Inputs styling */
    .stNumberInput label, .stSlider label {
        font-family: 'Orbitron', sans-serif !important;
        font-size: 0.8rem !important;
        letter-spacing: 1.5px;
        color: #00f3ff !important;
        text-transform: uppercase;
    }

    .stNumberInput input {
        background-color: rgba(5, 8, 20, 0.9) !important;
        color: #ffd700 !important;
        border: 1px solid rgba(0, 243, 255, 0.4) !important;
        border-radius: 10px !important;
        font-family: 'Orbitron', sans-serif !important;
        font-size: 1rem !important;
    }

    /* Neon Predict Button */
    div.stFormSubmitButton > button {
        width: 100%;
        background: linear-gradient(90deg, #00f3ff, #b300ff);
        color: #05070e !important;
        font-family: 'Orbitron', sans-serif !important;
        font-weight: 800 !important;
        font-size: 1.05rem !important;
        letter-spacing: 2px;
        text-transform: uppercase;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.5rem !important;
        box-shadow: 0 0 20px rgba(0, 243, 255, 0.55);
        transition: all 0.25s ease !important;
        margin-top: 0.8rem;
    }

    div.stFormSubmitButton > button:hover {
        transform: translateY(-2px) scale(1.01);
        box-shadow: 0 0 32px rgba(255, 0, 234, 0.85), 0 0 18px rgba(0, 243, 255, 0.85);
        color: #ffffff !important;
    }

    /* Glowing Prediction HUD Box */
    .hud-metric-card {
        background: rgba(12, 18, 40, 0.75);
        border: 1px solid #ffd700;
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        margin: 1.5rem 0;
        box-shadow: 0 0 30px rgba(255, 215, 0, 0.25), inset 0 0 20px rgba(0, 243, 255, 0.1);
        backdrop-filter: blur(12px);
    }

    .hud-label {
        font-family: 'Orbitron', sans-serif;
        font-size: 0.85rem;
        letter-spacing: 3px;
        color: #00f3ff;
        text-transform: uppercase;
    }

    .hud-value {
        font-family: 'Orbitron', sans-serif;
        font-size: 3rem;
        font-weight: 900;
        color: #ffd700;
        text-shadow: 0 0 20px rgba(255, 215, 0, 0.75);
        margin-top: 0.3rem;
    }

    /* Section Headers */
    .section-hud {
        font-family: 'Orbitron', sans-serif;
        font-size: 1.25rem;
        letter-spacing: 2px;
        color: #ff00ea;
        text-shadow: 0 0 12px rgba(255, 0, 234, 0.55);
        margin-top: 2rem;
        margin-bottom: 0.5rem;
        text-transform: uppercase;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# 2. Interactive Mouse-Motion Neon Particle Network & Spotlight (Background Layer)
components.html(
    """
    <script>
    const parentDoc = window.parent.document;

    // Prevent duplicate injection on Streamlit reruns
    if (!parentDoc.getElementById('neon-bg-canvas')) {
        const canvas = parentDoc.createElement('canvas');
        canvas.id = 'neon-bg-canvas';
        Object.assign(canvas.style, {
            position: 'fixed',
            top: '0',
            left: '0',
            width: '100vw',
            height: '100vh',
            zIndex: '0',
            pointerEvents: 'none',
        });
        parentDoc.body.appendChild(canvas);

        // Smooth neon cursor spotlight aura
        const spotlight = parentDoc.createElement('div');
        spotlight.id = 'neon-spotlight';
        Object.assign(spotlight.style, {
            position: 'fixed',
            width: '420px',
            height: '420px',
            borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(0,243,255,0.16) 0%, rgba(255,0,234,0.08) 40%, rgba(0,0,0,0) 70%)',
            transform: 'translate(-50%, -50%)',
            pointerEvents: 'none',
            zIndex: '1',
            transition: 'left 0.06s linear, top 0.06s linear',
        });
        parentDoc.body.appendChild(spotlight);

        const ctx = canvas.getContext('2d');
        let width = canvas.width = window.parent.innerWidth;
        let height = canvas.height = window.parent.innerHeight;
        let mouse = { x: width / 2, y: height / 2, active: false };

        window.parent.addEventListener('resize', () => {
            width = canvas.width = window.parent.innerWidth;
            height = canvas.height = window.parent.innerHeight;
        });

        parentDoc.addEventListener('mousemove', (e) => {
            mouse.x = e.clientX;
            mouse.y = e.clientY;
            mouse.active = true;
            spotlight.style.left = e.clientX + 'px';
            spotlight.style.top = e.clientY + 'px';
        });

        const colors = ['#00f3ff', '#ff00ea', '#ffd700'];
        const particles = Array.from({ length: 65 }, () => ({
            x: Math.random() * width,
            y: Math.random() * height,
            vx: (Math.random() - 0.5) * 0.7,
            vy: (Math.random() - 0.5) * 0.7,
            radius: Math.random() * 2 + 1,
            color: colors[Math.floor(Math.random() * colors.length)]
        }));

        function animate() {
            ctx.clearRect(0, 0, width, height);

            for (let i = 0; i < particles.length; i++) {
                const p = particles[i];
                p.x += p.vx;
                p.y += p.vy;

                if (p.x < 0 || p.x > width) p.vx *= -1;
                if (p.y < 0 || p.y > height) p.vy *= -1;

                // Slight magnetic pull / swirl toward cursor
                if (mouse.active) {
                    const dx = mouse.x - p.x;
                    const dy = mouse.y - p.y;
                    const dist = Math.sqrt(dx * dx + dy * dy);
                    if (dist < 170) {
                        ctx.beginPath();
                        ctx.strokeStyle = `rgba(0, 243, 255, ${(1 - dist / 170) * 0.55})`;
                        ctx.lineWidth = 1.1;
                        ctx.moveTo(p.x, p.y);
                        ctx.lineTo(mouse.x, mouse.y);
                        ctx.stroke();

                        p.x += dx * 0.008;
                        p.y += dy * 0.008;
                    }
                }

                // Draw glowing node
                ctx.beginPath();
                ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
                ctx.fillStyle = p.color;
                ctx.shadowBlur = 12;
                ctx.shadowColor = p.color;
                ctx.fill();
                ctx.shadowBlur = 0;

                // Connect nearby particles
                for (let j = i + 1; j < particles.length; j++) {
                    const p2 = particles[j];
                    const dx = p.x - p2.x;
                    const dy = p.y - p2.y;
                    const dist = Math.sqrt(dx * dx + dy * dy);
                    if (dist < 120) {
                        ctx.beginPath();
                        ctx.strokeStyle = `rgba(255, 0, 234, ${(1 - dist / 120) * 0.25})`;
                        ctx.lineWidth = 0.7;
                        ctx.moveTo(p.x, p.y);
                        ctx.lineTo(p2.x, p2.y);
                        ctx.stroke();
                    }
                }
            }
            requestAnimationFrame(animate);
        }
        animate();
    }
    </script>
    """,
    height=0,
)

# 3. Header
st.markdown('<div class="cyber-title">AURA // GOLD AI</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="cyber-subtitle">Neural Commodity Price Predictor • Live Telemetry</div>',
    unsafe_allow_html=True,
)

# 4. Centered Prediction Console
left_pad, main_col, right_pad = st.columns([1, 2.6, 1])

with main_col:
    with st.form("predict_form"):
        col1, col2 = st.columns(2)
        with col1:
            open_price = st.number_input("Open ($)", min_value=1.0, value=2027.4, step=0.1)
            high_price = st.number_input("High ($)", min_value=1.0, value=2041.9, step=0.1)
        with col2:
            low_price = st.number_input("Low ($)", min_value=1.0, value=2022.2, step=0.1)
            volume = st.number_input("Volume", min_value=0.0, value=166078.0, step=100.0)
        submitted = st.form_submit_button("⚡ Execute Neural Prediction")

    if submitted:
        st.session_state.pop("prediction", None)
        try:
            with st.spinner("Running neural inference..."):
                response = requests.post(
                    API + "/predict",
                    json={
                        "Open": open_price,
                        "High": high_price,
                        "Low": low_price,
                        "Volume": volume,
                    },
                    timeout=15,
                )
                response.raise_for_status()
                st.session_state["prediction"] = response.json()
        except requests.RequestException:
            st.error("API Offline — start FastAPI with: python -m uvicorn main:app --reload")

    if "prediction" in st.session_state:
        pred = st.session_state["prediction"]["predicted_close"]
        st.markdown(
            f"""
            <div class="hud-metric-card">
                <div class="hud-label">Predicted Gold Close</div>
                <div class="hud-value">${pred:,.2f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# 5. Historical Market Chart
st.markdown('<div class="section-hud">// Historical Telemetry Matrix</div>', unsafe_allow_html=True)
days = st.slider("Time Horizon (Days)", min_value=30, max_value=500, value=120, step=10)

try:
    hist_resp = requests.get(f"{API}/history?limit={days}", timeout=15)
    hist_resp.raise_for_status()
    hist_df = pd.DataFrame(hist_resp.json())
    hist_df["Date"] = pd.to_datetime(hist_df["Date"])
    chart_df = hist_df.set_index("Date")[["Close"]].copy()

    if "prediction" in st.session_state:
        next_date = chart_df.index.max() + pd.Timedelta(days=1)
        chart_df.loc[next_date, "Predicted Close"] = st.session_state["prediction"]["predicted_close"]

    st.line_chart(chart_df, color=["#00f3ff", "#ffd700"] if "Predicted Close" in chart_df.columns else ["#00f3ff"])
except requests.RequestException:
    st.warning("Historical telemetry offline — make sure FastAPI is running on http://127.0.0.1:8000.")