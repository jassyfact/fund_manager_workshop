"""
app.py

4컷 만화 생성기 Streamlit 애플리케이션
"""

import streamlit as st
import json
import boto3
import base64
from io import BytesIO
from pathlib import Path

st.set_page_config(page_title="4컷 만화 생성기", layout="wide")
st.title("🎨 AI 4컷 만화 생성기")

# 배포 정보 로드
try:
    with open(Path(__file__).parent / "deployment_info.json", "r") as f:
        deployment_info = json.load(f)
    AGENT_ARN = deployment_info["agent_arn"]
    REGION = deployment_info["region"]
except Exception as e:
    st.error("배포 정보를 찾을 수 없습니다. deploy.py를 먼저 실행해주세요.")
    st.stop()

agentcore_client = boto3.client('bedrock-agentcore', region_name=REGION)


def display_comic_panel(panel_data, col):
    """4컷 만화의 각 패널을 표시"""
    with col:
        st.markdown(f"### 패널 {panel_data['panel_number']}")

        # 이미지 표시
        if panel_data.get("image"):
            try:
                image_bytes = base64.b64decode(panel_data["image"])
                st.image(image_bytes, use_container_width=True)
            except Exception as e:
                st.error(f"이미지 표시 오류: {e}")

        # 대사 표시
        if panel_data.get("dialogue"):
            st.markdown(f"**💬** {panel_data['dialogue']}")

        # 설명 표시
        with st.expander("장면 설명"):
            st.write(panel_data.get("description", ""))


def invoke_comic_generator(script):
    """AgentCore Runtime 호출하여 4컷 만화 생성"""
    try:
        response = agentcore_client.invoke_agent_runtime(
            agentRuntimeArn=AGENT_ARN,
            qualifier="DEFAULT",
            payload=json.dumps({"script": script})
        )

        # 진행 상황 표시용 컨테이너
        status_container = st.container()
        progress_bar = st.progress(0)
        status_text = st.empty()

        # 분석 결과 표시용
        analysis_container = st.expander("📝 시나리오 분석", expanded=False)
        analysis_text = ""

        # 패널 저장
        panels = []
        comic_title = "4컷 만화"

        for line in response["response"].iter_lines(chunk_size=1):
            if line and line.decode("utf-8").startswith("data: "):
                try:
                    event_data = json.loads(line.decode("utf-8")[6:])
                    event_type = event_data.get("type")

                    if event_type == "status":
                        message = event_data.get("message", "")
                        step = event_data.get("step", "")
                        panel = event_data.get("panel", 0)

                        status_text.markdown(f"**🔄 {message}**")

                        # 진행률 업데이트
                        if step == "analyzing":
                            progress_bar.progress(10)
                        elif step == "parsing":
                            progress_bar.progress(25)
                        elif step == "generating_image":
                            progress = 25 + (panel * 18)  # 25% + 각 패널당 18%
                            progress_bar.progress(progress)

                    elif event_type == "analysis_chunk":
                        chunk = event_data.get("data", "")
                        analysis_text += chunk
                        analysis_container.markdown(analysis_text)

                    elif event_type == "panel_complete":
                        panel_data = event_data.get("panel", {})
                        panels.append(panel_data)

                        panel_num = panel_data.get("panel_number", 0)
                        status_text.markdown(f"**✅ 패널 {panel_num}/4 완료!**")

                    elif event_type == "complete":
                        result = event_data.get("result", {})
                        comic_title = result.get("title", "4컷 만화")
                        panels = result.get("panels", [])

                        progress_bar.progress(100)
                        status_text.markdown(f"**🎉 {comic_title} 생성 완료!**")

                        return {
                            "status": "success",
                            "title": comic_title,
                            "panels": panels
                        }

                    elif event_type == "error":
                        error_msg = event_data.get("error", "Unknown error")
                        # 에러를 표시하되, 패널별 에러는 계속 진행
                        st.error(f"⚠️ {error_msg}")
                        # 전체 에러가 아니라면 계속 진행
                        if "만화 생성 중 오류" in error_msg or "파싱 실패" in error_msg:
                            return {"status": "error", "error": error_msg}

                except json.JSONDecodeError:
                    continue

        return {"status": "success", "title": comic_title, "panels": panels}

    except Exception as e:
        return {"status": "error", "error": str(e)}


# 앱 설명
st.markdown("""
### 사용 방법
1. 아래 텍스트 영역에 만화로 만들고 싶은 스크립트를 입력하세요
2. "만화 생성" 버튼을 클릭하세요
3. AI가 스크립트를 분석하고 4컷 만화를 생성합니다

**예시 스크립트:**
```
회사원 철수는 오늘도 야근을 하고 있었다.
갑자기 컴퓨터 화면에 "AI가 당신의 일을 도와드립니다"라는 메시지가 떴다.
철수는 반신반의하며 AI에게 작업을 맡겼다.
다음날 출근했더니 모든 업무가 완벽하게 처리되어 있었고, 철수는 기쁨의 눈물을 흘렸다.
```
""")

st.divider()

# 스크립트 입력
script_input = st.text_area(
    "📖 스크립트 입력",
    height=200,
    placeholder="만화로 만들고 싶은 스토리를 입력하세요...\n\n예시: 어느 날 고양이가 사람의 말을 하기 시작했다. 주인은 깜짝 놀랐지만 고양이는 태연하게 '밥 줘'라고 말했다...",
    help="자유롭게 스토리를 작성하세요. AI가 이를 4컷 만화로 변환합니다."
)

# 스타일 옵션 (선택적)
with st.expander("⚙️ 고급 옵션"):
    st.info("현재 버전에서는 만화 스타일로 자동 생성됩니다. 향후 다양한 스타일 옵션이 추가될 예정입니다.")

generate_button = st.button("🎨 만화 생성", type="primary", use_container_width=True)

# 만화 생성
if generate_button:
    if not script_input or len(script_input.strip()) < 20:
        st.error("스크립트를 최소 20자 이상 입력해주세요.")
    else:
        st.divider()
        st.subheader("🎬 만화 생성 중...")

        with st.spinner("AI가 열심히 만화를 그리고 있습니다..."):
            result = invoke_comic_generator(script_input)

            if result['status'] == 'error':
                st.error(f"❌ 만화 생성 중 오류가 발생했습니다: {result.get('error', 'Unknown error')}")
            elif result['status'] == 'success':
                st.divider()
                st.header(f"🎨 {result.get('title', '4컷 만화')}")

                panels = result.get('panels', [])

                if len(panels) >= 4:
                    # 2x2 그리드로 패널 표시
                    col1, col2 = st.columns(2)
                    display_comic_panel(panels[0], col1)
                    display_comic_panel(panels[1], col2)

                    col3, col4 = st.columns(2)
                    display_comic_panel(panels[2], col3)
                    display_comic_panel(panels[3], col4)

                    # 다운로드 옵션
                    st.divider()
                    st.markdown("### 💾 다운로드")
                    st.info("개별 이미지를 다운로드하려면 각 이미지 위에서 우클릭하세요.")
                else:
                    st.warning(f"⚠️ {len(panels)}개의 패널만 생성되었습니다.")
                    for panel in panels:
                        col = st.columns(1)[0]
                        display_comic_panel(panel, col)

# 푸터
st.divider()
st.markdown("""
<div style='text-align: center; color: gray; font-size: 0.8em;'>
Powered by AWS Bedrock | Claude 3.5 Sonnet + Amazon Titan Image Generator
</div>
""", unsafe_allow_html=True)
