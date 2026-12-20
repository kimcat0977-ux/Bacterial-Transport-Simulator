from pathlib import Path
import sys
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from engine import BACTERIA, CARGO, CARRIERS, simulate

st.set_page_config(page_title="Bacterial Molecular Transport Simulator", page_icon="🧬", layout="wide")

st.title("🧬 Bacterial Molecular Transport Simulator")
st.caption("세균 세포 외피 구조에 따른 물질·운반체의 전달 가능성을 탐구하는 정성적 교육용 시뮬레이터")
st.info("모델의 정성적 해석과 논문에서 측정된 실험값을 분리해 제공합니다. 모델 결과는 실제 투과율이나 전달 성공 확률이 아닙니다.")

lit = pd.read_csv(ROOT / "data" / "literature_measurements.csv")
carrier_data = pd.read_csv(ROOT / "data" / "carrier_reference.csv")
refs = pd.read_csv(ROOT / "data" / "references.csv")

sim_tab, compare_tab, evidence_tab, about_tab = st.tabs(["① 경로 시뮬레이션", "② 조합 비교", "③ 문헌 실험 데이터", "④ 모델·참고문헌"])

with sim_tab:
    st.subheader("물질·운반체·세균 조건 설정")
    c1, c2, c3 = st.columns(3)
    with c1:
        organism = st.selectbox("세균", list(BACTERIA.keys()))
        st.caption("그람 " + ("음성균" if BACTERIA[organism]["gram"] == "negative" else "양성균"))
    with c2:
        cargo = st.selectbox("전달 물질", list(CARGO.keys()))
        carrier = st.selectbox("운반체", list(CARRIERS.keys()))
    with c3:
        size_nm = st.number_input("물질 또는 운반체의 대표 크기 (nm)", min_value=0.1, max_value=10000.0, value=1.0 if cargo == "소분자" else 100.0, step=1.0)
        charge = st.selectbox("순전하 특성", ["음전하", "중성", "양전하"])
        hydrophilicity = st.selectbox("친수성/소수성", ["친수성", "중간", "소수성"])

    result = simulate(organism, cargo, carrier, size_nm, charge, hydrophilicity)
    st.subheader("세포 외피 통과 경로")
    if BACTERIA[organism]["gram"] == "negative":
        graph = '''digraph G {rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#EAF2FF", color="#5577AA", fontname="Arial"]; edge [color="#667788", penwidth=1.5]; A [label="세포 외부"]; B [label="외막\nLPS·포린"]; C [label="주변세포질\n얇은 PG층"]; D [label="세포질막"]; E [label="세포질\n기능적 전달은 별도 검증"]; A->B->C->D->E;}'''
    else:
        graph = '''digraph G {rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#F2ECFF", color="#8065A8", fontname="Arial"]; edge [color="#667788", penwidth=1.5]; A [label="세포 외부"]; B [label="두꺼운\n펩티도글리칸층"]; C [label="세포질막"]; D [label="세포질\n기능적 전달은 별도 검증"]; A->B->C->D;}'''
    st.graphviz_chart(graph, use_container_width=True)

    st.subheader("장벽별 분석")
    for i, stage in enumerate(result.stages, start=1):
        with st.expander(f"{i}. {stage['layer']} — {stage['status']}", expanded=True):
            st.write(stage["detail"])
    left, right = st.columns(2)
    with left:
        st.markdown("**해석 메모**")
        for item in result.interpretation:
            st.write("• " + item)
    with right:
        st.markdown("**모델의 한계**")
        for item in result.limitations:
            st.write("• " + item)
    st.download_button("현재 분석 결과 CSV 다운로드", pd.DataFrame(result.stages).to_csv(index=False).encode("utf-8-sig"), file_name="transport_pathway_result.csv", mime="text/csv")

with compare_tab:
    st.subheader("동일한 물질 조건에서 세균별 경로 비교")
    a, b = st.columns(2)
    with a:
        cmp_cargo = st.selectbox("비교할 물질", list(CARGO.keys()), key="cmp_cargo")
        cmp_carrier = st.selectbox("비교할 운반체", list(CARRIERS.keys()), key="cmp_carrier")
    with b:
        cmp_size = st.number_input("대표 크기 (nm)", min_value=0.1, max_value=10000.0, value=100.0, key="cmp_size")
        cmp_charge = st.selectbox("순전하", ["음전하", "중성", "양전하"], key="cmp_charge")
        cmp_hydro = st.selectbox("친수성/소수성", ["친수성", "중간", "소수성"], key="cmp_hydro")
    rows = []
    for org in BACTERIA:
        r = simulate(org, cmp_cargo, cmp_carrier, cmp_size, cmp_charge, cmp_hydro)
        rows.append({"세균": org, "그람 유형": "음성" if BACTERIA[org]["gram"] == "negative" else "양성", "첫 주요 장벽": r.stages[1]["layer"], "첫 장벽 해석": r.stages[1]["status"], "세포질막 해석": r.stages[-1]["status"]})
    comparison = pd.DataFrame(rows)
    st.dataframe(comparison, use_container_width=True, hide_index=True)
    st.caption("비교표의 상태 표시는 정성적 해석 범주이며, 수치화된 투과율이나 확률이 아닙니다.")
    st.download_button("세균별 비교표 CSV 다운로드", comparison.to_csv(index=False).encode("utf-8-sig"), file_name="organism_comparison.csv", mime="text/csv")

with evidence_tab:
    st.subheader("논문에서 보고된 실험값")
    st.warning("Moreira et al.의 stained-cell fraction은 형광 표지 조건에서 관찰된 세포 비율입니다. 세포질 내 핵산 전달률이나 유전자 발현률로 해석하면 안 됩니다.")
    measure = st.selectbox("측정 항목", sorted(lit["measurement"].unique()))
    data = lit[lit["measurement"] == measure].copy()
    if measure == "liposome-associated stained-cell fraction":
        data["표시 이름"] = data["organism"].astype(str) + " · " + data["condition"].astype(str)
        fig = px.bar(data, x="표시 이름", y="value", color="gram_group", text="value", labels={"value": "관찰값 (%)", "표시 이름": "세균·조건", "gram_group": "그람 유형"}, title="리포좀 관련 형광 표지 세포 비율")
        fig.update_yaxes(range=[0, 105])
    else:
        fig = px.bar(data, x="organism", y="value", color="gram_group", text="value", labels={"value": "보고된 생존율 감소율 (%)", "organism": "세균", "gram_group": "그람 유형"}, title="특정 조건에서 보고된 세포 생존율 감소율")
        fig.update_yaxes(range=[0, 105])
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(data[["study", "year", "organism", "condition", "value", "unit", "interpretation", "not_equivalent_to", "source_url"]], use_container_width=True, hide_index=True)
    st.caption("각 값은 논문에 기재된 특정 실험 조건의 결과다. 서로 다른 조건을 일반적인 세균 투과성의 순위로 해석하지 않는다.")

    st.markdown("**문헌에 보고된 LNP 물성 데이터**")
    st.dataframe(carrier_data, use_container_width=True, hide_index=True)
    st.caption("해당 연구는 플라스미드 DNA와 특정 보조 전처리 조건을 사용했다. 이를 일반적인 mRNA-LNP 전달 성공으로 확대 해석하지 않는다.")

with about_tab:
    st.subheader("모델 설계 원칙")
    st.markdown("""
- **세포 외피 구조:** 그람 음성균은 외막–주변세포질 공간(펩티도글리칸 포함)–세포질막 순서로, 그람 양성균은 두꺼운 펩티도글리칸층–세포질막 순서로 표현한다.
- **장벽 구분:** 외막 통과, 세포질막 통과, 세포질 내 기능적 전달을 같은 사건으로 취급하지 않는다.
- **물질 특성:** 크기뿐 아니라 전하, 친수성/소수성, 분자 구조 및 균종 차이를 고려한다.
- **운반체:** 리포좀과 LNP는 물질과 별도 변수로 다룬다. 포유류 세포의 엔도사이토시스 경로를 세균에 그대로 적용하지 않는다.
- **정량 데이터:** 논문에서 실제 측정한 값만 실험값으로 표시한다. 정성적 모델 판단에 임의의 성공 확률을 부여하지 않는다.
""")
    st.subheader("참고문헌")
    for _, row in refs.iterrows():
        st.markdown(f"**{row['ref_id']} — {row['reference']}**  ")
        st.write(f"{row['scope_note']} · {row['doi_or_url']}")
    st.subheader("데이터 파일")
    st.write("`data/` 폴더에는 문헌 실험값, 운반체 물성, 참고문헌 CSV가 포함되어 있어 직접 수정·확장할 수 있습니다.")

st.divider()
st.caption("교육·탐구용 시뮬레이터 | 실제 실험 설계나 임상적 전달 성능을 보증하지 않습니다.")
