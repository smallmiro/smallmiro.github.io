# MiroLab

MiroLab의 오픈소스 프로젝트를 소개하는 정적 홈페이지입니다. 첫 화면은 `index.html`, 스타일과 이미지는 `assets/`에 있습니다.

## 로컬 실행과 테스트

Python 3과 Git을 사용합니다. 저장소 루트에서 다음 명령을 실행한 뒤 브라우저로 `http://127.0.0.1:8000/mcctl/`을 엽니다.

```sh
git submodule update --init
python3 -B -m unittest discover -s tests -v
python3 -B scripts/build_site.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

## mcctl 수정과 반영

`_sources/minecraft-server-manager`는 Git 서브모듈입니다. mcctl의 문구·디자인·기능은 [원본 저장소의 website/](https://github.com/smallmiro/minecraft-server-manager/tree/main/website)에서 수정합니다. 홈페이지 빌드는 원본의 `website/build.py`로 영어·한국어·일본어 HTML을 생성하고, 링크와 이미지 경로를 `/mcctl/` 아래에서 동작하도록 조정합니다.

로컬 빌드와 PR 검사는 홈페이지 저장소에 기록된 서브모듈 커밋을 사용합니다. 운영 빌드는 원본 `main`을 가져와 해당 커밋으로 테스트·배포합니다. 매시간 17분에 변경을 확인하며, 즉시 반영하려면 Actions에서 **Publish MiroLab Pages → Run workflow**를 실행합니다. 공개 페이지의 `mcctl/source.json`에 실제 배포된 원본 커밋이 기록됩니다.

## Tesla BLE KMP 매뉴얼

`/tesla-ble-kmp/`의 개발 가이드와 API·Go 레퍼런스는 `_sources/tesla-ble-kmp` 서브모듈에 고정된 커밋의 `documents/html/{en,ko,ja}`에서 생성합니다. 원본을 갱신할 때는 세 언어의 `tesla-ble-kmp/*.json`에 있는 플랫폼 배포 안내도 확인합니다. 제품 홈의 차량 이미지는 같은 저장소의 iOS 샘플에 있는 `ClusterCarSide.jpg`를 WebP로 변환한 것입니다. AI용 매뉴얼은 원본 저장소에서 관리합니다. [AI용 Markdown 매뉴얼](https://github.com/smallmiro/tesla-ble-kmp/tree/main/documents/md)

## 배포

홈페이지 자체를 수정할 때는 `develop`에서 작업하고 테스트 후 `main`에 병합합니다. GitHub Pages는 **GitHub Actions**를 배포 소스로 사용하며 `_site/`를 게시합니다. 루트 주소는 `smallmiro/smallmiro.github.io`, 프로젝트 주소는 `smallmiro/www`에서 배포합니다. 두 저장소는 mcctl 원본 변경을 각각 확인합니다. [배포 스킬](.agents/skills/deploy-pages/SKILL.md)

## 도메인

`www.mirolab.dev`은 연결 예정인 도메인입니다. 활성화할 때 GitHub Pages의 Custom domain 설정과 Cloudflare의 DNS only CNAME 레코드(`www` → `smallmiro.github.io`)를 함께 확인합니다.

## 디자인 출처

홈페이지 스타일과 레이아웃을 Minecraft Server Manager의 홈페이지에서 가져와 MiroLab의 한국어 소개에 맞췄습니다. 큐브 아이콘, BlueMap 월드 렌더링과 웹 콘솔 스크린샷은 같은 버전의 원본 에셋입니다. [원본 디자인](https://github.com/smallmiro/minecraft-server-manager/tree/3208b569deedb89283634f1d684d98971c704ab8/website) · [Apache 2.0 라이선스](assets/LICENSE.txt)
