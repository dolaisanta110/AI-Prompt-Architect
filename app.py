import streamlit as st
import json
import os
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# 1. Cấu hình giao diện và phông nền tối sang trọng
st.set_page_config(
    page_title="AI Prompt Architect - Trình Kiến Tạo Mô Tả AI",
    page_icon="🪄",
    layout="wide"
)

# Thêm CSS tùy chỉnh cho đồng bộ giao diện tối nghệ thuật
st.markdown("""
<style>
    .stApp {
        background-color: #0d0f12;
        color: #f1f5f9;
    }
    .stTextArea textarea {
        background-color: #090b10 !important;
        color: #f1f5f9 !important;
        border: 1px solid #222a3f !important;
        border-radius: 12px !important;
    }
    .stButton button {
        background: linear-gradient(135deg, #f59e0b, #d97706) !important;
        color: white !important;
        border: none !important;
        padding: 0.6rem 2rem !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease;
    }
    .stButton button:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 15px rgba(245, 158, 11, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# 2. Định nghĩa cấu trúc dữ liệu mong muốn (Pydantic)
class PromptSpec(BaseModel):
    coreAction: str = Field(description="Hành động cốt lõi diễn ra trong cảnh, chi tiết về các chuyển động chính.")
    visualScene: str = Field(description="Mô tả hình ảnh trực quan chi tiết về bối cảnh, bố cục, màu sắc, ánh sáng, góc quay.")
    subjectDetails: str = Field(description="Chi tiết về ngoại hình, cấu tạo, chất liệu và biểu cảm của các đối tượng chính.")
    backdropDetails: str = Field(description="Môi trường xung quanh, chiều sâu trường ảnh, không khí, thời tiết, phông nền.")
    englishPromptImage: str = Field(description="Prompt tối ưu hóa bằng tiếng Anh để tạo hình ảnh nghệ thuật cao (Midjourney/SDXL).")
    englishPromptVideo: str = Field(description="Prompt tối ưu hóa bằng tiếng Anh kèm chỉ dẫn góc máy để tạo video sống động (Sora/Runway/Luma).")

# Lấy API Key từ Secrets của Streamlit Cloud hoặc biến môi trường cục bộ
api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")

# Khởi tạo Client nếu đã có API Key
client = None
if api_key:
    client = genai.Client(api_key=api_key)

# 3. Phần Header giao diện
st.title("🪄 AI Prompt Architect")
st.caption("Chuyển văn bản thô sơ thành bối cảnh điện ảnh siêu chi tiết & Prompt chuẩn AI")

# Gợi ý một số văn bản thô để người dùng thử nghiệm nhanh
presets = {
    "Ví dụ Y Sinh": "Không phải vì chúng ta ăn ít protein đi, mà là vì cơ thể và cơ bắp của chúng ta bắt đầu phản ứng với protein không còn như trước nữa",
    "Thả đèn lồng": "Con thuyền gỗ cổ kính lướt chậm rãi trên dòng sông sương mù huyền ảo vào ban đêm, xung quanh là hàng ngàn chiếc đèn lồng hoa sen lấp lánh đang trôi dạt",
    "Sao Hỏa": "Một phi hành gia đơn độc đứng trên cồn cát đỏ rực của sao Hỏa, ngước nhìn lên hai mặt trăng khổng lồ đang che khuất mặt trời lúc hoàng hôn rực rỡ"
}

# Tạo 2 cột chính
col_left, col_right = st.columns([5, 7], gap="large")

with col_left:
    st.subheader("💡 Ý tưởng ban đầu (Văn bản thô)")
    
    # Nút bấm chọn ví dụ nhanh
    cols_btn = st.columns(3)
    for i, (title, text) in enumerate(presets.items()):
        if cols_btn[i].button(title, use_container_width=True):
            st.session_state.input_text = text

    # Khung nhập liệu văn bản thô
    if "input_text" not in st.session_state:
        st.session_state.input_text = ""
        
    user_input = st.text_area(
        label="Nhập mô tả của bạn:",
        value=st.session_state.input_text,
        height=180,
        placeholder="Nhập hoặc chọn một ý tưởng thô sơ ở trên...",
        key="main_input"
    )

    btn_generate = st.button("🚀 Kiến tạo bối cảnh & Prompts")

with col_right:
    st.subheader("🖥️ Bản Đặc Tả & Prompt AI")
    
    if btn_generate and user_input.strip():
        if not client:
            st.error("❌ Chưa tìm thấy GEMINI_API_KEY. Vui lòng thiết lập API key trong Streamlit Secrets!")
        else:
            with st.spinner("Đang phân tích bối cảnh, tính toán chuyển động vật lý và biên dịch prompt..."):
                try:
                    # Gửi yêu cầu phân tích cấu trúc sang Gemini
                    system_instruction = (
                        "Bạn là một chuyên gia Điện ảnh và chuyên viên viết Prompt hàng đầu cho Midjourney, Sora, Runway Gen-3. "
                        "Nhận văn bản thô và chuyển thể chi tiết dựa trên bối cảnh, hành động vật lý cốt lõi, "
                        "ánh sáng, góc máy nghệ thuật."
                    )
                    
                    response = client.models.generate_content(
                        model='gemini-2.5-flash',
                        contents=f"Chuyển thể văn bản sau: '{user_input}'",
                        config=types.GenerateContentConfig(
                            system_instruction=system_instruction,
                            response_mime_type="application/json",
                            response_schema=PromptSpec,
                        ),
                    )
                    
                    # Giải nén JSON kết quả
                    result = json.loads(response.text)
                    
                    # Lưu vào Session State để không bị mất khi render lại
                    st.session_state.result = result
                    
                except Exception as e:
                    st.error(f"Đã xảy ra lỗi khi gọi AI: {str(e)}")
    
    # Hiển thị kết quả kiến tạo
    if "result" in st.session_state:
        res = st.session_state.result
        
        tab1, tab2 = st.tabs(["📝 Bản Phân Tích Chi Tiết", "🎨 English Prompts (Tạo Ảnh & Video)"])
        
        with tab1:
            st.markdown(f"**🎬 Hành động cốt lõi (Core Action):**\n{res['coreAction']}")
            st.markdown(f"**👁️ Hình ảnh trực quan (Visual & Lighting):**\n{res['visualScene']}")
            
            sub_col1, sub_col2 = st.columns(2)
            with sub_col1:
                st.info(f"**🧬 Chi tiết chủ thể:**\n{res['subjectDetails']}")
            with sub_col2:
                st.info(f"**🌌 Bối cảnh & Không gian:**\n{res['backdropDetails']}")
                
        with tab2:
            st.markdown("#### 📸 Midjourney / Stable Diffusion Prompt:")
            st.code(res['englishPromptImage'], language="text")
            
            st.markdown("#### 📹 Sora / Runway Gen-3 / Luma Video Prompt:")
            st.code(res['englishPromptVideo'], language="text")
            
            # Tính năng tùy chọn: Sinh ảnh minh họa thử nghiệm bằng Imagen 3
            if st.button("🖼️ Sinh ảnh minh họa thử nghiệm"):
                with st.spinner("Imagen 3 đang vẽ phác thảo bối cảnh..."):
                    try:
                        img_response = client.models.generate_images(
                            model='imagen-3.0-generate-002',
                            prompt=res['englishPromptImage'],
                            config=types.GenerateImagesConfig(
                                number_of_images=1,
                                aspect_ratio="16:9",
                                output_mime_type="image/png"
                            )
                        )
                        for generated_image in img_response.generated_images:
                            st.image(generated_image.image.image_bytes, caption="Ảnh minh họa phác thảo bởi Imagen 3", use_container_width=True)
                    except Exception as img_err:
                        st.error(f"Không thể sinh ảnh thử nghiệm: {str(img_err)}")
