"""Educational, qualitative bacterial-envelope transport model.

This module intentionally does not estimate biological delivery probabilities.
It reports evidence-informed qualitative considerations and keeps literature
measurements separate from model reasoning.
"""
from dataclasses import dataclass
from typing import Dict, List

BACTERIA = {
    "Escherichia coli (E. coli)": {"gram": "negative", "outer_membrane": True, "porins": True, "notes": "대표적인 그람 음성균 모델. 외막과 세포질막이 존재한다."},
    "Pseudomonas fluorescens": {"gram": "negative", "outer_membrane": True, "porins": True, "notes": "그람 음성균. 외막 투과성은 균종·조건에 따라 달라진다."},
    "Listeria innocua": {"gram": "positive", "outer_membrane": False, "porins": False, "notes": "그람 양성균. 두꺼운 펩티도글리칸층과 세포질막을 가진다."},
    "Staphylococcus epidermidis": {"gram": "positive", "outer_membrane": False, "porins": False, "notes": "그람 양성균. 외막은 없으며 세포질막이 주요 막 장벽이다."},
    "Lactobacillus spp. (유산균 일반 모델)": {"gram": "positive", "outer_membrane": False, "porins": False, "notes": "교육용 일반화 모델이며 실제 종·균주별 차이가 존재한다."},
}

CARGO = {
    "소분자": {"size": "small", "description": "분자량이 비교적 작은 화합물", "caveat": "친수성·전하·분자 구조에 따라 막 투과성이 크게 달라진다."},
    "단백질": {"size": "large", "description": "접힘 구조를 가진 고분자", "caveat": "일반적으로 세포막을 자유 확산으로 통과하기 어렵고 특수 전달 경로가 필요할 수 있다."},
    "핵산": {"size": "large", "description": "DNA 또는 RNA 등 음전하성 고분자", "caveat": "크기와 음전하 때문에 막을 직접 통과하기 어렵다. 운반체와 세포 상태가 중요하다."},
}

CARRIERS = {
    "없음": {"kind": "none", "description": "자유 상태의 물질", "caveat": "물질 자체의 특성에 의존한다."},
    "리포좀": {"kind": "liposome", "description": "인지질 이중층 기반 소포", "caveat": "세균 표면과의 상호작용·막 융합·세포 내 전달은 서로 다른 현상이며 조건 의존적이다."},
    "LNP": {"kind": "lnp", "description": "지질 나노입자", "caveat": "포유류 세포에서 알려진 엔도사이토시스·엔도솜 탈출 경로를 세균에 그대로 적용할 수 없다."},
}

@dataclass
class SimulationResult:
    organism: str
    cargo: str
    carrier: str
    stages: List[Dict[str, str]]
    interpretation: List[str]
    limitations: List[str]


def simulate(organism: str, cargo: str, carrier: str, size_nm: float,
             charge: str, hydrophilicity: str) -> SimulationResult:
    if organism not in BACTERIA or cargo not in CARGO or carrier not in CARRIERS:
        raise ValueError("선택 항목이 데이터베이스에 없습니다.")
    b = BACTERIA[organism]
    stages: List[Dict[str, str]] = []
    notes: List[str] = []
    limitations = [
        "이 결과는 문헌에 기반한 정성적 교육 모델이며 실제 투과율이나 성공 확률을 예측하지 않는다.",
        "외막 또는 펩티도글리칸층 통과와 세포질막 통과, 세포질 내 기능적 전달은 서로 다른 단계다.",
        "세균의 균주, 배양 상태, 농도, 시간, 온도 및 실험법에 따라 결과가 달라질 수 있다.",
    ]

    stages.append({"layer": "세포 외부", "status": "출발", "detail": f"{cargo} / {carrier} 조합이 세균 표면에 접근한다."})
    if b["outer_membrane"]:
        om_detail = "외막의 지질다당류(LPS)층과 선택적 투과 경로가 추가 장벽으로 작용한다."
        if size_nm <= 2 and cargo == "소분자":
            om_status = "조건 의존적"
            om_detail += " 작은 소분자라도 친수성·전하·구조에 따라 포린 통과 여부가 달라진다."
        else:
            om_status = "주요 장벽 후보"
            om_detail += " 큰 분자·입자성 운반체가 포린을 통해 통과한다고 가정할 수 없다."
        stages.append({"layer": "외막", "status": om_status, "detail": om_detail})
        stages.append({"layer": "주변세포질 공간", "status": "별도 구획", "detail": "외막을 통과했더라도 세포질에 도달한 것은 아니다. 얇은 펩티도글리칸층이 이 공간에 위치한다."})
    else:
        stages.append({"layer": "펩티도글리칸층", "status": "구조적 층", "detail": "두꺼운 펩티도글리칸층은 세포 형태와 기계적 안정성에 기여한다. 두께만으로 투과성을 단정할 수 없으며 다공성도 고려해야 한다."})

    # Both envelope types possess a cytoplasmic membrane; avoid implying passive entry.
    if cargo == "소분자":
        if hydrophilicity == "친수성" or charge != "중성":
            cm_status = "투과 제한 가능성"
            cm_detail = "친수성 또는 전하를 띤 물질은 지질막을 단순 확산으로 통과하기 어려울 수 있으며 수송체 등 조건을 고려해야 한다."
        else:
            cm_status = "조건 의존적"
            cm_detail = "상대적으로 소수성인 중성 소분자는 막과 상호작용할 수 있지만, 실제 이동은 분자 구조와 생리 조건에 좌우된다."
    else:
        cm_status = "주요 장벽 후보"
        cm_detail = "단백질·핵산 같은 고분자는 세포질막을 자유 확산으로 통과한다고 가정할 수 없다. 별도의 전달 기작에 대한 근거가 필요하다."
    stages.append({"layer": "세포질막", "status": cm_status, "detail": cm_detail})

    if carrier == "리포좀":
        notes.append("리포좀과 세균 표면의 결합·상호작용이 관찰되더라도, 탑재 화물의 세포질 전달을 입증하는 것은 아니다.")
    elif carrier == "LNP":
        notes.append("LNP의 입자 크기·표면 전하·조성은 상호작용에 영향을 줄 수 있지만, 세균에서의 세포질 전달은 별도 실험으로 검증해야 한다.")
        notes.append("포유류 세포의 엔도사이토시스 및 엔도솜 탈출 메커니즘을 세균의 기본 경로로 사용하지 않았다.")
    else:
        notes.append("운반체가 없으므로 물질 자체의 크기·전하·친수성 특성을 중심으로 해석했다.")

    if charge == "음전하" and cargo == "핵산":
        notes.append("핵산의 음전하성은 막의 소수성 내부와의 직접적인 상호작용을 제한하는 요인 중 하나다.")
    if size_nm > 100:
        notes.append("입자 크기가 100 nm를 넘는 설정은 일반적인 포린 통과를 전제로 해석할 수 없다.")

    return SimulationResult(organism, cargo, carrier, stages, notes, limitations)
