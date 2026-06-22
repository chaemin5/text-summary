import os
import anthropic
import pdfplumber
import docx
import streamlit as st

# ── page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="문서 요약 도구",
    page_icon="📄",
    layout="wide",
)

st.title("📄 문서 핵심 정보 추출 및 요약 도구")
st.markdown("계약서, 보고서, 정책 문서 등에서 핵심 정보를 자동으로 추출하고 요약합니다.")

# ── sidebar: API key ──────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ 설정")
    api_key = st.text_input(
        "Anthropic API Key",
        type="password",
        placeholder="sk-ant-...",
        help="https://console.anthropic.com 에서 발급받을 수 있습니다.",
    )
    st.markdown("---")
    st.markdown("**지원 형식**")
    st.markdown("- PDF (.pdf)")
    st.markdown("- Word (.docx)")
    st.markdown("- 텍스트 직접 입력")

# ── text extractors ───────────────────────────────────────────────────────────
def extract_from_pdf(file) -> str:
    text_parts = []
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n\n".join(text_parts)


def extract_from_docx(file) -> str:
    doc = docx.Document(file)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n\n".join(paragraphs)


# ── Claude summarization ──────────────────────────────────────────────────────
SYSTEM_PROMPT = """당신은 계약서, 보고서, 정책 문서 등 다양한 문서에서 핵심 정보를 정확하게 추출하고 요약하는 전문가입니다.

문서를 분석하여 반드시 다음 형식으로 응답하세요:

## 📋 문서 개요
문서의 종류와 전반적인 내용을 2-3문장으로 설명하세요.

## 🔑 핵심 요약
문서의 가장 중요한 내용을 5-7개의 bullet point로 요약하세요.

## 📅 주요 날짜 및 기간
문서에 언급된 중요한 날짜, 기간, 마감일을 정리하세요. 없으면 "해당 없음"으로 표시하세요.

## 👥 당사자 및 관계자
문서에 등장하는 주요 인물, 조직, 기관을 정리하세요. 없으면 "해당 없음"으로 표시하세요.

## 💰 핵심 수치 및 금액
문서에 언급된 금액, 비율, 수량 등 중요한 수치를 정리하세요. 없으면 "해당 없음"으로 표시하세요.

## ⚠️ 주의사항 및 리스크
특별히 주의해야 할 조항, 의무사항, 잠재적 리스크를 정리하세요. 없으면 "해당 없음"으로 표시하세요.

## ✅ 다음 조치 사항
문서를 바탕으로 취해야 할 행동이나 후속 조치를 제안하세요. 없으면 "해당 없음"으로 표시하세요."""


def summarize_document(text: str, api_key: str) -> str:
    client = anthropic.Anthropic(api_key=api_key)

    full_response = []
    with client.messages.stream(
        model="claude-opus-4-8",
        max_tokens=4096,
        thinking={"type": "enabled", "budget_tokens": 8000},
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"다음 문서를 분석하여 핵심 정보를 추출하고 요약해주세요:\n\n{text}",
            }
        ],
    ) as stream:
        for text_chunk in stream.text_stream:
            full_response.append(text_chunk)
            yield text_chunk


# ── main UI ───────────────────────────────────────────────────────────────────
tab_upload, tab_text = st.tabs(["📁 파일 업로드", "✏️ 텍스트 직접 입력"])

document_text = ""

with tab_upload:
    uploaded_file = st.file_uploader(
        "PDF 또는 Word 파일을 업로드하세요",
        type=["pdf", "docx"],
        help="최대 200MB까지 지원됩니다.",
    )
    if uploaded_file is not None:
        with st.spinner("파일에서 텍스트를 추출하는 중..."):
            try:
                if uploaded_file.name.endswith(".pdf"):
                    document_text = extract_from_pdf(uploaded_file)
                elif uploaded_file.name.endswith(".docx"):
                    document_text = extract_from_docx(uploaded_file)

                if document_text.strip():
                    st.success(f"✅ 텍스트 추출 완료 (약 {len(document_text):,}자)")
                    with st.expander("추출된 텍스트 미리보기"):
                        st.text(document_text[:2000] + ("..." if len(document_text) > 2000 else ""))
                else:
                    st.warning("⚠️ 파일에서 텍스트를 추출할 수 없습니다. 스캔된 이미지 PDF일 수 있습니다.")
            except Exception as e:
                st.error(f"파일 처리 중 오류가 발생했습니다: {e}")

with tab_text:
    document_text_input = st.text_area(
        "분석할 텍스트를 입력하세요",
        height=300,
        placeholder="계약서, 보고서, 정책 문서 등의 내용을 붙여넣기 하세요...",
    )
    if document_text_input.strip():
        document_text = document_text_input

# ── analyze button ────────────────────────────────────────────────────────────
st.markdown("---")

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    analyze_button = st.button(
        "🔍 문서 분석 시작",
        use_container_width=True,
        type="primary",
        disabled=not (document_text.strip() and api_key.strip()),
    )

if not api_key.strip():
    st.info("💡 사이드바에서 Anthropic API Key를 입력해주세요.")
elif not document_text.strip():
    st.info("💡 파일을 업로드하거나 텍스트를 직접 입력해주세요.")

# ── results ───────────────────────────────────────────────────────────────────
if analyze_button and document_text.strip() and api_key.strip():
    st.markdown("---")
    st.subheader("📊 분석 결과")

    MAX_CHARS = 100_000
    text_to_analyze = document_text[:MAX_CHARS]
    if len(document_text) > MAX_CHARS:
        st.warning(f"⚠️ 문서가 너무 깁니다. 처음 {MAX_CHARS:,}자만 분석합니다.")

    result_container = st.empty()
    full_result = []

    try:
        with st.spinner("Claude가 문서를 분석하는 중입니다..."):
            for chunk in summarize_document(text_to_analyze, api_key):
                full_result.append(chunk)
                result_container.markdown("".join(full_result))

        st.success("✅ 분석 완료!")

        st.download_button(
            label="📥 결과 다운로드 (.txt)",
            data="".join(full_result),
            file_name="document_summary.txt",
            mime="text/plain",
        )

    except anthropic.AuthenticationError:
        st.error("❌ API Key가 유효하지 않습니다. 사이드바에서 올바른 API Key를 입력해주세요.")
    except anthropic.RateLimitError:
        st.error("❌ API 요청 한도를 초과했습니다. 잠시 후 다시 시도해주세요.")
    except Exception as e:
        st.error(f"❌ 오류가 발생했습니다: {e}")
