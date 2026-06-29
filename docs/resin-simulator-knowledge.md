# Resin Simulator Knowledge Guide

이 문서는 레진 공정/Graco EVR/발포레진 도포 시뮬레이터를 만들 때 따라야 할 기준을 정리한 문서다. Codex가 프로젝트를 수정할 때 우선 기준으로 읽도록 작성한다.

Last updated: 2026-06-29

---

## 1. 최종 목표

목표는 단순한 계산기나 예쁜 3D 그림이 아니다.

**목표는 레진 물성 DB + Graco EVR 기반 3D 디지털 트윈 + 레진/유체기계 계산 엔진 + 발포 충전/오버플로우 시뮬레이션이 결합된 공정 검증 도구**다.

사용자는 다음 수준을 기대한다.

- 실제 설비처럼 보이는 3D 구조물
- 사진 구도 기반의 장비 배치
- 불필요한 파라미터를 줄인 실무형 입력부
- 물성 DB 저장/불러오기
- 발포레진/방열레진 물성 반영
- 유량, 압력, 체류시간, 혼합, 퍼지, 충전율, 오버플로우 판정
- Codex가 지속적으로 수정/실행/디버깅 가능한 Python 프로젝트 구조

---

## 2. 사용자가 만족한 3D 감각

사용자가 만족한 기준은 `Graco EVR 2nd Photo Layout - Resin Digital Twin v4 fixed` 방향이다.

### 반드시 유지할 감각

- Graco EVR 공식 페이지의 **2번째 사진 구도** 반영
- 중앙 전면: 회색/스테인리스 EVR 본체
- 전면: GRACO/EVR 라벨, E-stop 또는 전원 차단부
- 상부: 검은 포스트 위 ADM/HMI 패널
- 좌측 전방: 수평형 Z-pump/계량펌프, 매니폴드, 피팅, 밸브, 압력계
- 좌측 후방: 공급 탱크/day tank/skid frame
- 우측: 흰색 산업용 로봇 암, 디스펜스 헤드, 제품 지그
- 상부/후방: 호스 루프와 케이블 라우팅
- 배경: 파란 공장 커튼/벽, 실제 공장 느낌
- 바닥: grid/tile seam, 반사 느낌, 서비스 라인
- 조명: 구조물이 잘 보이는 카메라, 그림자, overhead light 느낌

### 피해야 할 것

- 자체 Canvas pseudo-3D
- 2.5D 등각 도식
- 큰 박스 몇 개와 선 몇 개로 구성한 장난감 같은 설비
- 호스를 단순 색 선으로 표현
- 구조물 옆에 과도한 설명 라벨 표시
- 3D 렌더링 바로 근처에 장황한 설명 문구 배치

---

## 3. 업로드한 3개 고품질 HTML 시뮬레이터에서 학습한 기준

### 3.1 각형 Cell Unit Layout / Digital Twin

핵심은 라인 검증용 디지털 트윈이다.

- Three.js 기반 단일 HTML
- 반투명 dark/blur 패널
- 우측 Input 제어부
- 좌측 Output 분석부
- Tact/LOB/PPM/병목 분석
- PLC / 검사PC / 도면 탭
- NG 팝업
- viewbar
- slider / monitor row
- 실제 공정 검증툴처럼 보이는 UI 밀도

### 3.2 CTP 46 Cell Welding / Center Fixed SCARA

핵심은 장비 부품 밀도와 움직임 품질이다.

- Control panel, Summary, Inspect, Motion monitor, Zoom panel
- ISO / FRONT / TOP / SIDE view
- Start / Reset / Playback / Timeline
- 로봇, 스캐너 속도, 가감속, 저크, 정착시간
- Force / Weld / OCT / GAP / Collision / Servo load 모니터
- 레일, 가이드, 스크류, 케이블체인, 캐리지, 갠트리, 스캐너, 용접 플래시 등 고밀도 mesh
- ease / lerp / state machine 기반 부드러운 애니메이션

### 3.3 3D 배터리 제조 공정 풀 시뮬레이션 / A* 라우팅

핵심은 공장/라인 물류 최적화 도구다.

- 상단 통합 제어 패널
- 공정 단계 오버레이
- 배치 편집
- 포트 편집
- 좌표 선택
- 동선 구성
- 동선 표시 ON/OFF
- 설정 저장 / 내보내기 / 불러오기
- AMR 대수/속도 입력
- A* 라우팅
- Custom path
- Monitoring mode
- TMHC / ETR / 평균 리드타임 / 누적 생산량
- 사이클타임 / AMR 병목률 / 공정별 가동률 차트

---

## 4. 발포레진 도포 시뮬레이터에서 학습한 기준

사용자가 추가로 업로드한 `발포레진 도포 시뮬레이터 · LG Energy Solution` 기준도 반영해야 한다.

이 파일은 Graco EVR 장비 외형 중심이 아니라 **발포레진 도포 물리 / 체적 충전 / 오버플로우 방지 / 패스 최적화**가 핵심이다.

### 필수 기능

- 원통형 셀 배열이 들어간 트레이
- 셀 직경, 피치, 높이 기준 layout 구성
- 트레이 내부 빈 공간 체적 계산
- 레진 체적 L 단위 표시
- 공간 충전율 % 표시
- 최고 수위 mm 표시
- 오버플로우 발생 시 경고
- 2D 퍼짐성 실시간 맵
- 3D heightmap 기반 레진 표면
- 지그재그 / 외곽 순환 / 중앙 집중 path
- 패스 직접 그리기
- 오버플로우 방지 패스 최적화
- 트레이 반투명
- 레진 비우기
- 도포 시작/정지

### 물성 반영

- 점도 → 퍼짐성 변화
- 비중 → 발포 팽창비 변화
- 유량 → 단위시간 도포 체적 변화
- 로봇 속도 → 같은 유량에서 도포 두께 변화
- 발포 팽창 후 체적 기준 충전율 계산

---

## 5. 파라미터 설계 원칙

사용자는 파라미터가 너무 많은 것을 싫어한다.

### 메인 화면에 남길 핵심 파라미터

레진/유체기계 관점에서 메인 화면에는 아래만 둔다.

1. Material 선택
2. Flow Q [cc/s]
3. Slot width [mm]
4. Slot gap [mm]
5. Robot speed [mm/s]
6. Purge interval [min]

### Material DB에서 가져올 값

사용자가 매번 슬라이더로 조작하지 않고, 물성 DB에서 불러와야 한다.

- Resin type: 발포레진 / 방열레진 / Potting / Adhesive
- Chemistry
- A:B ratio
- Viscosity @25℃
- Density
- Pot life / working time
- Cure time
- Thermal conductivity
- Expansion ratio
- Rise time
- Gel time
- Hardness
- Thixotropic index
- Filler wt%
- Specific heat
- Dielectric strength
- Source / TDS
- Notes

### Advanced constants로 숨길 값

평상시에는 숨기고 고급 설정에서만 노출한다.

- Pipe length
- Pipe inner diameter
- Static mixer volume
- Nozzle land length
- Pump pressure limit
- EVR maximum flow capacity
- Material temperature correction constants
- Discharge coefficient
- Safety factors

---

## 6. 레진 물성 DB 기능

필수 DB 기능:

- 물성 직접 입력
- 저장
- 불러오기
- 수정
- 삭제
- JSON export/import
- SQLite 기반 저장
- 기본 seed material 제공

### 기본 프리셋 방향

#### 발포레진

사용자가 이전에 준 발포 실리콘 레진 조건을 seed로 둔다.

- 점도 예시: 200 Pa·s
- Pot life 예시: 22 min
- 발포 완료 예시: 5 min
- 발포배율 예시: 2.5x
- Purge 예시: 5 min

#### 방열레진

공개 TDS 예시값을 seed로 둔다.

- 점도
- 밀도
- 열전도율
- pot life / working time
- thixotropic index
- filler wt%
- Shore hardness
- dielectric strength

사내 TDS가 들어오면 공개 예시값보다 사내 TDS 값을 우선 적용한다.

---

## 7. 계산 엔진에 필요한 모델

### 7.1 EVR / 유체기계 계산

반드시 포함할 계산:

- 유량 Q
- 점도 μ
- 배관 압손
- 슬롯 노즐 압손
- 총 압력 추정
- 펌프 한계압 대비 risk
- 노즐 내부 체류시간
- static mixer 체류시간
- purge interval 대비 pot life risk
- ratio error proxy
- mixing quality proxy
- EVR capacity usage

### 7.2 발포 충전 계산

반드시 포함할 계산:

- tray void volume
- raw dispensed volume
- expanded volume = raw volume × expansion ratio
- fill ratio
- max resin height
- overflow risk
- path별 heightmap 분포
- viscosity 기반 spreading coefficient

### 7.3 방열레진 계산

방열레진은 발포보다 다음 값이 중요하다.

- thermal conductivity
- viscosity / thixotropy
- filler content
- pressure demand
- bead shape stability
- dispenseability
- wetting / gap fill proxy

---

## 8. Python 프로젝트 구조 기준

현재 방향은 Python 중심이다.

권장 구조:

```text
resin_simulator_py/
 ├─ app.py                         # Streamlit UI
 ├─ cli_demo.py                    # terminal demo
 ├─ requirements.txt
 ├─ README.md
 ├─ resin_simulator/
 │   ├─ material_db.py             # SQLite material DB
 │   ├─ resin_models.py            # EVR/fluid calculations
 │   ├─ process_model.py           # foam filling/heightmap
 │   ├─ path_optimizer.py          # dispense path optimization
 │   └─ visualization.py           # 2D/3D visualization
 └─ assets/
     └─ graco_evr_3d.html          # Three.js digital twin embed
```

### Streamlit 탭 구조

불필요한 탭을 줄인다.

1. 3D Digital Twin
2. Resin / Fluid Machine
3. Material DB

3D Digital Twin 탭에는 3D 화면을 크게 보여주고, 바로 옆에 장황한 설명글을 넣지 않는다.

---

## 9. UI/UX 원칙

### 3D 화면

- 3D가 가장 크게 보여야 한다.
- 3D 주변 설명 텍스트는 제거하거나 최소화한다.
- view 버튼은 유지한다.
- 구조물이 안 보이면 실패다.
- 폰 미리보기용 정적 캡처도 제공할 수 있어야 한다.

### 입력부

- 실무자가 당장 만질 값만 표시한다.
- 너무 많은 슬라이더를 노출하지 않는다.
- 물성은 material DB에서 선택한다.
- 계산 결과는 압력/체류시간/risk 중심으로 요약한다.

### 경고/NG

- 압력 초과
- dead-zone risk
- purge overdue
- pot life risk
- ratio error
- overflow
- low fill ratio

---

## 10. Codex 작업 지침

Codex가 이 프로젝트를 수정할 때는 아래를 우선한다.

1. 사용자가 만족한 v4 Graco EVR 2번째 사진 구도 유지
2. 3D 주변 설명 라벨 제거
3. 파라미터 최소화
4. Material DB 중심으로 물성 관리
5. 발포 충전/오버플로우 모델 유지
6. Python 계산 엔진과 Three.js 3D UI를 분리하되 Streamlit에서 함께 보여주기
7. 실행 오류가 생기면 BAT, Streamlit, Python version, package install 로그를 우선 확인
8. Windows 사용자를 위해 ASCII-only BAT 파일을 사용
9. ZIP 내부 실행 방지 안내 포함
10. Streamlit onboarding email prompt가 뜨지 않도록 config 포함

---

## 11. 피드백 히스토리에서 반드시 기억할 점

사용자의 주요 피드백:

- "일반 상식을 벗어났다" → 실제 설비 사진과 비율을 따라야 함
- "3D 그림이 맞아? 엉망인데" → pseudo-3D/2.5D 금지
- "배경도 좋고 바닥 처리도 좋아. 만족해" → v4 fixed 방향 유지
- "파라미터가 너무 많아" → 핵심값만 남기기
- "3D 렌더링 바로 근처 설명글은 필요 없어" → 3D 주변 설명 제거
- "폰으로 볼 수 있게 미리보기" → 정적 preview 이미지 생성 기능 고려
- "Python으로 코딩하자" → Python 프로젝트 구조 우선

---

## 12. 최종 방향 한 문장

**Graco EVR 2번째 사진 구도 기반의 실제 설비형 3D 디지털 트윈 위에, 레진 물성 DB와 유체기계/발포충전 계산 엔진을 붙인, 파라미터가 적고 실무 검증에 바로 쓸 수 있어 보이는 Python + Three.js 시뮬레이터를 만든다.**
