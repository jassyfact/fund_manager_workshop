# 🎨 AI 4컷 만화 생성기

스크립트(시나리오)를 입력하면 AI가 자동으로 분석하여 4컷 만화를 생성하는 웹 애플리케이션입니다.

## 📋 기능

- **스크립트 분석**: Claude 3.5 Sonnet을 사용하여 입력된 스크립트를 4개의 장면(기-승-전-결)으로 분석
- **이미지 생성**: Amazon Titan Image Generator v2를 사용하여 각 장면에 맞는 만화 이미지를 생성
- **실시간 진행 상황**: 분석 및 이미지 생성 과정을 실시간으로 확인
- **웹 인터페이스**: Streamlit 기반의 직관적인 사용자 인터페이스

## 🏗️ 아키텍처

```
사용자 입력 (스크립트)
    ↓
[Streamlit Web UI]
    ↓
[AWS Bedrock AgentCore Runtime]
    ↓
[Comic Generator Agent]
    ├─→ [Claude 3.5 Sonnet] - 시나리오 분석
    └─→ [Amazon Titan Image Generator v2] - 이미지 생성 (4개)
    ↓
4컷 만화 출력
```

### 주요 구성 요소

- **comic_generator.py**: 메인 로직 (시나리오 분석 + 이미지 생성)
- **app.py**: Streamlit 웹 인터페이스
- **deploy.py**: AWS Bedrock AgentCore Runtime 배포 스크립트
- **cleanup.py**: 리소스 정리 스크립트

## 🚀 배포 방법

### 사전 요구사항

- Python 3.10+
- AWS CLI 설정 완료
- AWS Bedrock 모델 액세스 권한:
  - `anthropic.claude-3-5-sonnet-20241022-v2:0`
  - `amazon.titan-image-generator-v2:0`

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. AWS 배포

```bash
cd financial_analyst
python deploy.py
```

배포가 완료되면 `deployment_info.json` 파일이 생성됩니다.

### 3. 웹 애플리케이션 실행

```bash
streamlit run app.py
```

브라우저에서 자동으로 열리며, 스크립트를 입력하고 만화를 생성할 수 있습니다.

## 📖 사용 방법

1. 웹 인터페이스에서 스크립트 입력 영역에 스토리를 작성
2. "만화 생성" 버튼 클릭
3. AI가 스크립트를 분석하고 4개의 장면으로 분할
4. 각 장면에 대한 이미지가 순차적으로 생성
5. 완성된 4컷 만화를 2x2 그리드로 확인

### 예시 스크립트

```
회사원 철수는 오늘도 야근을 하고 있었다.
갑자기 컴퓨터 화면에 "AI가 당신의 일을 도와드립니다"라는 메시지가 떴다.
철수는 반신반의하며 AI에게 작업을 맡겼다.
다음날 출근했더니 모든 업무가 완벽하게 처리되어 있었고, 철수는 기쁨의 눈물을 흘렸다.
```

## 🔧 고급 설정

### 모델 변경

`comic_generator.py`의 `Config` 클래스에서 모델 ID를 변경할 수 있습니다:

```python
class Config:
    CLAUDE_MODEL_ID = "anthropic.claude-3-5-sonnet-20241022-v2:0"
    IMAGE_MODEL_ID = "amazon.titan-image-generator-v2:0"
    REGION = "us-west-2"
```

### 이미지 스타일 조정

`comic_generator.py`의 `_generate_image_from_prompt` 메서드에서 프롬프트를 조정할 수 있습니다.

## 🧹 정리

모든 AWS 리소스를 삭제하려면:

```bash
python cleanup.py
```

이 스크립트는 다음을 삭제합니다:
- AgentCore Runtime
- ECR 리포지토리
- IAM 역할
- 로컬 배포 파일

## 📦 의존성

주요 라이브러리:
- `strands-agents`: AI 에이전트 프레임워크
- `bedrock-agentcore`: AWS Bedrock AgentCore Runtime
- `streamlit`: 웹 인터페이스
- `boto3`: AWS SDK
- `Pillow`: 이미지 처리

## 🔒 보안 고려사항

- AWS 자격 증명은 안전하게 관리하세요
- Bedrock 모델 액세스 권한을 적절히 제한하세요
- 프로덕션 환경에서는 IAM 역할의 권한을 최소화하세요

## 📝 라이선스

이 프로젝트는 교육 및 연구 목적으로 제공됩니다.

## 🤝 기여

개선 사항이나 버그 리포트는 이슈 또는 PR로 제출해 주세요.

---

**Powered by AWS Bedrock | Claude 3.5 Sonnet + Amazon Titan Image Generator v2**
