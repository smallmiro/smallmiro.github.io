# MiroLab Design Guidelines

MiroLab의 **Open Path** CI를 웹사이트, 프로젝트 소개, 개발 문서에 일관되게 적용하기 위한 디자인 가이드입니다. 로고 이미지, 색상 기준, 타이포그래피, 제품별 브랜드 적용 방식과 구현 예제를 함께 제공합니다.

| 항목 | 기준 |
| --- | --- |
| 브랜드 | **MiroLab** |
| 콘셉트 | **Open Path — 열린 경로** |
| 문서 버전 | 1.2 |
| 작성일 | 2026-12-08 |
| 웹사이트 | [mirolab.dev](https://www.mirolab.dev/) |
| 제안 슬로건 | **Explore. Build. Share.** |
| 적용 범위 | MiroLab 공통 브랜드, 웹 UI, 프로젝트 소개 및 문서 |

**기준의 구분:** 기본 4색과 사이트 UI의 Inter 사용은 홈페이지에서 확인한 내용입니다. 심벌과 워드마크는 이번 CI 시안을 기준으로 합니다. 최소 크기, 여백, UI 보조 색상과 레이아웃 수치는 일관된 구현을 위해 이 문서에서 제안하는 시작값입니다.

## 1. CI 이미지

### 1.1 전체 CI 보드

![MiroLab Open Path CI 보드: 기본 로고, 다크 배경 조합, 심벌, 디지털 적용, 컬러 팔레트](./assets/mirolab-ci-board.png)

이 보드는 기본형과 응용 방향을 함께 보여주는 시각적 기준입니다. 실제 코드의 색상은 아래 HEX 값을 사용합니다. 생성 이미지에 나타나는 미세한 색상 변화나 질감을 디자인 토큰으로 옮기지 않습니다.

### 1.2 기본 로고 원본

![MiroLab 기본 로고: 민트 심벌과 Ink 워드마크, 투명 배경](./assets/mirolab-logo-primary.png)

민트 심벌과 어두운 워드마크로 구성한 **밝은 배경용 투명 PNG**입니다. 어두운 문서 뷰어에서는 글자가 잘 보이지 않을 수 있으므로, 실제 적용 시 Cloud 배경 위에 배치합니다.

### 1.3 포함된 파일

| 파일 | 크기 | 형식 | 역할 |
| --- | --- | --- | --- |
| `DESIGN.md` | 해당 없음 | Markdown | 디자인 기준과 구현 가이드 |
| `assets/mirolab-ci-board.png` | 1536 × 1024 px | RGB PNG | 전체 CI와 응용 예시 |
| `assets/mirolab-logo-primary.png` | 2172 × 724 px | RGBA PNG | 투명 배경 가로형 로고 |
| `assets/mirolab-logo-dark.webp` | 448 × 84 px | 투명 WebP | 어두운 사이트 헤더에 사용하는 Mint 심벌과 Cloud 워드마크 |

문서와 `assets` 폴더를 같은 위치에 두면 위 상대 경로로 이미지가 표시됩니다. 저장소로 옮길 때도 이 관계를 유지합니다. CI 보드는 다크형·단색형과 디지털 적용 예시를 보여줍니다. 브라우저와 Apple 홈 화면에 사용하는 개별 아이콘은 아래 파비콘 패키지에서 제공합니다.

### 1.4 MiroLab 파비콘

파비콘은 Open Path M 심벌을 Mint(`#67E79A`)로, 배경을 Ink(`#0C1014`)로 표현합니다. 모든 아이콘은 같은 마스터에서 크기와 파일 형식만 변환했습니다. PNG는 불투명한 정사각형이며 렌더링된 픽셀 값은 기준색과 미세하게 다를 수 있습니다.

![MiroLab Open Path 파비콘 미리보기](./assets/icon-512.png)

| 파일 | 크기 | 용도 |
| --- | --- | --- |
| `favicon.ico` | 16 × 16, 32 × 32, 48 × 48 px | 브라우저 기본 파비콘 |
| `assets/favicon-16x16.png` | 16 × 16 px | 작은 브라우저 표시용 PNG |
| `assets/favicon-32x32.png` | 32 × 32 px | 브라우저 표시용 PNG |
| `assets/favicon-48x48.png` | 48 × 48 px | 큰 브라우저 표시용 PNG |
| `assets/apple-touch-icon.png` | 180 × 180 px | Apple 홈 화면용 아이콘 |
| `assets/icon-192.png` | 192 × 192 px | 웹 앱 아이콘 |
| `assets/icon-512.png` | 512 × 512 px | 큰 웹 앱 아이콘 및 미리보기 |
| `assets/favicon-master.png` | 1254 × 1254 px | 파비콘 제작용 마스터 |

#### 홈페이지 적용

영어 홈페이지의 `<head>`에는 다음 네 링크를 둡니다. 한국어와 일본어 홈페이지에서는 `./`를 `../`로 바꿉니다. 이렇게 하면 사이트를 하위 경로에 배포해도 같은 파일을 가리킵니다. 브라우저는 선언된 형식과 크기를 참고해 아이콘을 선택합니다. [MDN link 요소](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/link)

```html
<link rel="icon" href="./favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" type="image/png" sizes="32x32" href="./assets/favicon-32x32.png">
<link rel="icon" type="image/png" sizes="48x48" href="./assets/favicon-48x48.png">
<link rel="apple-touch-icon" sizes="180x180" href="./assets/apple-touch-icon.png">
```

#### 웹 앱 매니페스트에 연결하는 경우

사이트 루트에 웹 앱 매니페스트가 있는 경우 아래 `icons` 항목을 통합할 수 있습니다. 경로는 매니페스트 파일을 기준으로 합니다. 이 패키지에는 일반 아이콘용 `purpose: "any"`를 사용합니다. `maskable` 아이콘에는 전용 안전 영역에 맞춘 자산이 필요합니다. [MDN 앱 아이콘 가이드](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/How_to/Define_app_icons)

```json
{
  "icons": [
    { "src": "./assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any" },
    { "src": "./assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any" }
  ]
}
```

#### 검증과 제작 기록

아이콘을 교체할 때는 PNG의 실제 크기와 ICO의 16·32·48px 프레임을 확인합니다. 16px와 32px에서 M 심벌의 곡선과 하단의 열린 부분이 구별되는지 살핍니다. 배포 후에는 세 언어 홈페이지의 아이콘 URL을 열고 브라우저 탭 표시를 확인합니다.

CI 보드를 참조해 내장 이미지 생성 도구로 마스터를 만들고, ImageMagick으로 크기별 PNG와 ICO를 출력했습니다.

<details>
<summary>마스터 제작 프롬프트</summary>

```text
Use case: precise-object-edit, logo-brand. Create the actual square favicon master asset for MiroLab from this reference CI board. The reference image is an EXISTING APPROVED BRAND IDENTITY; do not design a new logo. Extract and faithfully preserve the exact mint M monogram shown in the large primary logo and in the dark rounded icon in the SYMBOL / DIGITAL panel. The mark has two rounded upper shoulders meeting at a central downward V, a vertical left stem with a rounded lower end, and a right stem that turns inward to the left along its base and ends near the center, leaving the characteristic opening at lower left. Keep that topology, the broad strokes, balanced roundness, and its aspect ratio. REMOVE all wordmarks and all text, all other content from the board. Output exactly ONE clean standalone icon, centered on a square opaque canvas, ideally 1024 by 1024. The background must be a completely uniform solid Ink #0C1014 across the entire canvas, reaching all four edges; no separate inset tile and no outer framing or margins of another color. The monogram must be completely uniform solid Mint #67E79A. Make the symbol approximately 78 percent of the canvas width with balanced optical centering and preserve its natural roughly 1.4:1 width-to-height ratio, leaving useful padding around the mark. It should look unmistakably like the same MiroLab symbol when reduced to 16px or 32px. Very crisp, clean antialiased contours, flat vector-like graphic. No gradient, texture, lighting, sheen, glow, drop shadow, 3D, grain, stray pixels, image captions, grids, mockups, multiple icons, borders or additional symbols. This output will be mechanically resized and encoded into favicon.ico and browser PNG icons; it must be the actual icon only.
```

</details>

## 2. 브랜드의 방향

### 2.1 Open Path

심벌은 MiroLab의 **M**을 굵고 이어지는 경로로 표현합니다. 오른쪽 획은 아래에서 안쪽으로 돌아오며, 하단에는 열린 공간을 남깁니다. 아이디어를 탐색하고 실제 도구를 만들며 다음 실험으로 이어가는 과정을 담은 형태입니다.

‘미로’와의 연결은 브랜드명을 시각적으로 해석한 디자인 콘셉트입니다. 브랜드 이름의 실제 유래를 설명하는 문구로 사용하지 않습니다.

| 디자인 성격 | 표현 방식 |
| --- | --- |
| 명료함 | 단순한 실루엣, 충분한 여백, 짧고 직접적인 문구 |
| 실용성 | 읽기 쉬운 화면, 분명한 기능과 행동 표시 |
| 친근함 | 둥근 모서리, 부드러운 획, 차분한 문장 |
| 탐색과 제작 | 열린 경로, 프로젝트 중심의 구성, 실제 결과물 소개 |

### 2.2 이름과 문구

| 항목 | 표기 |
| --- | --- |
| 영문 브랜드명 | `MiroLab` |
| 한글 설명이 필요할 때 | `미로랩(MiroLab)` |
| 도메인 | `mirolab.dev` |
| 제작자 표시 | `by MiroLab` |
| 제안 슬로건 | `Explore. Build. Share.` |
| 슬로건의 한국어 의미 | 탐색하고, 만들고, 나누다. |

브랜드명은 대문자 **M**과 **L**을 유지합니다. `Miro Lab`, `Mirolab`, `MIROLAB`으로 워드마크를 바꾸지 않습니다. 슬로건은 이번 CI에서 제안한 선택 문구이며, 모든 로고 조합에 필수로 붙이지 않습니다.

## 3. 로고 시스템

### 3.1 구성과 용도

| 형태 | 구성 | 권장 용도 | 제공 상태 |
| --- | --- | --- | --- |
| 기본 가로형 | Mint 심벌 + Ink 워드마크 | 밝은 배경, 문서, 소개 자료 | 개별 PNG 포함 |
| 다크 가로형 | Mint 심벌 + Cloud 워드마크 | 홈페이지와 제품 사이트의 어두운 헤더 | 투명 WebP 포함 |
| 단색형 | Ink 또는 Cloud로 통일 | 단색 인쇄, 작은 제작자 표시 | 보드에 단색 심벌 예시 포함; 단색 가로형은 별도 제작 |
| 심벌 단독형 | M 심벌 | 파비콘, 아바타, 아이콘 | 파비콘용 ICO와 PNG는 1.4절 참조 |

가로형은 심벌과 워드마크의 비율과 간격을 함께 유지합니다. 워드마크를 일반 텍스트로 다시 입력해 로고를 대체하지 않습니다. 별도 응용 자산을 만들 때는 보드의 형태를 바탕으로 같은 기하 구조를 유지합니다.

### 3.2 여백과 최소 크기

아래 수치는 **구현 권장 시작값**입니다. 현재 PNG를 여러 크기로 실제 배치해 보고, 심벌의 열린 부분과 글자가 선명하게 남는지 확인합니다.

| 항목 | 권장 기준 |
| --- | --- |
| 보호 여백 | 보이는 심벌 높이를 `H`로 할 때 사방에 최소 `0.25H` |
| 소개 자료의 기본 가로형 표시 너비 | 180–220 CSS px부터 검토, 최소 너비 권장값 144 CSS px |
| 홈페이지 헤더 | 기존 브랜드 글자 크기인 21px에 맞춰 이미지 높이 `1em` (112 × 21 CSS px) |
| 제품 사이트 헤더 | 기존 MiroLab 메뉴 글자 크기인 14px에 맞춰 이미지 높이 `1em` (약 75 × 14 CSS px) |
| 심벌 단독 최소 크기 | 별도 자산 제작 후 24 × 24 CSS px부터 검토 |
| 16 px 파비콘 | 파비콘 패키지의 ICO 16 px 프레임 또는 16 px PNG 사용 |

보호 여백은 실제로 보이는 로고 외곽을 기준으로 잡습니다. 밝은 배경용 원본 PNG의 캔버스 비율은 **3:1**입니다. 헤더용 WebP는 바깥 투명 여백을 줄여 작은 크기에서도 워드마크가 읽히도록 했습니다. 헤더에서는 메뉴 간격과 최소 40px 높이의 클릭 영역으로 주변 여백을 확보합니다.

### 3.3 배경별 적용

| 배경 | 권장 로고 조합 | 적용 설명 |
| --- | --- | --- |
| Cloud `#EFF3F4` | Mint 심벌 + Ink 워드마크 | 포함된 기본 PNG 사용 |
| Ink `#0C1014` | Mint 심벌 + Cloud 워드마크 | 투명 WebP를 헤더 배경 위에 직접 배치 |
| Slate `#13191F` | Mint 심벌 + Cloud 워드마크 | 같은 투명 WebP를 패널 위에 직접 배치 |
| Mint `#67E79A` | Ink 단색형 | 단색형 개별 자산 제작 시 적용 |
| 사진·복잡한 이미지 | 단색 배경판 위에 적합한 로고 | 로고 주변 대비와 여백 확보 |

어두운 헤더에는 다크용 파일을 그대로 사용합니다. 심벌 안쪽의 열린 공간과 글자 사이로 헤더 배경색이 보이도록 링크와 메뉴 트리거의 배경을 투명하게 둡니다.

### 3.4 형태 유지 규칙

- 가로·세로 비율을 따로 늘리거나 기울이지 않습니다.
- 심벌 내부의 열린 공간을 메우거나 획을 추가하지 않습니다.
- 심벌과 글자의 순서, 상대 크기, 간격을 임의로 바꾸지 않습니다.
- 로고에 그림자, 발광, 입체 효과, 외곽선, 그라데이션을 추가하지 않습니다.
- Mint를 임의의 초록색이나 제품별 색상으로 바꾸지 않습니다.
- CI 보드 전체를 웹사이트 로고 파일로 사용하지 않습니다.

## 4. 컬러

### 4.1 기본 브랜드 팔레트

색상 표와 CSS 토큰의 HEX 값을 기준으로 합니다. 이미지를 스포이트로 찍은 색상보다 아래 값을 우선합니다.

| 이름 | HEX | RGB | 역할 |
| --- | --- | --- | --- |
| **Mint** | `#67E79A` | `103, 231, 154` | 대표 심벌, 주요 행동, 다크 배경의 강조 |
| **Ink** | `#0C1014` | `12, 16, 20` | 기본 다크 배경, 밝은 배경의 주요 텍스트 |
| **Cloud** | `#EFF3F4` | `239, 243, 244` | 밝은 배경, 다크 배경의 주요 텍스트 |
| **Slate** | `#13191F` | `19, 25, 31` | 다크 카드, 패널, 보조 표면 |

### 4.2 UI 보조 색상

아래 색상은 CI를 웹 UI로 확장하기 위한 **추가 제안**입니다. 로고의 기본 색상을 교체하는 데 사용하지 않습니다.

| 토큰 역할 | HEX | 용도 |
| --- | --- | --- |
| 밝은 배경용 강조 텍스트 | `#16653A` | Cloud 배경의 링크, 포커스 표시 |
| 다크 보조 텍스트 | `#ABB5BF` | 설명, 메타데이터 |
| 라이트 보조 텍스트 | `#4A5B68` | 밝은 배경의 설명, 메타데이터 |
| 다크 장식 경계 | `#2C353D` | 카드 구분선, 장식용 경계 |
| 라이트 장식 경계 | `#CCD5DC` | 밝은 배경의 카드 구분선 |
| 인터랙션 경계 | `#61717F` | 입력 필드 등 식별에 필요한 경계 |
| 라이트 카드 표면 | `#FFFFFF` | Cloud 배경 위의 콘텐츠 카드 |

장식용 경계는 조작 요소를 알아보게 하는 유일한 표시로 사용하지 않습니다. 오류·성공·경고는 브랜드 민트 하나로 통일하지 말고, 제품의 상태 색상과 텍스트 또는 아이콘을 함께 사용합니다.

### 4.3 색 대비

다음은 명시한 HEX 값을 불투명한 sRGB 단색으로 계산한 대비입니다. 표는 소수 둘째 자리까지 표시하며, 실제 판정은 반올림 전 값을 기준으로 합니다. 투명도, 사진, 그라데이션 위에서는 다시 확인합니다.

| 전경 / 배경 | 대비 | 권장 용도 |
| --- | --- | --- |
| Cloud / Ink | 17.09:1 | 다크 본문과 제목 |
| Cloud / Slate | 15.84:1 | 다크 카드의 본문 |
| Mint / Ink | 12.25:1 | 다크 배경의 링크와 강조 |
| Mint / Slate | 11.36:1 | 다크 카드의 강조 |
| Ink / Mint | 12.25:1 | 민트 버튼의 글자 |
| Mint / Cloud | **1.40:1** | 본문·링크 텍스트에 사용하지 않음 |
| `#16653A` / Cloud | 6.36:1 | 밝은 배경의 링크와 강조 텍스트 |

일반 텍스트에는 최소 4.5:1을 적용합니다. 로고에 적용되는 예외를 본문, 버튼, 링크로 확대하지 않습니다. 기준은 [W3C WCAG 2.2의 Contrast (Minimum) 설명](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)을 참고합니다.

조작 요소나 상태를 알아보는 데 필요한 비텍스트 표시는 인접 색상과 최소 3:1의 대비를 확보합니다. 범위와 예외는 [W3C Non-text Contrast 설명](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)을 참고합니다. 이 색상표는 전체 UI에 대한 접근성 인증을 뜻하지 않습니다.

## 5. 타이포그래피

### 5.1 UI 글자와 로고 글자의 구분

사이트 UI의 기본 글꼴은 기존 홈페이지에서 사용한 **Inter**를 이어갑니다. 한글 글리프는 운영체제의 산세리프 대체 글꼴로 표시합니다.

CI 이미지의 워드마크는 둥글고 굵은 맞춤 형태입니다. **Inter로 `MiroLab`을 타이핑한 결과가 로고와 동일한 것은 아닙니다.** 브랜드 로고에는 제공된 이미지를 사용하고, 본문에서 브랜드명을 언급할 때만 일반 텍스트로 작성합니다.

```css
--ml-font-sans: "Inter", system-ui, -apple-system, BlinkMacSystemFont,
  "Segoe UI", sans-serif;
--ml-font-mono: ui-monospace, "SFMono-Regular", Menlo, Consolas,
  "Liberation Mono", monospace;
```

이 선언 자체가 Inter를 다운로드하지는 않습니다. 프로젝트의 기존 폰트 로딩을 사용하며, 로딩되지 않을 때는 시스템 글꼴로 표시합니다.

### 5.2 권장 글자 계층

| 요소 | 크기 시작값 | 두께 | 줄높이 |
| --- | --- | --- | --- |
| 대표 제목 | `clamp(2.5rem, 6vw, 4rem)` | 700 | 1.1 |
| 섹션 제목 | `clamp(1.75rem, 3vw, 2.25rem)` | 700 | 1.2 |
| 카드 제목 | `1.25rem` | 600–700 | 1.3 |
| 본문 | `1rem` | 400 | 1.6 |
| 보조 설명 | `0.875rem` | 400–500 | 1.5 |
| 버튼·내비게이션 | `0.9375rem` | 600 | 1.4 |

위 수치는 UI 구현 권장안입니다. 한글 본문은 자간을 과하게 줄이지 않습니다. 영문 짧은 라벨에는 필요한 범위에서만 자간을 더하고, 문단 전체를 대문자로 쓰지 않습니다.

## 6. 제품과 공통 브랜드의 관계

[MiroLab 홈페이지](https://www.mirolab.dev/)는 Minecraft 서버 관리, Tesla 연동 소프트웨어, 코딩 에이전트 도구를 함께 소개합니다. 각 제품의 이름과 아이콘은 유지하면서 MiroLab을 제작 브랜드로 연결합니다.

| 제품 | 제품의 영역 | 공통 브랜드 적용 예 |
| --- | --- | --- |
| Minecraft Server Manager | Minecraft 서버 운영 도구 | 소개 페이지와 문서의 `by MiroLab` |
| Roadmo | Tesla 연동 iPhone 앱 | 앱 소개·정보 화면의 제작자 표시 |
| Tesla BLE KMP | Kotlin Multiplatform BLE 라이브러리 | README와 문서의 MiroLab 표시 |
| Codex Discussion MCP | 코딩 에이전트용 MCP 도구 | README와 제품 소개의 MiroLab 표시 |

제품 화면에서는 제품명이 먼저 읽히도록 배치하고, MiroLab 표시는 한 단계 작은 계층으로 둡니다. 모든 제품 아이콘을 같은 M 심벌로 바꾸지 않습니다. 공통 로고 안에 개별 제품이나 외부 서비스의 심벌을 합성하지 않습니다.

### 적용 위치

- **홈페이지:** 헤더의 홈 링크에 투명 가로형 로고, 푸터에 브랜드명과 도메인.
- **제품 사이트:** mcctl과 Roadmo의 공통 헤더에서 MiroLab 메뉴를 여는 위치에 같은 로고를 작게 배치합니다. 바로 옆에는 제품명과 해당 제품의 탐색 메뉴를 둡니다.
- **프로젝트 소개:** 제품명 아래 또는 하단에 `by MiroLab`.
- **개발 문서:** 상단에 제품명, 소개나 푸터에 제작 브랜드.
- **프로필·아바타:** 별도 심벌 자산을 만든 후 단독형 사용.
- **문서 표지:** 여백이 충분한 가로형 로고와 선택적 슬로건.

## 7. CI를 확장한 웹 UI 권장안

이 절은 기존 홈페이지의 구현 명세가 아니라, CI와 어울리는 화면을 만들기 위한 권장안입니다.

### 7.1 화면과 간격

| 항목 | 권장값 |
| --- | --- |
| 기본 테마 | Ink 배경의 다크 테마 |
| 선택적 라이트 테마 | Cloud 배경, Ink 텍스트 |
| 콘텐츠 최대 너비 | 1120 px |
| 화면 좌우 여백 | 모바일 20 px, 넓은 화면 32 px |
| 간격 단위 | 4, 8, 12, 16, 24, 32, 48, 64 px |
| 카드 내부 여백 | 24–32 px |
| 모서리 반경 | 작은 컨트롤 8 px, 버튼 12 px, 카드 16 px |
| 프로젝트 목록 | 좁은 화면 1열, 충분한 공간에서 2열 |

한 화면의 모든 요소를 민트색으로 강조하지 않습니다. 배경과 본문은 중성색을 중심으로 두고, 민트는 주요 행동과 브랜드 요소에 집중합니다.

### 7.2 컴포넌트

| 요소 | 기본 규칙 |
| --- | --- |
| 주요 버튼 | Mint 배경 + Ink 글자, 의미가 분명한 짧은 동사 |
| 보조 버튼 | 중성 배경 + 본문 색상, 필요한 경우 식별 가능한 경계 |
| 텍스트 링크 | 다크에서는 Mint, 라이트에서는 `#16653A`; 본문 안에서는 밑줄 |
| 프로젝트 카드 | 제목, 한두 문장의 설명, 분명한 다음 행동 |
| 코드 블록 | 모노스페이스 글꼴, 복사와 가로 스크롤을 고려한 구성 |
| 입력 필드 | 라벨을 표시하고, 입력 가능 영역과 포커스를 구별 |
| 상태 표시 | 색상과 함께 텍스트 또는 아이콘 제공 |

홈 프로젝트 카드의 CTA 버튼은 같은 언어의 MiroLab 제품 상세 페이지로 연결할 때만 사용합니다. npm 패키지, 외부 문서, 라이선스, GitHub 저장소는 배지 또는 텍스트 링크로 연결합니다.

버튼·카드 반응은 색상이나 경계의 짧은 변화 위주로 구성합니다. 로고의 형태를 움직이거나 길이와 비율을 바꾸는 효과는 사용하지 않습니다. 모션 감소 설정에서는 불필요한 전환을 제거합니다.

## 8. 구현 예제

### 8.1 CSS 토큰

브랜드 팔레트와 UI 역할 토큰을 구분합니다. `data-theme="light"`로 라이트 테마를 명시적으로 선택할 수 있습니다.

```css
:root {
  /* CI 기본 색상 */
  --ml-mint: #67e79a;
  --ml-ink: #0c1014;
  --ml-cloud: #eff3f4;
  --ml-slate: #13191f;

  /* UI 확장 색상 */
  --ml-mint-ink: #16653a;
  --ml-muted-dark: #abb5bf;
  --ml-muted-light: #4a5b68;
  --ml-border-dark: #2c353d;
  --ml-border-light: #ccd5dc;
  --ml-border-control: #61717f;

  /* 기본 다크 테마 */
  color-scheme: dark;
  --ml-bg: var(--ml-ink);
  --ml-surface: var(--ml-slate);
  --ml-text: var(--ml-cloud);
  --ml-text-muted: var(--ml-muted-dark);
  --ml-border: var(--ml-border-dark);
  --ml-link: var(--ml-mint);
  --ml-focus: var(--ml-mint);
  --ml-action-bg: var(--ml-mint);
  --ml-action-text: var(--ml-ink);
  --ml-action-border: var(--ml-mint);

  --ml-font-sans: "Inter", system-ui, -apple-system, BlinkMacSystemFont,
    "Segoe UI", sans-serif;
  --ml-font-mono: ui-monospace, "SFMono-Regular", Menlo, Consolas,
    "Liberation Mono", monospace;

  --ml-space-1: 4px;
  --ml-space-2: 8px;
  --ml-space-3: 12px;
  --ml-space-4: 16px;
  --ml-space-6: 24px;
  --ml-space-8: 32px;
  --ml-space-12: 48px;
  --ml-space-16: 64px;
  --ml-radius-sm: 8px;
  --ml-radius-md: 12px;
  --ml-radius-lg: 16px;
  --ml-content-max: 1120px;
}

:root[data-theme="light"] {
  color-scheme: light;
  --ml-bg: var(--ml-cloud);
  --ml-surface: #ffffff;
  --ml-text: var(--ml-ink);
  --ml-text-muted: var(--ml-muted-light);
  --ml-border: var(--ml-border-light);
  --ml-link: var(--ml-mint-ink);
  --ml-focus: var(--ml-mint-ink);
  --ml-action-border: var(--ml-mint-ink);
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  background: var(--ml-bg);
  color: var(--ml-text);
  font-family: var(--ml-font-sans);
  font-size: 1rem;
  line-height: 1.6;
}

.ml-container {
  width: min(100% - 40px, var(--ml-content-max));
  margin-inline: auto;
}

.ml-card {
  padding: var(--ml-space-6);
  background: var(--ml-surface);
  border: 1px solid var(--ml-border);
  border-radius: var(--ml-radius-lg);
}

.ml-link {
  color: var(--ml-link);
  text-decoration: underline;
  text-underline-offset: 0.18em;
}

.ml-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--ml-space-2);
  min-height: 44px;
  padding: 10px 18px;
  border: 1px solid var(--ml-action-border);
  border-radius: var(--ml-radius-md);
  background: var(--ml-action-bg);
  color: var(--ml-action-text);
  font: inherit;
  font-weight: 600;
  line-height: 1.4;
  text-decoration: none;
  cursor: pointer;
  transition: transform 140ms ease;
}

.ml-button:hover {
  transform: translateY(-1px);
}

.ml-button:active {
  transform: translateY(0);
}

:where(a, button, input, textarea, select):focus-visible {
  outline: 3px solid var(--ml-focus);
  outline-offset: 3px;
}

@media (min-width: 768px) {
  .ml-container {
    width: min(100% - 64px, var(--ml-content-max));
  }
}

@media (prefers-reduced-motion: reduce) {
  .ml-button {
    transition: none;
  }

  .ml-button:hover,
  .ml-button:active {
    transform: none;
  }
}
```

예제의 `min-height: 44px`는 누르기 편한 크기를 위해 정한 구현 권장값입니다.

### 8.2 투명 헤더 로고

홈페이지의 로고 링크는 현재 언어의 홈으로 이동합니다. 아래 예제의 경로는 한국어 홈페이지 기준입니다.

```html
<a class="ml-brand" href="../ko/">
  <img class="ml-logo" src="../assets/mirolab-logo-dark.webp"
    width="112" height="21" alt="MiroLab 홈">
</a>
```

```css
.ml-header .ml-logo {
  display: block;
  width: auto;
  height: 1em;
}
```

제품 헤더에서는 같은 이미지를 `<summary>` 안에 넣고 `alt="MiroLab"`을 지정합니다. 메뉴의 펼침 화살표와 키보드 포커스는 로고 바깥의 컨트롤에 표시합니다.

## 9. 개발자와 코딩 에이전트의 적용 순서

1. **자산부터 확인합니다.** 포함된 파일과 보드 안의 응용 예시를 구분합니다.
2. **기본 4색을 토큰으로 정의합니다.** 이미지에서 새 HEX 값을 추출하지 않습니다.
3. **테마에 맞는 텍스트와 링크 색상을 적용합니다.** 밝은 배경의 본문 링크에는 Mint 대신 어두운 강조색을 사용합니다.
4. **로고 비율과 배경을 유지합니다.** 일반 텍스트나 임의 도형으로 로고를 재구성하지 않습니다.
5. **제품의 구별을 유지합니다.** 공통 브랜드는 `by MiroLab` 등 보조 계층으로 연결합니다.
6. **실제 화면에서 확인합니다.** 모바일 크기, 키보드 포커스, 작은 심벌의 열린 공간, 문서 이미지 경로를 확인합니다.

## 10. 적용 전 확인

- [ ] 브랜드명을 `MiroLab`로 표기했는가?
- [ ] 기본 색상 4개를 정확한 HEX 값으로 사용했는가?
- [ ] 포함된 파일과 새로 제작할 응용 자산을 구분했는가?
- [ ] 로고의 비율, 내부 열린 공간, 보호 여백을 유지했는가?
- [ ] 밝은 배경용 로고를 어두운 배경 위에 직접 놓지 않았는가?
- [ ] 본문·링크·버튼의 텍스트와 배경 대비를 확인했는가?
- [ ] 키보드 포커스를 볼 수 있고 상태를 색상만으로 전달하지 않는가?
- [ ] 제품별 이름과 아이콘을 구별할 수 있는가?
- [ ] 이 문서와 `assets` 폴더를 함께 옮겨 이미지 경로가 유효한가?

## 11. 출처와 버전

| 구분 | 근거 |
| --- | --- |
| 기존 사이트의 프로젝트·색상·UI 서체 | [MiroLab 홈페이지](https://www.mirolab.dev/), 2026-12-08 확인 |
| 로고와 응용의 시각적 기준 | 이 문서에 포함된 Open Path CI 보드와 기본 로고 PNG |
| 색 대비 기준 | 이 문서 4.3절의 W3C 문서 링크 |
| UI 보조 색상·최소 크기·간격·구현 예제 | 본 문서에서 제안한 CI 확장 가이드 |

| 버전 | 날짜 | 내용 |
| --- | --- | --- |
| 1.0 | 2026-12-08 | Open Path CI 이미지, 브랜드 규칙, 컬러, 타이포그래피, UI 토큰과 구현 예제 수록 |
| 1.1 | 2026-12-08 | Open Path 파비콘 패키지, 홈페이지 적용 경로, 웹 앱 아이콘 용도와 제작 기록 추가 |
| 1.2 | 2026-12-08 | 투명 다크용 가로형 로고와 홈페이지·제품 메뉴별 표시 크기 추가 |
