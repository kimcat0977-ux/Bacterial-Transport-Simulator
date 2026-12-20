# Bacterial Molecular Transport Simulator

세균의 세포 외피 구조에 따른 물질·운반체의 전달 가능성을 정성적으로 탐구하고, 문헌에서 보고된 실험값을 별도 화면에서 비교하는 Streamlit 교육용 앱입니다.

## 실행 방법

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## 구성

- `app.py`: Streamlit 사용자 인터페이스, 경로도, 비교표, 문헌 데이터 시각화
- `engine.py`: 정성적 장벽 분석 로직
- `data/literature_measurements.csv`: 논문에서 보고된 실험 측정값
- `data/carrier_reference.csv`: 특정 연구의 LNP 물성 정보
- `data/references.csv`: 참고문헌 및 적용 범위 메모

## 과학적 해석 시 주의

1. 모델 출력은 정성적 해석이며 전달 확률·투과율 예측값이 아닙니다.
2. 외막 통과, 세포질막 통과, 세포질 내 기능적 전달은 구분해야 합니다.
3. Moreira et al. (2022)의 stained-cell fraction은 형광 표지 세포 비율이며 세포질 내 핵산 전달 또는 유전자 발현을 직접 뜻하지 않습니다.
4. LNP 관련 선행 연구의 데이터는 플라스미드 DNA 및 특정 보조 전처리 조건을 사용했으므로 일반적인 mRNA 전달로 확대 해석하지 않습니다.
5. 포유류 세포의 엔도사이토시스·엔도솜 탈출 경로를 세균의 기본 전달 경로로 가정하지 않습니다.

## 다음 개선 후보

- 논문별 실험 조건·반복수·오차 범위 원문 검증 및 데이터 출처별 메타데이터 보강
- 종·균주별 외피 차이를 더 세분화
- 실험값과 모델 결과를 같은 그래프에 무리하게 합치지 않고, 근거 수준을 표시하는 비교 기능
- 단위·범위 검증 및 사용자 정의 물질/운반체 속성 저장 기능
