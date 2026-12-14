# 청해진 IT Project — 부산외대에서 만나는 하루

부산외대 유학생 안내용 정적 웹사이트. 한국어·日本語·English 3개 언어. 빌드 도구·패키지 없음.

## 먼저 읽을 것
- 협업 규칙·역할·파일 소유: `.ai/journey-collaboration.md` (이 프로젝트의 기준 문서)
- Claude 역할 정의: `.claude/agents/` (`journey-motion`, `journey-source-review`, `journey-challenger` — 모두 읽기 전용)
- Codex 역할 정의: `.codex/agents/`

## 파일 구조
| 파일 | 내용 |
|---|---|
| `index.html` | 메인. 비행 → 출국 준비(서류철) → 도서관(3D 책장) 흐름 |
| `interviews.html` | 유학생 인터뷰 페이지 |
| `app.js` | UI 문구(ko/ja/en), 언어 전환, 영상·인터뷰·안내 렌더링 |
| `content.js` | `siteContent` 데이터: 안내 항목(`guide`), 인터뷰(`interviews`) |
| `style.css`, `assets/journey-paper.css` | 스타일 |
| `assets/journey-flight.js`, `assets/journey-library.js` | 비행 장면, three.js 3D 도서관 (`assets/three-r160.min.js`) |
| `assets/` | 영상·이미지·폰트·라이선스 파일 |
| `웹사이트_단일파일.html` | 모든 자산을 넣은 배포용 단일 HTML(약 17MB). 생성 스크립트는 저장소에 없음. 직접 편집하지 말 것 |

## 실행
정적 서버로 연다. Claude 앱에서는 미리보기 `site` 설정(`.claude/launch.json`)을 사용한다.

```powershell
python -m http.server 8765
```

## 작업 규칙
- 2026-12-11부터 이 프로젝트는 Claude만 작업한다(사용자 결정). 모든 파일의 쓰기 담당은 Claude이며, 하위 에이전트를 병렬로 쓸 때는 파일을 나눠 같은 파일을 동시에 수정하지 않는다. Codex 역할 정의(`.codex/agents/`)와 협업 문서의 Codex 소유 표기는 과거 기록으로만 본다.
- 3개 언어를 항상 함께 수정한다. 한 언어만 바꾸지 않는다.
- 비자·시간제취업·장학금·주거는 단정하지 않고 공식 문의 링크로 연결한다. 원문에서 확인 안 된 지원 언어·운영시간은 쓰지 않는다.
- 개인정보: `content.js`의 인터뷰, `이력서_제출용.docx`, `_workspace/`는 작업에 필요할 때만 읽고 외부로 보내지 않는다.
- UI 수정 후 확인: 360px 모바일·PC, 3개 언어, 키보드, 모션 감소(`prefers-reduced-motion`), WebGL 없음 대체 경로, 영상 재생, 원문 링크.
- UI는 `impeccable` 우선, 기내·착륙·책 모션은 `motionsites-web-builder`·`frontend-design`으로 검토.
- 배포·게시·외부 전송은 사용자 요청 범위에서만.
