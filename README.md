# MiroLab

MiroLab의 오픈소스 프로젝트를 소개하는 정적 홈페이지입니다. 루트의 `index.html`이 첫 화면이며, 스타일과 이미지는 `assets/`에 있습니다.

## 로컬 실행과 테스트

Python 3으로 저장소 루트에서 실행합니다.

```sh
python3 -B -m unittest discover -s tests -v
python3 -m http.server 8000 --bind 127.0.0.1
```

브라우저에서 `http://127.0.0.1:8000/`을 열어 확인합니다. 테스트는 문서 구조, 페이지 내 이동, 기본 Pages 주소와 커스텀 도메인에서의 정적 파일 경로를 검사합니다.

## 배포

`develop`에서 작업하고 `main`을 대상으로 PR을 엽니다. GitHub Actions의 홈페이지 검사가 통과한 뒤 병합하면 GitHub Pages가 `main`의 루트에서 사이트를 배포합니다. 배포할 때 Codex에 `$deploy-pages`를 요청하면 병합된 커밋과 공개된 HTML까지 대조합니다. [배포 스킬](.agents/skills/deploy-pages/SKILL.md)

## 도메인

운영 도메인은 `www.mirolab.dev`입니다. GitHub Pages의 도메인 이름은 루트의 `CNAME`에 두고, Cloudflare의 `www` CNAME 레코드는 `smallmiro.github.io`를 가리키도록 설정합니다. 이 레코드는 DNS only 모드를 사용합니다.

## mcctl 프로젝트 페이지

`/mcctl/`은 공식 사이트 `https://mcctl.mirolab.dev/`를 전체 화면 프레임으로 표시합니다. 콘텐츠는 [원본 저장소의 website 디렉터리](https://github.com/smallmiro/minecraft-server-manager/tree/main/website)에서 관리합니다. 원본의 `main` 배포가 완료되면 이 경로에서도 같은 버전이 열립니다.

## 디자인 출처

스타일과 레이아웃을 Minecraft Server Manager의 홈페이지에서 가져와 MiroLab의 한국어 소개에 맞췄습니다. 큐브 아이콘, BlueMap 월드 렌더링과 웹 콘솔 스크린샷은 같은 버전의 원본 에셋입니다. [원본 디자인](https://github.com/smallmiro/minecraft-server-manager/tree/3208b569deedb89283634f1d684d98971c704ab8/website) · [Apache 2.0 라이선스](assets/LICENSE.txt)
