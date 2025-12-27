import streamlit as st
from gtts import gTTS
from io import BytesIO
import base64
import streamlit.components.v1 as components
from openai import OpenAI

st.set_page_config(page_title="Trợ lý Lịch sử 4.0", layout="centered")

# ====== DÙNG API KEY TỪ STREAMLIT SECRETS ======
client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

def tra_loi_AI_lich_su(cau_hoi: str):
    prompt = (
        "Bạn là trợ lý chuyên về lịch sử. "
        "Hãy trả lời ngắn gọn, chính xác và không nói lan man.\n"
        f"Câu hỏi: {cau_hoi}\nTrả lời:"
    )
    try:
        completion = client.responses.create(
            model="gpt-4o-mini",
            input=prompt
        )
        return completion.output_text
    except Exception as e:
        return f"AI gặp lỗi: {e}"
def tom_tat_3_y(cau_tra_loi: str):
    prompt = (
        "Hãy tóm tắt nội dung lịch sử sau thành 3 ý ngắn gọn, "
        "mỗi ý 1 dòng, không lan man:\n"
        f"{cau_tra_loi}"
    )
    try:
        res = client.responses.create(
            model="gpt-4o-mini",
            input=prompt
        )
        return res.output_text
    except:
        return None
   
# ======================
# 🔍 TỪ KHÓA LỊCH SỬ
# ======================
history_keywords = [
    "lịch sử", "chiến tranh", "khởi nghĩa", "cách mạng",
    "triều đại", "vua", "thế chiến", "cổ đại", "trung đại",
    "hiện đại", "di tích", "danh lam", "quân", "trận",
    "đế quốc", "là ai", "bác hồ", "hồ chí minh", "nạn đói", "thế giới", 
    "kể tên", "thông tin", "phát xít", "dân chủ", "hậu quả", "mỹ la-tinh", 
    "kinh tế", "hiệp hội", "giặc đói", "chiến dịch", "phong trào", "thắng lợi", "trật tự","xã hội",
    "thành tựu", "xu thế", "điện biên phủ"

]

def is_history_question(question):
    q = question.lower()
    for kw in history_keywords:
        if kw in q:
            return True
    return False

# ======================
# ⚙️ CẤU HÌNH TRANG
# ======================

if "audio_unlocked" not in st.session_state:
    st.session_state["audio_unlocked"] = False

st.title("📚 TRỢ LÝ LỊCH SỬ 4.0")
st.write("👉 Bấm BẬT ÂM THANH (chỉ 1 lần), sau đó nhập câu hỏi rồi bấm Trả lời.")
st.write("📱 Trên IOS phải bấm ▶ để nghe.")
st.write("📱 Android/PC tự phát âm thanh.")

st.markdown("""
<style>
/* ===== NỀN GIẤY CỔ ===== */
.stApp {
    background: linear-gradient(180deg, #f6f1e7, #efe7d8);
    color: #2b2b2b;
    font-family: "Segoe UI", serif;
}

/* ===== TIÊU ĐỀ ===== */
h1 {
    color: #4b2e1f;
    text-align: center;
    letter-spacing: 1.5px;
    margin-bottom: 10px;
}

h2, h3 {
    color: #5c3b28;
}

/* ===== Ô NHẬP – MỀM NHƯ SỔ TAY (FIX CHỮ) ===== */
input[type="text"] {
    background-color: #fffdf8;
    border: 2px dashed #9c7a4a;
    border-radius: 18px;
    padding: 14px;
    font-size: 16px;

    color: #000000 !important;        /* 👈 chữ người dùng nhập */
    font-weight: 500;

    transition: all 0.25s ease;
}

/* Placeholder: Nhập câu hỏi lịch sử */
input[type="text"]::placeholder {
    color: #3b2f1c !important;        /* 👈 nâu đậm cổ */
    opacity: 1;                       /* 👈 BẮT BUỘC */
    font-style: italic;
}

/* Khi focus */
input[type="text"]:focus {
    outline: none;
    border-color: #6b4a2d;
    box-shadow: 0 0 0 3px rgba(107,74,45,0.15);
}

/* ===== NÚT – NHÚN NHẢY NHẸ ===== */
.stButton > button {
    background: linear-gradient(180deg, #7a5536, #5c3b28);
    color: white;
    border-radius: 20px;
    padding: 14px 30px;
    font-size: 16px;
    font-weight: 600;
    border: none;
    cursor: pointer;
    box-shadow: 0 6px 0 #4b2e1f;
    animation: pulse 2.5s infinite;
}

/* Hover = chơi */
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 0 #3a2216;
}

/* ===== TRỢ LÝ ĐANG PHÂN TÍCH ===== */
.analysis-box {
    margin-top: 12px;
    padding: 14px 18px;
    background-color: #f3ead7;
    border-left: 6px solid #7a5536;
    border-radius: 14px;
    font-style: italic;
    color: #4b2e1f;
    font-weight: 500;
    animation: fadePulse 1.6s infinite;
}

@keyframes fadePulse {
    0% { opacity: 0.6; }
    50% { opacity: 1; }
    100% { opacity: 0.6; }
}

/* Click = nhấn */
.stButton > button:active {
    transform: translateY(4px);
    box-shadow: 0 2px 0 #3a2216;
}

/* Nhịp thở */
@keyframes pulse {
    0% { transform: scale(1); }
    50% { transform: scale(1.02); }
    100% { transform: scale(1); }
}

/* ===== THẺ TRẢ LỜI – NHƯ THẺ HỌC ===== */
.stAlert, .stInfo {
    background-color: #fff8e9;
    border-radius: 22px;
    padding: 18px;
    margin-top: 14px;
    box-shadow: 0 10px 18px rgba(0,0,0,0.12);
    border-left: 8px solid #6b4a2d;
    animation: pop 0.35s ease;
}

/* Thẻ ghi nhớ */
.stInfo {
    border-left-color: #3f6b4f;
    background-color: #eef5ef;
}

/* Thẻ bật ra */
@keyframes pop {
    from {
        transform: scale(0.95);
        opacity: 0;
    }
    to {
        transform: scale(1);
        opacity: 1;
    }
}

/* ===== AUDIO ===== */
audio {
    margin-top: 12px;
    border-radius: 14px;
}

/* ===== CHI TIẾT NHÍ NHẢNH ===== */
label {
    font-weight: 600;
}

label::before {
    content: "🖋️ ";
}

</style>

# ======================
# 🔓 NÚT BẬT ÂM THANH
# ======================
if st.button("🔊 BẬT ÂM THANH (1 lần)"):
    js = """
    <script>
        try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            if (ctx.state === 'suspended') ctx.resume();
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            gain.gain.value = 0;
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start();
            osc.stop(ctx.currentTime + 0.05);
        } catch(e) {}
    </script>
    """
    components.html(js, height=0)
    st.session_state["audio_unlocked"] = True
    st.success("Âm thanh đã mở khoá!")


# ======================
# 📜 DỮ LIỆU LỊCH SỬ CƠ BẢN
# ======================
lich_su_data = {
    "trưng trắc": "Hai Bà Trưng khởi nghĩa chống quân Hán năm 40 sau Công Nguyên.",
    "ngô quyền": "Ngô Quyền đánh bại quân Nam Hán trên sông Bạch Đằng năm 938.",
    "lý thái tổ": "Năm 1010, Lý Thái Tổ dời đô về Thăng Long.",
    "trần hưng đạo": "Trần Hưng Đạo ba lần đánh bại quân Nguyên – Mông.",
    "lê lợi": "Lê Lợi lãnh đạo khởi nghĩa Lam Sơn và giành độc lập năm 1428."
}

def tra_loi_lich_su(cau_hoi: str):
    if not cau_hoi:
        return "Vui lòng nhập câu hỏi."
    cau_hoi = cau_hoi.lower()
    for key, value in lich_su_data.items():
        if key in cau_hoi:
            return value
    return None  # Không trả lời → dùng AI


# ======================
# 💬 GIAO DIỆN
# ======================
cau_hoi = st.text_input("❓ Nhập câu hỏi lịch sử:")

if st.button("📖 Trả lời"):

    # 🔒 CHẶN CÂU HỎI KHÔNG PHẢI LỊCH SỬ
    if not is_history_question(cau_hoi):
        st.error("❗ Tôi chỉ trả lời câu hỏi về lịch sử. Hãy thử hỏi lại nhé!")
        st.stop()
    # 📜 HIỆU ỨNG ĐANG PHÂN TÍCH
    analysis_placeholder = st.empty()
    analysis_placeholder.markdown(
        '<div class="analysis-box">📜 Trợ lý lịch sử đang phân tích...</div>',
        unsafe_allow_html=True
    )

# ⚙️ XỬ LÝ TRẢ LỜI
    tra_loi = tra_loi_lich_su(cau_hoi)
    if tra_loi is None:
       tra_loi = tra_loi_AI_lich_su(cau_hoi)  

    # ❌ XOÁ DÒNG PHÂN TÍCH
    analysis_placeholder.empty()

    st.success(tra_loi)

    # 📌 GHI NHỚ NHANH
    st.markdown("### 📌 Ghi nhớ nhanh")
    tom_tat = tom_tat_3_y(tra_loi)
    if tom_tat:
        st.info(tom_tat)

    # 🔊 TTS
    try:
        mp3_fp = BytesIO()
        gTTS(text=tra_loi, lang="vi").write_to_fp(mp3_fp)
        mp3_fp.seek(0)
        audio_b64 = base64.b64encode(mp3_fp.read()).decode()
    except:
        st.error("Lỗi tạo giọng nói.")
        audio_b64 = None

    if audio_b64:
        unlocked = "true" if st.session_state["audio_unlocked"] else "false"

        audio_html = f"""
        <div id="tts"></div>
        <script>
          (function(){{
            const isIOS = /iPhone|iPad|iPod/.test(navigator.userAgent);
            const unlocked = {unlocked};
            const audio = document.createElement('audio');
            audio.src = "data:audio/mp3;base64,{audio_b64}";
            audio.controls = true;
            audio.playsInline = true;
            document.getElementById("tts").appendChild(audio);

            if (!isIOS && unlocked) {{
                audio.autoplay = true;
                audio.play().catch(()=>{{}});
            }}
          }})();
        </script>
        """
        components.html(audio_html, height=120)
