"""
comic_generator.py

4컷 만화 생성기 - 스크립트를 분석하여 4컷 만화를 생성하는 AI 에이전트
"""

import json
import base64
import boto3
from strands import Agent
from strands.models.bedrock import BedrockModel
from bedrock_agentcore.runtime import BedrockAgentCoreApp

app = BedrockAgentCoreApp()

class Config:
    """Comic Generator 설정"""
    # Claude 모델 (시나리오 분석용)
    CLAUDE_MODEL_ID = "anthropic.claude-3-5-sonnet-20241022-v2:0"
    CLAUDE_TEMPERATURE = 0.7
    CLAUDE_MAX_TOKENS = 4000

    # 이미지 생성 모델 (Amazon Titan Image Generator)
    IMAGE_MODEL_ID = "amazon.titan-image-generator-v2:0"

    # AWS 리전
    REGION = "us-west-2"


class ComicGenerator:
    """스크립트를 분석하여 4컷 만화를 생성하는 AI 에이전트"""

    def __init__(self):
        self.bedrock_runtime = boto3.client('bedrock-runtime', region_name=Config.REGION)

        # 시나리오 분석용 Claude Agent
        self.scenario_analyzer = Agent(
            name="scenario_analyzer",
            model=BedrockModel(
                model_id=Config.CLAUDE_MODEL_ID,
                temperature=Config.CLAUDE_TEMPERATURE,
                max_tokens=Config.CLAUDE_MAX_TOKENS
            ),
            system_prompt=self._get_scenario_analysis_prompt()
        )

    def _get_scenario_analysis_prompt(self) -> str:
        return """당신은 만화 시나리오 전문가입니다. 사용자가 제공한 스크립트를 분석하여 4컷 만화로 구성합니다.

주요 역할:
1. 입력된 스크립트의 핵심 줄거리를 파악합니다
2. 스토리를 4개의 장면(기-승-전-결)으로 나눕니다
3. 각 장면마다 상세한 비주얼 설명을 생성합니다

출력 형식 (반드시 JSON만 출력):
{
  "title": "만화 제목",
  "scenes": [
    {
      "panel_number": 1,
      "description": "장면의 스토리 설명",
      "visual_prompt": "이미지 생성을 위한 상세한 영문 프롬프트 (분위기, 캐릭터, 배경, 구도 등)",
      "dialogue": "대사 또는 나레이션"
    },
    {
      "panel_number": 2,
      "description": "...",
      "visual_prompt": "...",
      "dialogue": "..."
    },
    {
      "panel_number": 3,
      "description": "...",
      "visual_prompt": "...",
      "dialogue": "..."
    },
    {
      "panel_number": 4,
      "description": "...",
      "visual_prompt": "...",
      "dialogue": "..."
    }
  ]
}

중요 지침:
- visual_prompt는 영문으로 작성하며, 구체적이고 상세하게 작성합니다
- visual_prompt에는 "comic panel style, manga style, clean lines" 등의 스타일 키워드를 포함합니다
- 각 장면은 시각적으로 명확하게 구분되어야 합니다
- 대사는 간결하고 임팩트 있게 작성합니다
- 반드시 유효한 JSON 형식으로만 응답합니다"""

    def _generate_image_from_prompt(self, prompt: str, panel_number: int) -> str:
        """Bedrock Amazon Titan을 사용하여 이미지 생성"""
        try:
            # 만화 스타일 강화
            enhanced_prompt = f"comic panel art, manga style, {prompt}, clean lines, vibrant colors, professional illustration, 4-panel comic style"

            # Amazon Titan Image Generator v2 API 형식
            body = json.dumps({
                "taskType": "TEXT_IMAGE",
                "textToImageParams": {
                    "text": enhanced_prompt,
                    "negativeText": "blurry, low quality, distorted, ugly, bad anatomy"
                },
                "imageGenerationConfig": {
                    "numberOfImages": 1,
                    "quality": "standard",
                    "height": 512,
                    "width": 512,
                    "cfgScale": 8.0,
                    "seed": 42 + panel_number
                }
            })

            response = self.bedrock_runtime.invoke_model(
                modelId=Config.IMAGE_MODEL_ID,
                body=body,
                contentType="application/json",
                accept="application/json"
            )

            response_body = json.loads(response['body'].read())

            # Titan은 'images' 키에 base64 인코딩된 이미지를 반환
            if 'images' in response_body and len(response_body['images']) > 0:
                image_base64 = response_body['images'][0]
                return image_base64
            else:
                raise Exception(f"이미지 생성 실패: 응답에 이미지가 없습니다. 응답: {response_body}")

        except Exception as e:
            # 더 자세한 에러 로깅
            import traceback
            error_detail = traceback.format_exc()
            raise Exception(f"이미지 생성 중 오류 (Panel {panel_number}): {str(e)}\n상세: {error_detail}")

    async def generate_comic_async(self, script: str):
        """스크립트를 분석하고 4컷 만화를 생성하는 메인 함수 (스트리밍)"""
        try:
            # Step 1: 시나리오 분석
            yield {
                "type": "status",
                "message": "스크립트를 분석하고 있습니다...",
                "step": "analyzing"
            }

            analysis_result = ""
            async for event in self.scenario_analyzer.stream_async(script):
                if "data" in event:
                    chunk = event["data"]
                    analysis_result += chunk
                    yield {
                        "type": "analysis_chunk",
                        "data": chunk
                    }

            # JSON 파싱
            yield {
                "type": "status",
                "message": "장면 구성을 완료했습니다. 이미지를 생성하고 있습니다...",
                "step": "parsing"
            }

            # JSON 추출
            analysis_result = analysis_result.strip()
            if analysis_result.startswith("```json"):
                analysis_result = analysis_result[7:]
            if analysis_result.startswith("```"):
                analysis_result = analysis_result[3:]
            if analysis_result.endswith("```"):
                analysis_result = analysis_result[:-3]
            analysis_result = analysis_result.strip()

            scenario = json.loads(analysis_result)

            # Step 2: 각 장면에 대해 이미지 생성
            comic_panels = []
            for scene in scenario.get("scenes", []):
                panel_number = scene.get("panel_number", 0)

                yield {
                    "type": "status",
                    "message": f"패널 {panel_number}/4 이미지 생성 중...",
                    "step": "generating_image",
                    "panel": panel_number
                }

                try:
                    image_base64 = self._generate_image_from_prompt(
                        scene.get("visual_prompt", ""),
                        panel_number
                    )

                    panel_data = {
                        "panel_number": panel_number,
                        "description": scene.get("description", ""),
                        "dialogue": scene.get("dialogue", ""),
                        "image": image_base64
                    }
                    comic_panels.append(panel_data)

                    yield {
                        "type": "panel_complete",
                        "panel": panel_data
                    }

                except Exception as e:
                    error_msg = f"패널 {panel_number} 이미지 생성 실패: {str(e)}"
                    yield {
                        "type": "error",
                        "error": error_msg
                    }
                    # 에러 발생 시 중단하지 않고 계속 진행 (디버깅용)
                    print(f"ERROR: {error_msg}")
                    continue

            # Step 3: 최종 결과 반환
            yield {
                "type": "complete",
                "result": {
                    "title": scenario.get("title", "4컷 만화"),
                    "panels": comic_panels
                }
            }

        except json.JSONDecodeError as e:
            error_msg = f"시나리오 분석 결과 파싱 실패: {str(e)}\n원본 결과: {analysis_result[:500] if len(analysis_result) > 500 else analysis_result}"
            print(f"JSON_ERROR: {error_msg}")
            yield {
                "type": "error",
                "error": error_msg
            }
        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            error_msg = f"만화 생성 중 오류 발생: {str(e)}\n상세:\n{error_detail}"
            print(f"GENERAL_ERROR: {error_msg}")
            yield {
                "type": "error",
                "error": error_msg
            }


# 전역 인스턴스
generator = None


@app.entrypoint
async def comic_generator(payload):
    """AgentCore Runtime 엔트리포인트"""
    global generator

    if generator is None:
        generator = ComicGenerator()

    script = payload.get("script", "")

    if not script:
        yield {
            "type": "error",
            "error": "스크립트가 제공되지 않았습니다"
        }
        return

    async for event in generator.generate_comic_async(script):
        yield event


if __name__ == "__main__":
    app.run()
