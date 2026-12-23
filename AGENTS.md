# Repository Guidelines

## 홈페이지와 언어

MiroLab은 GitHub Pages에서 운영하는 정적 홈페이지다. **기본 표시 언어는 영어**다. 방문자의 브라우저 언어와 관계없이 루트 주소에서 영어 페이지를 제공하고, 상단에서 English · 한국어 · 日本語를 직접 선택할 수 있게 한다.

| 표시 언어 | 홈페이지 원본 | 공개 경로 | mcctl 버튼 목적지 |
|---|---|---|---|
| English (기본) | `index.html` | `/` | `/mcctl/` |
| 한국어 | `ko/index.html` | `/ko/` | `/mcctl/ko/` |
| 日本語 | `ja/index.html` | `/ja/` | `/mcctl/ja/` |

방문자에게 보이는 콘텐츠는 영어·한국어·일본어로 함께 작성한다. 제목, 설명, 버튼, 페이지 메타데이터와 접근성 레이블까지 각 언어에 맞게 번역한다. 각 페이지에 올바른 `html lang`을 지정하고 언어 선택 링크에 `hreflang`과 현재 페이지의 `aria-current="page"`를 표시한다. 기존 `/en/` 링크는 영어 루트로 연결한다.

## 디자인과 프로젝트 구조

사이트 디자인은 [DESIGN.md](DESIGN.md)를 기준으로 한다. 세 언어 홈페이지의 홈 링크와 제품 사이트의 MiroLab 메뉴에는 투명한 다크용 Open Path 가로형 로고를 사용한다. 로고 높이는 해당 위치 글꼴의 `1em`으로 맞춘다.

홈은 Minecraft Server Manager, Tesla BLE KMP, Codex Discussion MCP와 테슬라 앱 Roadmo를 소개한다. 네 프로젝트는 같은 언어의 내부 상세 페이지로 연결한다. Tesla BLE KMP는 고정된 서브모듈 `_sources/tesla-ble-kmp`의 `documents/html`에서 세 언어 매뉴얼을 생성한다. `scripts/tesla_manual.py`에서 장 경로와 목차를, `tesla-ble-kmp/`에서 소개 문구를 관리한다. AI 에이전트에는 원본의 `documents/md`를 안내한다. Roadmo 본문은 `roadmo/`, 이미지는 `assets/roadmo/`에 둔다. Codex Discussion MCP 본문은 `codex-discussion-mcp/`에 두고 원본 저장소의 README와 `docs/skills.md`를 기준으로 설치 및 토론 예시를 갱신한다. 원격 Codex CLI 접속은 `docs/remote-app-server.md`를 기준으로 안내한다.

Roadmo의 App Store 지원 주소는 `/roadmo/support/`, 개인정보처리방침은 `/roadmo/privacy/`이다. 각 주소 뒤에 `ko/`와 `ja/`를 붙여 번역본을 제공한다. 앱 저장소의 `docs/support.md`와 `docs/privacy-policy.md`를 참고해 세 언어를 함께 갱신한다. 두 페이지는 짧게 작성하며, 공개 문의처에는 개인 이름 없이 `mirolab.dev@gmail.com`만 표시한다.

`docker-minecraft-server/`는 "docker minecraft server" 검색에 답하는 세 언어 가이드다. Compose 예시는 세 언어에서 같게 유지하고, itzg 이미지와 mcctl 문서에 맞춰 고칠 때 본문의 `<time>` 날짜와 루트 `llms.txt`를 함께 갱신한다.

헤더·주 메뉴·푸터는 `templates/site-header.html`, `templates/site-footer.html`과 `scripts/site_layout.py`에서 관리한다. `assets/layout.css`는 공통 스타일, `assets/layout.js`는 메뉴의 키보드 및 닫기 동작을 담당한다. 새 페이지는 언어별 본문을 추가하고 빌더의 `LOCAL_SECTIONS`에 등록해 레이아웃·언어 링크·사이트맵을 함께 생성한다. HTML과 CSS는 공백 두 칸, Python은 네 칸으로 들여쓴다.

mcctl 콘텐츠는 원본 저장소의 `website/`에서 수정한다. `_sources/minecraft-server-manager`는 Git 서브모듈이다. `scripts/build_site.py`가 원본 빌더를 사용해 세 언어의 정적 HTML을 `_site/mcctl/`에 생성한다. [mcctl 원본](https://github.com/smallmiro/minecraft-server-manager/tree/main/website)

원본의 독립 빌드는 `assets/mcctl-layout.json`에서 공통 레이아웃을 가져온다. 오프라인 복사본을 갱신하려면 빌드 결과의 같은 파일을 원본의 `website/mirolab-layout.json`에 복사한다. mcctl 메뉴와 출처는 원본에서 번역한 내용을 공통 헤더와 푸터 안에 배치한다. [mcctl 작업용 메타프롬프트](docs/mcctl-website-metaprompt.md)

## 검색과 사이트맵

두 배포의 검색용 대표 주소는 `https://www.mirolab.dev/`이다. 빌더가 언어별 HTML 제목과 설명을 공유 미리보기 및 JSON-LD에 반영한다. 페이지 본문에는 확인 가능한 프로젝트 설명을 쓰고, 프로젝트가 바뀌면 AI 검색용 `llms.txt`의 소개와 출처 링크도 갱신한다.

루트 `sitemap.xml`은 홈페이지의 `homepage-sitemap.xml`과 mcctl의 `mcctl/sitemap.xml`을 연결한다. 홈페이지 언어 경로를 바꾸면 빌더의 `HOME_PATHS`도 갱신한다. mcctl 페이지를 추가할 때는 원본 저장소의 `website/sitemap.xml`을 수정한다. 루트 `robots.txt`는 대표 도메인의 사이트맵을 안내한다.

Search Console의 `mirolab.dev` 도메인 속성에는 `https://www.mirolab.dev/sitemap.xml`을 제출한다. 홈페이지 사이트맵의 `lastmod`는 해당 언어 본문 파일의 마지막 커밋 날짜를 사용한다. Roadmo의 `roadmo/llms.txt`와 Codex Discussion MCP의 `codex-discussion-mcp/llms.txt`는 빌드 시 실제 제목·설명·소제목에서 생성한다. 소제목을 바꿀 때 기존 링크의 `id`를 유지한다.

Tesla BLE KMP의 세 언어 페이지는 `homepage-sitemap.xml`에 포함한다. 여러 원본을 조합하므로 각 페이지의 실제 변경일을 확인할 수 있을 때만 `lastmod`를 제공한다. 기술 문서의 구조화 데이터에는 KMP 또는 Go SDK 중 해당 장의 주제와 고정 커밋의 원본을 표시한다. `tesla-ble-kmp/llms.txt`는 최신 영문 Markdown 색인과 게시된 버전의 장별 참고 자료를 함께 안내한다.

GTM 컨테이너 `GTM-WCM6VPFN`이 사이트 GA4의 기본 `page_view`를 전송한다. 언어별 콘텐츠 조회는 이벤트 이름을 `view_site_content`로 필터링한 이벤트 수로 집계한다. 각 본문에서 사이트 스트림 `G-9045B2G62B`에 한 번 전송하며, `content_group`과 이벤트 범위 맞춤 측정기준 `Site language`(`site_language`)로 나눌 수 있다. 프로젝트 카드 클릭은 `select_content`에 `content_id`, `content_group`, `site_language`를 함께 보낸다. mcctl은 원본의 별도 측정 스트림도 유지한다.

## 로컬 개발과 검증

저장소 루트에서 다음 명령을 실행한다.

```sh
git submodule update --init
python3 -B -m unittest discover -s tests -v
python3 -B scripts/build_site.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

로컬 미리보기와 배포 후의 모든 UI 확인 및 브라우저 테스트에는 Ego 브라우저(`ego-browser`)를 사용한다. 시작할 때 `ego-browser skill`에서 현재 버전의 사용법을 확인한다.

Ego 브라우저에서 `http://127.0.0.1:8000/`을 열어 영어 기본 화면을 확인한다. 모바일과 데스크톱 화면 크기에서 언어를 바꾸고, 각 프로젝트 버튼이 같은 언어의 상세 페이지로 이어지는지 확인한다.

## 브랜치와 배포

이 저장소는 PR 생성이 잠겨 있으므로 기능 변경은 `develop`에 직접 통합한다. 커밋 제목은 짧은 명령형으로 작성한다. 배포 요청을 받으면 로컬 테스트와 **Check homepage**가 통과한 `develop` 커밋을 최신 `main`에 `git merge --no-ff <검증한 커밋 SHA>`로 직접 병합한다. 병합본을 검증하고 일반 푸시하면 **Publish MiroLab Pages**가 배포한다. 결과 보고에는 병합 SHA, 테스트 결과, 배포 링크를 남긴다.

운영 도메인 `www.mirolab.dev`는 `smallmiro/www`에서, `smallmiro.github.io` 루트는 `smallmiro/smallmiro.github.io`에서 배포한다. 공통 홈페이지 변경은 두 저장소에 같은 릴리스를 반영한다. 운영 빌드는 mcctl 원본의 `main`을 사용하며 매시간 17분에도 변경을 확인한다. 배포 후 두 주소의 `mcctl/source.json`에서 적용된 커밋을 확인한다. [배포 스킬](.agents/skills/deploy-pages/SKILL.md)
