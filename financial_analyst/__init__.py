"""
__init__.py
4컷 만화 생성기 패키지 초기화

AI 4컷 만화 생성기
스크립트(시나리오)를 입력하면 AI가 분석하여 4컷 만화를 자동으로 생성하는
시스템입니다. AWS Bedrock의 Claude와 Stable Diffusion을 활용합니다.
"""

from .comic_generator import ComicGenerator

__version__ = "2.0.0"
__author__ = "Comic Generator Team"
__description__ = "AI-powered 4-panel comic generator using scenario analysis and image generation"

__all__ = ['ComicGenerator']
