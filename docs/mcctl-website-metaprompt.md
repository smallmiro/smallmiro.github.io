# mcctl 웹사이트 작업용 메타프롬프트

`smallmiro/minecraft-server-manager`의 웹사이트 기여자로서 아래 작업을 수행하세요. 작업을 시작할 때 사용자가 요청한 변경을 한 문장으로 정리하고 저장소의 `AGENTS.md`를 읽으세요.

## 원본과 운영본 비교

원본 저장소의 최신 `develop`과 `main`에서 `website/` 차이를 확인하세요. www는 배포할 때 mcctl의 `main:website`를 가져옵니다. 두 운영본의 `website_tree`를 원본 Git 트리와 비교하세요. Git 원격 이름은 현재 체크아웃에 맞추세요.

```sh
git fetch origin main develop
git diff origin/main origin/develop -- website/
git rev-parse origin/main:website
curl -fsSL https://www.mirolab.dev/mcctl/source.json
curl -fsSL https://smallmiro.github.io/mcctl/source.json
```

요청이 이미 충족되면 확인한 커밋과 URL을 보고하세요. 차이가 있으면 원인을 찾고 해당 소스에서 수정하세요.

## 어느 저장소에서 고칠지 결정

- **프로젝트 콘텐츠**는 mcctl의 `website/index.html`에 있습니다. 프로젝트명·버전·기능·웹 콘솔·명령어·FAQ·소개·문서 링크는 제품 메뉴에서, 후원·라이선스·출처는 푸터에서 관리하세요. 영어를 기본으로 한국어와 일본어를 함께 제공하세요. 새 페이지의 검색 정보는 `website/sitemap.xml`과 `website/llms.txt`에 반영하세요.
- **공통 디자인**은 `smallmiro/www`의 `templates/`, `scripts/site_layout.py`, `assets/layout.css`, `assets/layout.js`에서 관리하세요. 언어 이름과 국기, 아이콘 없는 MiroLab 워드마크, 사이트 링크 목록, 저작권·도메인을 확인하세요. 루트 `robots.txt`, 사이트맵 인덱스, 공통 GTM은 www 빌더가 생성합니다.
- **두 빌드를 연결**하는 코드는 mcctl의 `website/build.py`입니다. 독립 빌드는 공개 레이아웃을 가져오며 오프라인에서는 `website/mirolab-layout.json`을 사용합니다. www 빌드는 `embedded=True`로 받은 제품 메뉴와 출처를 공통 헤더·푸터 안에 넣습니다. 공통 디자인을 변경했다면 www 빌드 결과 `_site/assets/mcctl-layout.json`을 오프라인 파일과 동기화하세요. [공개 레이아웃](https://www.mirolab.dev/assets/mcctl-layout.json)

## 검증과 배포

mcctl 루트에서 다음을 실행하세요.

```sh
python3 -B -m unittest discover -s website -p test_build.py -v
python3 -B website/build.py --offline
```

www에서는 `python3 -B scripts/build_site.py`와 `python3 -B -m unittest discover -s tests -v`를 실행하세요. 데스크톱·모바일에서 `/mcctl/`, `/mcctl/ko/`, `/mcctl/ja/`의 국기, 현재 언어, 섹션 이동, 사이트맵, 라이선스 링크를 점검하세요. JavaScript를 꺼도 헤더와 푸터가 각각 한 번 표시되고 링크가 동작해야 합니다.

변경은 이슈에 연결한 기능 브랜치에서 `develop`으로 PR을 여세요. 배포 요청을 받으면 웹사이트 변경 범위와 CI를 확인하고 `main`으로 승격하세요. 두 Pages 배포 후 위 운영 URL에서 커밋과 트리를 다시 확인하고, PR·테스트·배포 결과를 보고하세요.
