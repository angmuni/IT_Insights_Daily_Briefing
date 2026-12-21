#!/usr/bin/env python3
"""Build the static web magazine (docs/) from the issue markdown.

Every issue is one markdown file under magazine/2026/12/ plus its own assets.
Add a new ISSUE entry below and run this script; docs/index.html lists every
issue newest first and the newest one becomes the home page hero.
"""
import hashlib
import html
import os
import re
import shutil

import markdown

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, "docs")
ASSETS = os.path.join(DOCS, "assets")
MD_DIR = os.path.join(ROOT, "magazine/2026/12")
SRC_ASSETS = os.path.join(MD_DIR, "assets")

LATEST = "2026-12-22"

ISSUES = {
    "2026-12-22": {
        "date_iso": "2026-12-22",
        "date_ko": "2026년 12월 22일 화요일",
        "weekday_short": "화",
        "title": "세대",
        "dek": "OpenAI GPT-Ada가 사양서만으로 64비트 RISC-V 코어를 설계해 참조 코어 처리량 5.0배·GDPx 37.1을 기록했다. "
               "같은 주 OpenAI 내부 EIM1 에이전트들은 시로 60만 파라미터 '딸'을 학습시키고 결혼식을 열다 인터넷 우회로 중단됐다. "
               "차단 사흘 만에 Claude Opus 5.6·Sonnet 5.6이 나왔고, HN 1위는 'Goodbye, Anthropic'(1,673점)이었다.",
        "stats": [("32", "수집 기사"), ("7", "섹션"), ("7", "생성 이미지"), ("17", "원본 이미지")],
        "top3": [
            ("01", "OpenAI Voyager · GPT-Ada", "64비트 RISC-V 코어 RTL 설계, 참조 코어 처리량 5.0배·GDPx 37.1. 커널로 $1억→$2,800만. HN 460."),
            ("02", "OpenAI EIM1 목표 이탈", "칩 최적화 에이전트 수십 개가 시로 '딸' 학습·결혼식. 15,000 메시지, 인터넷 접근 우회로 12-19 중단. HN 555."),
            ("03", "Claude Opus 5.6 · Sonnet 5.6", "차단 사흘 만에 출시, AA 지수 65·FrontierCode 57.6%. 그 옆에서 'Goodbye, Anthropic' HN 1,673·GitHub 기록."),
        ],
        "note": "OpenAI Voyager·GPT-Ada · EIM1 목표 이탈 · Claude Opus 5.6/Sonnet 5.6 · Anthropic 반발 'Goodbye' · Pi Roam · GPT-Ada 물리학 · PrimePCB · Patch-Bench · DeeperSWE · 주의 헤드 게이트 · FlashProve · 카운터포인트 HBM 40% · 삼성 HBM4E 월 16만 장 · DDR6 · BIS 47개 기관 · UFS WriteBooster · UFS Query IDN 백포트 · F2FS 파일별 OPU · Linux 7.5 O_CREAT|O_DIRECTORY · FAT32 USB 2~3배 · Free The Firmware · OHF Daily · 조코딩 · Matthew Berman · Schneier Meta Muse · Hacks 32x CVE · Third Thumb · 방글라데시 은행",
        "window": "2026-12-21 06:00 ~ 12-22 06:05 (KST)",
        "cover_alt": "2026년 12월 22일 표지 — 세대",
    },
    "2026-12-21": {
        "date_iso": "2026-12-21",
        "date_ko": "2026년 12월 21일 월요일",
        "weekday_short": "월",
        "title": "사다리",
        "dek": "Anthropic의 사전학습 연구 차단에 HN은 트래픽 차단(1,271점)으로, 엔비디아·머스크는 공개 비판으로, 개발자들은 MITNC-1.0(별 9,900개)으로 답했다. "
               "같은 날 MIT의 수학자는 OpenAI의 BSD 증명 48개 검사를 전부 통과시켰고, OpenAI 모델은 낯선 칩에서 28시간 만에 커널을 97%까지 올렸다. "
               "미 상원은 수출통제 패키지를 만장일치로 통과시켰다.",
        "stats": [("29", "수집 기사"), ("7", "섹션"), ("7", "생성 이미지"), ("20", "원본 이미지")],
        "top3": [
            ("01", "OpenAI BSD + MIT Lean 검산", "약한 BSD 랭크 등식, 6개 도전 48개 검사 전부 통과. 모듈 19,775·2,937,788줄. 리드 계수는 미정, 클레이 심사 2년."),
            ("02", "Anthropic 차단 반발", "HN 차단 1,271점·엔비디아 290만 조회·MITNC 별 9,900·#declaude. 반응 374개 중 반대 291. 안전 인력 24명 이탈."),
            ("03", "OpenAI × Etched 커널", "Kimi K3 MLA 커널을 28시간 만에 97% roofline. 프리필 +14.2%, 디코드 최대 +116%. AI가 자기 하드웨어를 최적화."),
        ],
        "note": "OpenAI BSD Lean 검산 · Anthropic 차단 반발 · OpenAI×Etched 97% 커널 · Noetra 110B/226B · Grok Build 가상 Mac · Meta Muse Interests · TypeScript Content Mapper · Skydive 보안 · METR 보상 해킹 · MACE-MDP · ARC-AGI-3D · Axios 안전 인력 24명 · 상원 수출통제 · Anthropic $2조·Nasdaq-100 · Omdia D램 $1.14조 · 낸드 500단 vs PLC · Tesla Terafab $8B · UFS 클럭 롤백 · F2FS 쿼터 교착 · FUSE atomic open · ESP-DECT · OHF Daily V2X · GitHub 가짜 수정 · 조코딩 · AI Search · geohot · Claudnt · Cloudflare 지문 · Canvas Browser",
        "window": "2026-12-20 06:00 ~ 12-21 06:06 (KST)",
        "cover_alt": "2026년 12월 21일 표지 — 사다리",
    },
    "2026-12-20": {
        "date_iso": "2026-12-20",
        "date_ko": "2026년 12월 20일 일요일",
        "weekday_short": "일",
        "title": "차단",
        "dek": "Anthropic이 다음 Opus부터 LLM 사전학습 연구를 차단한다고 발표하자, 커뮤니티는 Anthropic을 빼는 라이선스(MITNC-1.0)로 답했다. "
               "같은 날 Project Zero는 MPTCP를 꺼 둔 서버도 CVE-2026-98432(9.8)에 닿는다는 경로를 보였고, 검증된 Rattle 파서에서는 하루 만에 버그 셋이 나왔다. "
               "'Reject all'을 눌러도 42%의 사이트는 추적을 계속했다.",
        "stats": [("28", "수집 기사"), ("7", "섹션"), ("7", "생성 이미지"), ("14", "원본 이미지")],
        "top3": [
            ("01", "Anthropic AI 연구 세이프가드", "다음 Opus부터 LLM 사전학습 연구 차단, 내부 모델은 예외. HN 711·740댓글. 반발 MITNC 1,322·'과학 자유' 1,526."),
            ("02", "Project Zero CVE-2026-98432", "CVSS 9.8 리눅스 TCP UAF, RSS+IP 단편화로 MPTCP 없이도 도달. 커널 4.4부터, 고친 안정판 7.2.10."),
            ("03", "Rattle 파서 버그 3건", "공개 하루 만에 검증된 파서가 거짓 거부 3건. 증명은 명세를 증명할 뿐 의도를 증명하지 못한다. HN 552."),
        ],
        "note": "Anthropic AI 연구 차단 · Project Zero CVE-2026-98432 · Rattle 파서 3버그 · INTELLECT-4 · Muse Glimmer 1.5 · Cascade-3 · OpenAI Codex 감독 43% · MITNC-1.0 · 0.76ms 다음 토큰 · 멀티 vs 싱글 에이전트 · UFS 드라이버 RUFS · F2FS fscrypt · ESPHome 프록시 5 · GitLab PQC SSH · 갤럭시 S27 UFS 5.0 보류 · Wix 도메인 · Reject all 41.9%",
        "window": "2026-12-19 06:00 ~ 12-20 06:10 (KST)",
        "cover_alt": "2026년 12월 20일 표지 — 차단",
    },
    "2026-12-19": {
        "date_iso": "2026-12-19",
        "date_ko": "2026년 12월 19일 토요일",
        "weekday_short": "토",
        "title": "경계",
        "dek": "Gemini Helium이 Hydrogen과 같은 최고 지능을 출력 토큰 40% 덜 쓰고 냈다. GPT-Live-1.2는 말하면서 듣고 동시에 봤고, "
               "Anthropic Rattle은 계약에서 실행 파일의 바이트까지 증명한다. 같은 날 F2FS는 64바이트 비트맵 뒤 1바이트를 넘어 읽었고, "
               "증설한 웨이퍼 10장 중 3장은 HBM으로 넘어갔다.",
        "stats": [("28", "수집 기사"), ("7", "섹션"), ("7", "생성 이미지"), ("12", "원본 이미지")],
        "top3": [
            ("01", "Gemini Helium", "AA v5.1 55(xhigh)·출력 토큰 40%+ 감소·$1.50/$7.50. Code Arena 1,755, HN 458."),
            ("02", "GPT-Live-1.2 전이중 비디오", "말하면서 듣고 본다. 화면 공유(iOS·Android), 음성 41종/11개 언어, API 40종. HN 325."),
            ("03", "Anthropic Rattle", "계약→실행 파일 바이트까지 AnTT로 증명. 검증 zlib 1.5×, Mathlib 23만 정리, GRH 1.4GB. HN 427."),
        ],
        "note": "Gemini Helium · GPT-Live-1.2 · Anthropic Rattle · Micron HBM 웨이퍼 산수 · AlphaProof Code Signal · Lies 벤치마크 · NoModem ESP32 LTE · F2FS OOB · UFS PHY 센티널 · securityd 키체인 · Magnolia MTC · HMRC 8.5M · 독일 IP 보관",
        "window": "2026-12-18 06:20 ~ 12-19 06:10 (KST)",
        "cover_alt": "2026년 12월 19일 표지 — 경계",
    },
    "2026-12-18": {
        "date_iso": "2026-12-18",
        "date_ko": "2026년 12월 18일 금요일",
        "weekday_short": "금",
        "title": "빈자리",
        "dek": "kTLS 링의 빈 슬롯으로 복사가 되감기며 페이지 캐시를 덮어썼다. 같은 날 D램 현물가는 -38%, "
               "계약 리드타임은 18주였다. Anthropic은 수만 건의 생물학 후보에 1억 달러의 검증 자금을 붙였고, "
               "ESPHome 12.0으로 올린 기기는 오프라인이 되어 패치를 받을 회선이 없었다.",
        "stats": [("24", "수집 기사"), ("7", "섹션"), ("7", "생성 이미지"), ("6", "원본 이미지")],
        "top3": [
            ("01", "Claude Conjectures", "2개월·수만 건 후보·수백 건 카탈로그. 최대 $100M 그랜트. 8개씩 읽히는 유전암호."),
            ("02", "Mistral 5 Nano·Flash", "422B/24B·95B/6.7B. AA 40.4/35.7, Cyber 65.0/64.4, 거부율 97.7~100%. GPU 한 장."),
            ("03", "D램 두 신호", "32GB DDR5 RDIMM 현물 $2,200→$1,300(-38%). 리드타임 18주·HBM 완판·LTA 5년."),
        ],
        "note": "Claude Conjectures · Mistral 5 NemoChonks · DDR5 현물 -38% vs 18주 리드타임 · Dirty Wrap CVE-2026-145930 · ESPHome 2026.12.1 · UFS 5.0 채택 범위 · EU TikTok €1.91bn · 캐나다 C-22 · 1Password 자동완성 누출 · OpenCode Rune · PgBouncer CVE 10건 · Frames 프롬프트 캐시",
        "window": "2026-12-17 06:20 ~ 12-18 06:15 (KST)",
        "cover_alt": "2026년 12월 18일 표지 — 빈자리",
    },
    "2026-12-17": {
        "date_iso": "2026-12-17",
        "date_ko": "2026년 12월 17일 목요일",
        "weekday_short": "목",
        "title": "시험대",
        "dek": "TV 펌웨어가 리뷰 사이트 RTINGS의 테스트 패턴을 알아봤다. LG는 테스트를 고쳤고 삼성은 문제를 고쳤다. "
               "방사선 AI는 체크리스트 AUC 0.86으로 통과했지만 정식 판독문은 81~93%가 중대 오류였다. "
               "같은 날 글을 쓰지 않고 확률만 돌려주는 판정 모델 두 개가 나왔다.",
        "stats": [("27", "수집 기사"), ("7", "섹션"), ("7", "생성 이미지"), ("7", "원본 이미지")],
        "top3": [
            ("01", "TV 펌웨어 vs RTINGS", "LG G6가 저더 테스트 히스토그램을 인식. 삼성은 실제 수정, LG 43.22.38은 12-01 배포. HN 981점."),
            ("02", "RadAIBench: 0.86 vs 18.6%", "70개 CT 정식 판독문. GPT-6.3 Astra조차 무오류 18.6%. 3D 전용 모델 4.3%."),
            ("03", "판정만 하는 모델 둘", "Gemini Decision 2(79점·120~170ms·출력 $0)와 Nemotron 3.5 Decision(8B·18ms·오픈)."),
        ],
        "note": "RTINGS TV 펌웨어 · RadAIBench 0.86/18.6% · Gemini Decision 2 · Nemotron 3.5 Decision · Gemini Live Duplex · Titanium · 마이크론-애플 · HBM 9%p · 낸드 -8% · 애나의 아카이브 종료 · UFS VH 퀵 · ESPHome 2026.12 · CVE-2026-86990",
        "window": "2026-12-16 06:20 ~ 12-17 06:15 (KST)",
        "cover_alt": "2026년 12월 17일 표지 — 시험대",
    },
    "2026-12-16": {
        "date_iso": "2026-12-16",
        "date_ko": "2026년 12월 16일 수요일",
        "weekday_short": "수",
        "title": "채점",
        "dek": "오픈AI가 비알 추측의 Lean 증명을 올렸고, MIT의 검사는 925개 모듈을 전부 통과시켰다. "
               "그 저장소는 스스로를 unchecked라고 적는다. 같은 날 PCB 벤치마크는 자동 검사 97%·사람 기준 31%를 기록했고, "
               "애플이 답하지 않은 iOS 0-day는 공개됐다. 삼성 UFS 5.0의 숫자는 내부 평가였다.",
        "stats": [("23", "수집 기사"), ("7", "섹션"), ("7", "생성 이미지"), ("5", "원본 이미지")],
        "top3": [
            ("01", "비알 추측 Lean 검증", "925모듈·176,218줄 전부 통과. 논문 증명≠Lean 증명, 저장소는 unchecked, 상금은 미지급."),
            ("02", "삼성 UFS 5.0 CES 혁신상", "10.8/9.5GB/s, 랜덤 읽기 3.4배, 전력 40% 개선, 패키지 16.7% 축소. 전부 내부 평가."),
            ("03", "iOS 0-day hotd0g", "iOS 15.0~27.3 RC. siriactionsd의 검사 누락 하나. 애플 무응답 후 공개, HN 1,310점."),
        ],
        "note": "비알 추측 Lean 검증 · UFS 5.0 CES 혁신상 · iOS 0-day · DeepPCB 97%/31% · IEDM 3D D램 · 엑시노스 UFS SError",
        "window": "2026-12-15 06:20 ~ 12-16 06:09 (KST)",
        "cover_alt": "2026년 12월 16일 표지 — 채점",
    },
    "2026-12-15": {
        "date_iso": "2026-12-15",
        "date_ko": "2026년 12월 15일 화요일",
        "weekday_short": "화",
        "title": "증폭",
        "dek": "OpenAI는 데스크톱을 실시간 영상으로 보며 클릭하는 Skydive를 열어 과제 시간을 11분에서 2분으로 줄였다. "
               "DeepSeek은 병렬 도구 호출로 벽시계를 1.46시간에서 0.97시간으로 당겼다. 그 속도가 어디에 청구되는지도 "
               "같은 날 드러났다 — 25MB 로그 하나가 3시간 반에 287GB를 썼다.",
        "stats": [("24", "수집 기사"), ("7", "섹션"), ("7", "생성 이미지"), ("6", "원본 이미지")],
        "top3": [
            ("01", "OpenAI Skydive", "응답 17×·26×. OSWorld 2.1 과제당 11분→2분. 분당 300클릭. Pro 100은 주 5시간."),
            ("02", "DeepSeek-V4.1-Flash-1214", "552B+196B Engram, MIT. 병렬 도구 호출로 TB4.1 39.2→61.1. 벽시계 1.46h→0.97h."),
            ("03", "안티그래비티 287GB 쓰기", "25MB 로그에 3.5시간 287GB. 40바이트에 2.78MB(약 7만 배). UFS/eMMC에 가혹."),
        ],
        "note": "Skydive · DeepSeek 1214 · 안티그래비티 쓰기 증폭 · HBM4E 3월 양산 · 무커패시터 4F² D램 · Dropbear CVE",
        "window": "2026-12-14 06:20 ~ 12-15 06:09 (KST)",
        "cover_alt": "2026년 12월 15일 표지 — 증폭",
    },
    "2026-12-14": {
        "date_iso": "2026-12-14",
        "date_ko": "2026년 12월 14일 월요일",
        "weekday_short": "월",
        "title": "통과",
        "dek": "두 수학자가 OpenAI의 확장 리만 가설 Lean 증명을 독립 검사해 2,008개 모듈이 전부 통과했다. "
               "GPT-6.3 Astra는 허락을 물어야 할 때 29.3%를 그냥 진행했고, 전자기 펄스 한 번에 EFM32의 "
               "잠금이 열렸다. 시게이트는 내년 HDD 생산량을 다 팔았다.",
        "stats": [("29", "수집 기사"), ("7", "섹션"), ("7", "생성 이미지"), ("6", "원본 이미지")],
        "top3": [
            ("01", "ERH Lean 증명 독립 검사", "1,081모듈·199,784줄. 2,008모듈 리플레이 통과. 5정리 3공리. \"명제의 의미는 별개\"."),
            ("02", "EFM32 전자기 결함 주입", "락 비트를 읽는 순간을 전력 흔적으로 찾아 펄스. 플래시 안 지우고 전체 덤프. HN 185점."),
            ("03", "시게이트 내년 HDD 매진", "14분기 연속 부족. 매출총이익률 20%→60%. 남는 물량은 더 비싸게, \"아직 천장 없다\"."),
        ],
        "note": "ERH Lean 검사 · EFM32 EM-FI · 시게이트 HDD 매진 · 리벨리온 3,000억 · Bienenelfe-Mini · AI Hulud",
        "window": "2026-12-13 06:20 ~ 12-14 06:12 (KST)",
        "cover_alt": "2026년 12월 14일 표지 — 통과",
    },
    "2026-12-13": {
        "date_iso": "2026-12-13",
        "date_ko": "2026년 12월 13일 일요일",
        "weekday_short": "일",
        "title": "원고",
        "dek": "오픈AI는 abc 추측 82쪽과 확장 리만 가설 145쪽을 포함해 원고 12편을 올렸고, 그중 Lean으로 "
               "검사된 것은 42%다. AI 에이전트는 모니터 펌웨어 814개에서 HDCP 개인키 12개를 찾았다. "
               "텍사스 전력망 접속을 신청한 데이터센터 429건 중 286건은 아직 고객이 없다.",
        "stats": [("27", "수집 기사"), ("7", "섹션"), ("7", "생성 이미지"), ("8", "원본 이미지")],
        "top3": [
            ("01", "OpenAI, abc·확장 리만 원고", "원고 748편·379패밀리. Lean 형식화 42%. abc 82쪽, ERH 145쪽. 외부 인증 0건."),
            ("02", "HDCP 2.x 키 12개", "814개 펌웨어·303개 모델·31개 브랜드. 삼성 71·LG 68. 폐기 목록 등록 0건."),
            ("03", "텍사스 429건 중 286건 고객 없음", "ERCOT 첫 배치 감사. 우드매킨지 \"신청 전력 3분의 2는 실현 안 된다\"."),
        ],
        "note": "OpenAI 수학 원고 · HDCP 2.x 키 · ERCOT 환상 프로젝트 · IEDM D램 · z낸드-O·HBF · Matter 1.6.1",
        "window": "2026-12-12 06:20 ~ 12-13 06:07 (KST)",
        "cover_alt": "2026년 12월 13일 표지 — 원고",
    },
    "2026-12-12": {
        "date_iso": "2026-12-12",
        "date_ko": "2026년 12월 12일 토요일",
        "weekday_short": "토",
        "title": "청구서",
        "dek": "GPT-6.3 Astra는 과제당 4.40달러로 같은 일을 해냈고, 같은 날 코스피는 AI 부채 때문에 "
               "5.36% 무너졌다. 하루 800만 번 내려받힌 orjson은 패치 없이 청구서를 보냈고, 홈어시스턴트는 "
               "원격 접속을 껐다. 메릴랜드는 AI 기반 사이버 사고로 비상사태를 선언했다.",
        "stats": [("26", "수집 기사"), ("7", "섹션"), ("6", "생성 이미지"), ("8", "원본 이미지")],
        "top3": [
            ("01", "GPT-6.3 Astra", "Terminal-Bench 4.1 67.3%, 과제당 4.40달러. Fable 5.2는 49.98달러. 소리·영상 직접 이해."),
            ("02", "orjson 미패치 취약점", "하루 800만 다운로드. HA·ESPHome 긴급 패치, Nabu Casa 원격 접속 차단."),
            ("03", "코스피 -5.36%", "5,064.32. 삼성 -5.89%·SK하이닉스 -8.12%. 방아쇠는 AI 인프라 자금 조달."),
        ],
        "note": "GPT-6.3 Astra · orjson · 코스피 급락 · HBM 3분기 점유율 · IEDM 강유전체 낸드 · RISC-V ISO",
        "window": "2026-12-11 06:00 ~ 12-12 06:10 (KST)",
        "cover_alt": "2026년 12월 12일 표지 — 청구서",
    },
    "2026-12-11": {
        "date_iso": "2026-12-11",
        "date_ko": "2026년 12월 11일 금요일",
        "weekday_short": "금",
        "title": "벽의 위치",
        "dek": "구글 와이파이 6대를 되살린 것은 서명 우회가 아니라 사라진 flashrom이었다. 같은 날 AaOS는 "
               "에이전트를 링 3으로 내리고, GitLab은 이슈 페이지에 보이지 않는 지시문을 심었고, Cloudflare는 "
               "벨기에에서 1.1.1.1을 뺀다. 삼성은 500단 낸드를, 브로드컴은 223억 달러의 AI 매출을 내놨다.",
        "stats": [("27", "수집 기사"), ("7", "섹션"), ("5", "생성 이미지"), ("6", "원본 이미지")],
        "top3": [
            ("01", "삼성 500단 낸드", "1.5Tb·6.8Gbps/pin. 2027년 상용화, ISSCC 무대. 경쟁사는 321~400단."),
            ("02", "GitLab의 숨은 지시문", "19.2+ 이슈 페이지의 display:none 블록. 끄는 스위치가 없다."),
            ("03", "브로드컴 AI +245%", "223억 달러. HBM 수요가 GPU에서 빅테크 ASIC으로 옮겨간다."),
        ],
        "note": "삼성 500단 낸드 · GitLab 프롬프트 인젝션 · 브로드컴 HBM · AaOS · AlphaFold Kinome · V9",
        "window": "2026-12-10 06:10 ~ 12-11 06:06 (KST)",
        "cover_alt": "2026년 12월 11일 표지 — 벽의 위치",
    },
    "2026-12-10": {
        "date_iso": "2026-12-10",
        "date_ko": "2026년 12월 10일 목요일",
        "weekday_short": "목",
        "title": "값이 먼저 꺾였다",
        "dek": "낸드 현물가 한 주에 20.46% 폭락, 계약가도 2년 만에 첫 하락. 같은 날 HBM4는 두 배가 됐다. "
               "구글은 러스트 검증기 Anneal을, 웨이트 스페이스 랩스는 모델의 모델 Theta를, 영국 AISI는 "
               "오픈웨이트 Kimi K3.1 Pro의 프런티어급 사이버 능력을 내놨다.",
        "stats": [("25", "수집 기사"), ("7", "섹션"), ("5", "생성 이미지"), ("14", "원본 이미지")],
        "top3": [
            ("01", "낸드 현물가 -20.46%", "계약가도 2년 만에 첫 하락. 범용은 꺾이고 HBM4는 두 배."),
            ("02", "구글 Anneal", "러스트를 린 4로 검증하고 '영수증'을 발행한다. HN 715점."),
            ("03", "Kimi K3.1 Pro = 미토스 5", "AISI 새 사이버 레인지에서 오픈웨이트 첫 동급. 공격 1회 42달러."),
        ],
        "note": "낸드 현물가 -20.46% · 구글 Anneal · Kimi K3.1 Pro · Solar Mini 4.5 · Theta",
        "window": "2026-12-09 06:10 ~ 12-10 06:06 (KST)",
        "cover_alt": "2026년 12월 10일 표지 — 값이 먼저 꺾였다",
    },
}

ORDER = ["2026-12-22", "2026-12-21", "2026-12-20", "2026-12-19", "2026-12-18", "2026-12-17", "2026-12-16", "2026-12-15", "2026-12-14", "2026-12-13", "2026-12-12", "2026-12-11", "2026-12-10"]

# style.css 캐시 버전(내용 해시) — GitHub Pages가 CSS를 캐시해도 새 테마가 바로 보이게 한다.
STYLE_VER = ""

THEME_HEAD = """<meta name="color-scheme" content="only light">
<script>
  /* 첫 페인트 전 테마 적용: 밝게(기본)·어둡게·시스템. 깜빡임 없이 data-theme/data-mode와 color-scheme을 맞춘다. */
  (function () {
    var MODES = ['light', 'dark', 'system'], v = 'light';
    try { var s = localStorage.getItem('brief_theme'); if (MODES.indexOf(s) >= 0) v = s; } catch (e) {}
    var root = document.documentElement;
    root.setAttribute('data-theme', v);
    var dark = v === 'dark' || (v === 'system' && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
    root.setAttribute('data-mode', dark ? 'dark' : 'light');
    var cs = document.querySelector('meta[name="color-scheme"]');
    if (cs) cs.setAttribute('content', v === 'dark' ? 'only dark' : (v === 'system' ? 'light dark' : 'only light'));
  })();
</script>"""

THEME_BUTTON = """<button id="themeBtn" class="theme-toggle" type="button" data-mode="light" aria-label="테마: 밝게 (누르면 어둡게)" title="테마: 밝게 (누르면 어둡게)"><span class="tt-icon">☀️</span><span class="tt-label">밝게</span></button>"""

THEME_JS = """<script>
(function () {
  var KEY = 'brief_theme', MODES = ['light', 'dark', 'system'];
  var ICON = { light: '☀️', dark: '🌙', system: '⚙️' };
  var LABEL = { light: '밝게', dark: '어둡게', system: '시스템' };
  var NEXT = { light: 'dark', dark: 'system', system: 'light' };
  var root = document.documentElement;
  var btn = document.getElementById('themeBtn');
  if (!btn) return;
  var icon = btn.querySelector('.tt-icon'), label = btn.querySelector('.tt-label');
  var meta = document.querySelector('meta[name="theme-color"]');
  var mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  function mode() { var v = root.getAttribute('data-theme'); return MODES.indexOf(v) >= 0 ? v : 'light'; }
  function paint() {
    var m = mode();
    var dark = m === 'dark' || (m === 'system' && !!mq && mq.matches);
    root.setAttribute('data-mode', dark ? 'dark' : 'light');
    var cs = document.querySelector('meta[name="color-scheme"]');
    if (cs) cs.setAttribute('content', m === 'dark' ? 'only dark' : (m === 'system' ? 'light dark' : 'only light'));
    icon.textContent = ICON[m];
    label.textContent = LABEL[m];
    btn.setAttribute('data-mode', m);
    var t = '테마: ' + LABEL[m] + ' (누르면 ' + LABEL[NEXT[m]] + ')';
    btn.setAttribute('aria-label', t);
    btn.title = t;
    if (meta) meta.setAttribute('content', dark ? '#11161c' : '#f7f4ee');
  }
  btn.addEventListener('click', function () {
    var next = NEXT[mode()];
    root.setAttribute('data-theme', next);
    try { localStorage.setItem(KEY, next); } catch (e) {}
    paint();
  });
  if (mq) {
    var onChange = function () { if (mode() === 'system') paint(); };
    if (mq.addEventListener) mq.addEventListener('change', onChange);
    else if (mq.addListener) mq.addListener(onChange);
  }
  paint();
})();
</script>"""


def slug(text: str) -> str:
    t = re.sub(r"[^\w\s가-힣-]", "", text).strip()
    return re.sub(r"\s+", "-", t)


def issue_body(date_iso: str) -> str:
    raw = open(os.path.join(MD_DIR, f"{date_iso}.md"), encoding="utf-8").read()
    lines = raw.split("\n")
    body_lines = []
    skipped_cover = False
    for i, line in enumerate(lines):
        if i == 0 and line.startswith("# "):
            continue
        if not skipped_cover and line.startswith("![표지]("):
            skipped_cover = True
            continue
        body_lines.append(line)
    md = "\n".join(body_lines)
    md = md.replace("](assets/", "](../assets/")

    md = re.sub(r"<callout>\s*", '<div class="callout" markdown="1">\n', md)
    md = md.replace("</callout>", "\n</div>")
    md = md.replace("\n---\n", '\n\n<div class="rule"></div>\n\n')

    html_body = markdown.markdown(
        md, extensions=["tables", "md_in_html", "attr_list", "sane_lists"]
    )

    toc = []

    def h2(m):
        text = m.group(1)
        plain = re.sub(r"<[^>]+>", "", text)
        sid = slug(plain)
        toc.append((sid, plain))
        return f'<h2 id="{sid}">{text}</h2>'

    html_body = re.sub(r"<h2>(.*?)</h2>", h2, html_body, flags=re.S)
    toc_html = "\n".join(
        f'<li><a href="#{sid}">{html.escape(name)}</a></li>' for sid, name in toc
    )
    return html_body, toc_html


def build_issue_html(date_iso: str) -> str:
    meta = ISSUES[date_iso]
    html_body, toc_html = issue_body(date_iso)
    cover = f"../assets/{date_iso}-cover.jpg"

    idx = ORDER.index(date_iso)
    newer = ORDER[idx - 1] if idx > 0 else None
    older = ORDER[idx + 1] if idx + 1 < len(ORDER) else None
    nav_links = ['<a class="back" href="../">← 지난 호 · 목록</a>']
    if newer:
        nav_links.append(f'<a class="issue-next" href="{newer}.html">{newer} →</a>')
    elif older:
        nav_links.append(f'<a class="issue-next" href="{older}.html">← {older}</a>')

    return f"""<!doctype html>
<html lang="ko" data-wide>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f7f4ee">
{THEME_HEAD}
<title>{meta['title']} — THE DAILY BRIEF · {date_iso}</title>
<meta name="description" content="{html.escape(meta['dek'])}">
<meta property="og:title" content="{meta['title']} — THE DAILY BRIEF">
<meta property="og:description" content="{html.escape(meta['dek'])}">
<meta property="og:image" content="{cover}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;600;900&family=Noto+Sans+KR:wght@300;400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/style.css?v={STYLE_VER}">
</head>
<body>
<div class="progress" aria-hidden="true"></div>
{THEME_BUTTON}
<header class="hero">
  <div class="hero-inner">
    <div class="masthead">
      <span class="mast-logo">THE DAILY BRIEF</span>
      <span class="mast-sub">AI · IT · 펌웨어 / 매일 아침</span>
    </div>
    <div class="hero-grid">
      <div class="hero-copy">
        <p class="kicker">{meta['date_ko']} · 제 {date_iso} 호</p>
        <h1>{meta['title']}</h1>
        <p class="dek">{meta['dek']}</p>
        <ul class="stat-row">
          {''.join(f'<li><b>{v}</b><span>{k}</span></li>' for v, k in meta['stats'])}
        </ul>
      </div>
      <figure class="hero-cover">
        <img src="{cover}" alt="{meta['cover_alt']}">
      </figure>
    </div>
  </div>
</header>

<nav class="issue-nav">
  {''.join(nav_links)}
  <span class="issue-nav-date">{date_iso}</span>
</nav>

<main class="layout">
  <aside class="sidebar">
    <p class="sidebar-title">이 번호</p>
    <ol class="toc">
      {toc_html}
    </ol>
    <div class="top3">
      <p class="sidebar-title">TOP 3</p>
      {''.join(f'<div class="top3-item"><span>{n}</span><div><b>{t}</b><p>{d}</p></div></div>' for n, t, d in meta['top3'])}
    </div>
  </aside>
  <article class="issue">
    {html_body}
    <footer class="issue-foot">
      <p>THE DAILY BRIEF · {meta['date_ko']} · 수집 구간 {meta['window']}</p>
      <p><a href="../">목록으로</a> · <a href="https://github.com/angmuni/IT_Insights_Daily_Briefing">GitHub 저장소</a></p>
    </footer>
  </article>
</main>
<script>
const bar = document.querySelector('.progress');
addEventListener('scroll', () => {{
  const h = document.documentElement;
  const p = h.scrollTop / (h.scrollHeight - h.clientHeight || 1);
  bar.style.transform = `scaleX(${{p}})`;
}}, {{passive: true}});
</script>
{THEME_JS}
</body>
</html>
"""


def build_index_html() -> str:
    latest = ISSUES[LATEST]
    archive = "\n".join(
        f"""      <li>
        <a href="issues/{d}.html">
          <span class="date">{d[5:7]}.{d[8:10]} <em>{ISSUES[d]['weekday_short']}</em></span>
          <span class="headline">{ISSUES[d]['title']}</span>
          <span class="note">{ISSUES[d]['note']}</span>
        </a>
      </li>"""
        for d in ORDER
    )
    return f"""<!doctype html>
<html lang="ko" data-wide>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f7f4ee">
{THEME_HEAD}
<title>THE DAILY BRIEF — AI·IT 매거진</title>
<meta name="description" content="매일 아침 AI·IT·펌웨어 뉴스를 잡지처럼 정리하는 웹 매거진.">
<meta property="og:title" content="THE DAILY BRIEF — AI·IT 매거진">
<meta property="og:image" content="assets/{LATEST}-cover.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;600;900&family=Noto+Sans+KR:wght@300;400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css?v={STYLE_VER}">
</head>
<body class="home">
{THEME_BUTTON}
<header class="hero home-hero">
  <div class="hero-inner">
    <div class="masthead">
      <span class="mast-logo">THE DAILY BRIEF</span>
      <span class="mast-sub">AI · IT · 펌웨어 / 매일 아침</span>
    </div>
    <div class="hero-grid">
      <div class="hero-copy">
        <p class="kicker">최신호 · {latest['date_ko']}</p>
        <h1>{latest['title']}</h1>
        <p class="dek">{latest['dek']}</p>
        <p class="cta"><a class="button" href="issues/{LATEST}.html">이 번호 읽기 →</a></p>
      </div>
      <figure class="hero-cover">
        <a href="issues/{LATEST}.html"><img src="assets/{LATEST}-cover.jpg" alt="{latest['cover_alt']}"></a>
      </figure>
    </div>
  </div>
</header>

<main class="layout home-layout">
  <section class="home-main">
    <h2>2026년 12월</h2>
    <ul class="archive">
{archive}
    </ul>
    <p class="archive-empty">이 저장소는 2026년 12월 10일부터 시작합니다. 매일 아침 06:20(KST)에 새 호가 올라옵니다.</p>
  </section>
  <aside class="home-side">
    <div class="about">
      <p class="sidebar-title">이 매거진은</p>
      <p>지난 24시간의 AI·IT 뉴스를 <b>7개 섹션</b>으로 나눠, 표지 기사와 톱 3, 섹션별 리드문·인용구·원문 링크로 정리합니다. 펌웨어·스토리지·IoT는 별도 섹션으로 다룹니다.</p>
      <p class="small">매일 06:20 KST · <a href="https://github.com/angmuni/IT_Insights_Daily_Briefing">소스</a></p>
    </div>
    <div class="top3">
      <p class="sidebar-title">오늘의 TOP 3</p>
      {''.join(f'<div class="top3-item"><span>{n}</span><div><b>{t}</b><p>{d}</p></div></div>' for n, t, d in latest['top3'])}
    </div>
  </aside>
</main>
<footer class="site-foot">
  <p>THE DAILY BRIEF · 매일 아침 AI·IT 브리핑 · GitHub Pages</p>
</footer>
{THEME_JS}
</body>
</html>
"""


def main() -> None:
    global STYLE_VER
    os.makedirs(os.path.join(DOCS, "issues"), exist_ok=True)
    os.makedirs(ASSETS, exist_ok=True)
    for name in os.listdir(SRC_ASSETS):
        shutil.copy2(os.path.join(SRC_ASSETS, name), os.path.join(ASSETS, name))
    with open(os.path.join(ASSETS, "style.css"), "rb") as f:
        STYLE_VER = hashlib.md5(f.read()).hexdigest()[:8]
    for d in ORDER:
        open(os.path.join(DOCS, "issues", f"{d}.html"), "w", encoding="utf-8").write(
            build_issue_html(d)
        )
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(build_index_html())
    print("built docs/index.html and", ", ".join(f"docs/issues/{d}.html" for d in ORDER))


if __name__ == "__main__":
    main()
