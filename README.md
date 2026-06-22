# 문서 핵심 정보 추출 및 요약 도구

PDF, Word 문서, 또는 텍스트에서 핵심 정보를 자동으로 추출하고 요약하는 Streamlit 앱입니다.

## 기능

- PDF (`.pdf`) 파일 업로드 및 텍스트 추출
- Word (`.docx`) 파일 업로드 및 텍스트 추출
- 텍스트 직접 입력
- Claude AI를 활용한 구조화된 요약 (개요, 핵심 요약, 날짜, 당사자, 수치, 주의사항, 다음 조치)
- 분석 결과 `.txt` 파일로 다운로드

## 실행 방법

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 환경 요건

- Python 3.9+
- [Anthropic API Key](https://console.anthropic.com) (앱 사이드바에서 입력)
