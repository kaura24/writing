# writing

사람이 직접 쓰고 AI에게 질문과 편집을 맡기는 한국어 글쓰기 스킬이다. Felix Rieseberg의 [The slop machine is a great editor](https://felixrieseberg.com/the-slop-machine-is-a-great-editor/)에 제시된 절차를 따라갈 수 있게 만들었다.

## 사람이 바로 시작하기

1. [진행 가이드](skills/writing/references/guide.md)를 열고 1단계 요청문과 자신의 메모를 AI 대화창에 붙인다.
2. [워크북](skills/writing/assets/workbook.md)을 개인 작업 공간에 복사해 본인의 결정과 원고를 적는다.
3. 생각 정리, 구조 선택, 직접 초안 쓰기, 새 대화의 독립 편집, 수정, 최종 선택 순서로 진행한다. 이미 직접 쓴 초안이 있으면 가이드의 4단계부터 시작할 수 있다.

AI는 본문을 대신 완성하지 않는다. 질문을 하고, 구조를 비교하고, 사람이 쓴 글에서 이해가 끊기는 곳을 짚는다. 원고를 고르고 고치는 책임은 사람에게 남는다. 자세한 역할 경계는 [SKILL.md](skills/writing/SKILL.md)에 있다.

## 에이전트에 설치하기

`skills/writing/`이 설치할 스킬 폴더다. `SKILL.md`와 하위 폴더를 함께 설치한다. AI 도구마다 스킬을 발견하는 위치와 호출법이 다르므로 그 도구의 안내를 따른다.

Hermes에서는 활성 프로필의 `skills/writing/`에 이 폴더의 내용을 놓고 `/reload-skills`로 다시 검색할 수 있다. 이후 `/writing`으로 시작하거나 “writing 스킬로 내 생각부터 정리해줘”라고 요청한다. 다른 프로필을 덮어쓰지 않는다.

도구에 설치하지 않아도 진행 가이드의 요청문을 복사해서 사용할 수 있다.

## 먼저 볼 것

- [사람이 따라가는 가이드](skills/writing/references/guide.md)
- [빈 워크북](skills/writing/assets/workbook.md)
- [가상 진행 예시](skills/writing/references/example.md)
- [출처와 이 구현의 추가 규칙](skills/writing/references/source.md)

## 검증

NVIDIA SkillEvaluator의 정적 품질·보안 검사와 독립 검토를 거쳐 결과를 기록한다. 검사 범위, 실제 실행 결과와 미실행 항목은 [평가 기록](evaluation/RESULTS.md)에 구분한다. 정적 검사 통과를 글쓰기 능력 향상이나 NVIDIA 인증으로 표현하지 않는다.

개인 원고, 실제 사용자 세션, 인증 정보는 이 저장소에 넣지 않는다. 가상 예시는 사용법 설명이며 사용자 연구가 아니다.

## 라이선스

이 저장소에서 작성한 스킬과 양식은 [MIT](LICENSE)로 공개한다. 출처 글의 권리는 원저자에게 있다. 원저자나 NVIDIA와의 제휴 또는 보증을 뜻하지 않는다.
