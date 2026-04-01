import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="모의 피싱 대응 실습",
    page_icon="📧",
    layout="wide"
)

# ------------------------------------------------------------
# 0. 공통 선택지
# ------------------------------------------------------------
ALL_POSSIBLE_FLAGS = [
    "긴급성 과도한 강조",
    "발신자 주소가 공식 도메인과 다름",
    "URL이 공식 사이트처럼 보이지만 실제 도메인이 다름",
    "HTTP 사용 또는 보안 연결 미흡",
    "첨부파일 실행 유도",
    "상사/기관 사칭 가능성",
    "결제·계정정지 등 불안 심리 자극",
    "문장/표현이 어색하거나 비정상적",
    "뚜렷한 이상 징후 없음"
]

SAFE_ACTIONS = [    
    "정상 메일로 보고 참고만 함"
]

PHISHING_ACTIONS = [
    "클릭하지 않고 신고",
    "공식 채널로 별도 확인",
    "공식 홈페이지에서 직접 확인",
    "삭제 후 보안 담당자 문의"
]

ALL_ACTIONS = PHISHING_ACTIONS + SAFE_ACTIONS + [
    "바로 링크 클릭 후 로그인"
]

# ------------------------------------------------------------
# 1. 실습용 이메일 데이터
#    - explanation_flags: 해설용
#    - scoring_flags: 채점용 (반드시 화면 선택지와 동일 문구)
# ------------------------------------------------------------
EMAILS = [
    {
        "id": 1,
        "subject": "[긴급] 계정 비밀번호 만료 예정 안내",
        "from_name": "IT 운영팀",
        "from_email": "security-update@it-helpdesk-alert.com",
        "to": "student@univ.ac.kr",
        "date": "2026-03-25 09:10",
        "body": """
안녕하세요.

귀하의 계정 비밀번호가 오늘 만료될 예정입니다.
계정 잠금을 방지하려면 아래 링크에서 즉시 비밀번호를 재설정해 주십시오.

http://univ-password-reset-secure.com/login

24시간 내 조치하지 않으면 계정이 비활성화됩니다.

감사합니다.
IT 운영팀
        """.strip(),
        "links": [
            "http://univ-password-reset-secure.com/login"
        ],
        "attachments": [],
        "label": "phishing",
        "explanation_flags": [
            "긴급성 과도한 강조",
            "학교 공식 메일처럼 보이지만 실제 도메인이 학교 공식 도메인이 아님",
            "HTTP 링크 사용으로 보안 연결이 미흡함",
            "계정 비활성화 위협으로 즉시 행동을 유도함"
        ],
        "scoring_flags": [
            "긴급성 과도한 강조",
            "발신자 주소가 공식 도메인과 다름",
            "URL이 공식 사이트처럼 보이지만 실제 도메인이 다름",
            "HTTP 사용 또는 보안 연결 미흡",
            "결제·계정정지 등 불안 심리 자극"
        ],
        "recommended_action": "링크를 클릭하지 말고, 학교 공식 홈페이지나 공식 연락처로 별도 확인 후 보안 담당자에게 신고"
    },
    {
        "id": 2,
        "subject": "학사일정 변경 안내",
        "from_name": "교무처",
        "from_email": "notice@univ.ac.kr",
        "to": "student@univ.ac.kr",
        "date": "2026-03-24 14:20",
        "body": """
안녕하세요.

다음 주 학사일정 일부가 변경되어 안내드립니다.
자세한 내용은 학교 홈페이지 공지사항을 확인해 주시기 바랍니다.

https://www.univ.ac.kr/notice

감사합니다.
교무처
        """.strip(),
        "links": [
            "https://www.univ.ac.kr/notice"
        ],
        "attachments": [],
        "label": "safe",
        "explanation_flags": [],
        "scoring_flags": [],
        "recommended_action": "정상 이메일로 판단 가능하나, 실제 확인은 공식 홈페이지에서 직접 접속하는 습관 유지"
    },
    {
        "id": 3,
        "subject": "[결제 확인 필요] 카드 승인 오류",
        "from_name": "PayCenter",
        "from_email": "billing@paycenter-support.net",
        "to": "student@univ.ac.kr",
        "date": "2026-03-23 18:40",
        "body": """
고객님, 안녕하세요.

최근 결제 승인 과정에서 오류가 발생했습니다.
아래 첨부된 HTML 문서를 열어 본인 확인을 완료해 주십시오.

첨부파일: payment_verify.html

미확인 시 자동 청구가 진행될 수 있습니다.

감사합니다.
        """.strip(),
        "links": [],
        "attachments": ["payment_verify.html"],
        "label": "phishing",
        "explanation_flags": [
            "HTML 첨부파일 실행 유도",
            "생소한 결제 관련 도메인 사용",
            "결제 문제를 빌미로 불안 심리를 자극함",
            "공식 결제 서비스 여부가 불분명함"
        ],
        "scoring_flags": [
            "발신자 주소가 공식 도메인과 다름",
            "첨부파일 실행 유도",
            "결제·계정정지 등 불안 심리 자극"
        ],
        "recommended_action": "첨부파일을 열지 말고, 실제 카드사/결제사 앱 또는 공식 웹사이트에서 직접 확인"
    },
    {
        "id": 4,
        "subject": "택배 배송 지연 안내",
        "from_name": "대한물류",
        "from_email": "no-reply@delivery.co.kr",
        "to": "student@univ.ac.kr",
        "date": "2026-03-22 11:05",
        "body": """
안녕하세요.

고객님의 택배가 물류량 증가로 인해 하루 지연될 예정입니다.
자세한 배송조회는 아래 공식 페이지를 이용해 주세요.

https://delivery.co.kr/track

감사합니다.
        """.strip(),
        "links": [
            "https://delivery.co.kr/track"
        ],
        "attachments": [],
        "label": "safe",
        "explanation_flags": [],
        "scoring_flags": [],
        "recommended_action": "정상으로 볼 수 있으나, 주문한 택배가 맞는지 주문 내역과 함께 교차 확인"
    },
    {
        "id": 5,
        "subject": "사무실 공유문서 확인 요청",
        "from_name": "김부장",
        "from_email": "manager.office.share@gmail.com",
        "to": "student@univ.ac.kr",
        "date": "2026-03-25 08:15",
        "body": """
지금 회의 전에 이 문서 먼저 확인해 주세요.
아래 링크에서 로그인하면 문서가 열립니다.

https://docs-google-auth-verify.com/open?id=2931

빠르게 확인 부탁합니다.
        """.strip(),
        "links": [
            "https://docs-google-auth-verify.com/open?id=2931"
        ],
        "attachments": [],
        "label": "phishing",
        "explanation_flags": [
            "상사 사칭 가능성이 있음",
            "개인 Gmail 계정을 업무 메일처럼 사용함",
            "Google 문서처럼 보이지만 공식 Google 도메인이 아님",
            "서둘러 확인하라는 압박이 있음"
        ],
        "scoring_flags": [
            "긴급성 과도한 강조",
            "발신자 주소가 공식 도메인과 다름",
            "URL이 공식 사이트처럼 보이지만 실제 도메인이 다름",
            "상사/기관 사칭 가능성"
        ],
        "recommended_action": "직접 회신하거나 메신저/전화로 발신자 확인, 링크 클릭 금지"
    },
    {
        "id": 6,
        "subject": "도서관 좌석 예약 완료",
        "from_name": "중앙도서관",
        "from_email": "library@univ.ac.kr",
        "to": "student@univ.ac.kr",
        "date": "2026-03-25 07:50",
        "body": """
안녕하세요.

도서관 열람실 좌석 예약이 완료되었습니다.
예약 정보는 아래 페이지에서 확인할 수 있습니다.

https://library.univ.ac.kr/reservation

감사합니다.
        """.strip(),
        "links": [
            "https://library.univ.ac.kr/reservation"
        ],
        "attachments": [],
        "label": "safe",
        "explanation_flags": [],
        "scoring_flags": [],
        "recommended_action": "정상 이메일로 보이나, 직접 즐겨찾기한 학교 서비스로 확인하는 습관 권장"
    },
]

# ------------------------------------------------------------
# 2. 세션 상태 초기화
# ------------------------------------------------------------
if "current_email_id" not in st.session_state:
    st.session_state.current_email_id = EMAILS[0]["id"]

if "answers" not in st.session_state:
    st.session_state.answers = {}

if "show_result" not in st.session_state:
    st.session_state.show_result = False

# ------------------------------------------------------------
# 3. 유틸 함수
# ------------------------------------------------------------
def get_email_by_id(email_id: int):
    for email in EMAILS:
        if email["id"] == email_id:
            return email
    return None


def classification_text(label: str) -> str:
    return "피싱/악성 의심" if label == "phishing" else "정상 가능성 높음"


def classification_emoji(label: str) -> str:
    return "🚨" if label == "phishing" else "✅"


def get_default_answer(email_id: int):
    return st.session_state.answers.get(email_id, {
        "classification": "safe",
        "checked_flags": [],
        "response_action": "공식 홈페이지에서 직접 확인",
        "memo": "",
        "submitted": False
    })


def calculate_score():
    total = 0
    max_total = 0
    details = []

    for email in EMAILS:
        max_total += 10
        answer = st.session_state.answers.get(email["id"])
        score = 0

        if answer and answer.get("submitted"):
            # 1) 분류 정답 5점
            if answer.get("classification") == email["label"]:
                score += 5

            # 2) 의심 요소 3점
            checked_flags = set(answer.get("checked_flags", []))
            correct_flags = set(email.get("scoring_flags", []))

            if email["label"] == "phishing":
                # 피싱 메일은 "정답 플래그를 얼마나 정확히 골랐는가"로 채점
                if correct_flags:
                    matched = len(checked_flags & correct_flags)
                    wrong = len(checked_flags - correct_flags)

                    # 부분점수 방식 + 오답 패널티
                    ratio = matched / len(correct_flags)
                    raw_flag_score = 3 * ratio
                    penalty = 0.5 * wrong
                    flag_score = max(0, min(3, raw_flag_score - penalty))
                    score += round(flag_score)
            else:
                # 정상 메일은 불필요한 red flag를 선택하지 않아야 함
                if checked_flags == set():
                    score += 3
                elif checked_flags == {"뚜렷한 이상 징후 없음"}:
                    score += 3
                elif len(checked_flags) == 1 and "뚜렷한 이상 징후 없음" not in checked_flags:
                    score += 1

            # 3) 대응 선택 2점
            response_action = answer.get("response_action", "")
            if email["label"] == "phishing":
                if response_action in PHISHING_ACTIONS:
                    score += 2
            else:
                if response_action in SAFE_ACTIONS:
                    score += 2

        details.append({
            "id": email["id"],
            "subject": email["subject"],
            "score": score,
            "max_score": 10
        })
        total += score

    return total, max_total, details


def reset_current_answer(email_id: int):
    st.session_state.answers[email_id] = {
        "classification": "safe",
        "checked_flags": [],
        "response_action": "공식 홈페이지에서 직접 확인",
        "memo": "",
        "submitted": False
    }

# ------------------------------------------------------------
# 4. 사이드바
# ------------------------------------------------------------
st.sidebar.title("실습 메뉴")
st.sidebar.markdown("**모의 피싱 대응 · 악성 이메일 식별 훈련**")

if st.sidebar.button("전체 결과 보기"):
    st.session_state.show_result = True

if st.sidebar.button("결과 숨기기"):
    st.session_state.show_result = False

st.sidebar.markdown("---")
st.sidebar.subheader("이메일 목록")

for email in EMAILS:
    user_answer = st.session_state.answers.get(email["id"], {})
    submitted = user_answer.get("submitted", False)
    icon = "📝" if submitted else "📩"

    if st.sidebar.button(f"{icon} {email['id']}. {email['subject']}", key=f"email_btn_{email['id']}"):
        st.session_state.current_email_id = email["id"]
        st.session_state.show_result = False

st.sidebar.markdown("---")
if st.sidebar.button("전체 답안 초기화"):
    st.session_state.answers = {}
    st.session_state.show_result = False
    st.rerun()

# ------------------------------------------------------------
# 5. 메인 헤더
# ------------------------------------------------------------
st.title("PC 기반 모의 피싱 대응 실습 프로그램")
st.caption("이 프로그램은 교육용 시뮬레이션입니다. 실제 링크 접속이나 실제 계정 입력은 수행하지 않습니다.")

col_info1, col_info2, col_info3 = st.columns(3)
with col_info1:
    st.metric("실습 이메일 수", len(EMAILS))
with col_info2:
    submitted_count = sum(
        1 for e in EMAILS
        if st.session_state.answers.get(e["id"], {}).get("submitted", False)
    )
    st.metric("제출 완료", submitted_count)
with col_info3:
    progress = int((submitted_count / len(EMAILS)) * 100)
    st.metric("진행률", f"{progress}%")

st.markdown("---")

# ------------------------------------------------------------
# 6. 전체 결과 보기
# ------------------------------------------------------------
if st.session_state.show_result:
    total, max_total, details = calculate_score()
    st.subheader("실습 결과")
    st.success(f"총점: {total} / {max_total}")

    if max_total > 0:
        percent = round((total / max_total) * 100, 1)
        st.info(f"정답률: {percent}%")

    st.markdown("### 이메일별 결과")
    for d in details:
        st.write(f"- {d['id']}번 | {d['subject']} | {d['score']} / {d['max_score']}점")

    st.markdown("---")
    st.markdown("### 정답 및 해설")

    for email in EMAILS:
        answer = st.session_state.answers.get(email["id"], {})
        st.markdown(f"#### {email['id']}. {email['subject']}")
        st.write(f"**정답 분류:** {classification_emoji(email['label'])} {classification_text(email['label'])}")

        if email["explanation_flags"]:
            st.write("**주요 의심 요소(해설):**")
            for flag in email["explanation_flags"]:
                st.write(f"- {flag}")
        else:
            st.write("**주요 의심 요소(해설):** 뚜렷한 이상 징후 없음")

        if email["scoring_flags"]:
            st.write("**채점 기준상 정답 선택지:**")
            for flag in email["scoring_flags"]:
                st.write(f"- {flag}")
        else:
            st.write("**채점 기준상 정답 선택지:** 없음")

        st.write(f"**권장 대응:** {email['recommended_action']}")

        if answer.get("submitted"):
            user_class = answer.get("classification", "-")
            user_flags = answer.get("checked_flags", [])
            user_action = answer.get("response_action", "-")

            st.write(f"**내 분류:** {user_class}")
            st.write(f"**내가 선택한 의심 요소:** {', '.join(user_flags) if user_flags else '없음'}")
            st.write(f"**내 대응 선택:** {user_action}")
        else:
            st.write("**내 답안:** 미제출")

        st.markdown("---")

    st.stop()

# ------------------------------------------------------------
# 7. 선택된 이메일 표시
# ------------------------------------------------------------
current_email = get_email_by_id(st.session_state.current_email_id)

if current_email is None:
    st.error("이메일을 찾을 수 없습니다.")
    st.stop()

answer_state = get_default_answer(current_email["id"])

st.subheader(f"이메일 {current_email['id']}번 분석")

left_col, right_col = st.columns([1.1, 1])

with left_col:
    st.markdown("### 이메일 내용")
    st.markdown(
        f"""
**제목:** {current_email['subject']}  
**보낸 사람:** {current_email['from_name']}  
**이메일 주소:** `{current_email['from_email']}`  
**받는 사람:** `{current_email['to']}`  
**수신 시각:** {current_email['date']}  
        """
    )

    st.markdown("**본문**")
    st.text_area(
        label="본문 보기",
        value=current_email["body"],
        height=260,
        disabled=True,
        key=f"body_view_{current_email['id']}"
    )

    st.markdown("**링크**")
    if current_email["links"]:
        for link in current_email["links"]:
            st.code(link, language=None)
    else:
        st.write("없음")

    st.markdown("**첨부파일**")
    if current_email["attachments"]:
        for attachment in current_email["attachments"]:
            st.code(attachment, language=None)
    else:
        st.write("없음")

with right_col:
    st.markdown("### 분석 및 대응 작성")

    classification = st.radio(
        "1) 이 이메일을 어떻게 판단하겠습니까?",
        options=["safe", "phishing"],
        format_func=lambda x: "정상 가능성 높음" if x == "safe" else "피싱/악성 의심",
        index=0 if answer_state["classification"] == "safe" else 1,
        key=f"classification_{current_email['id']}"
    )

    checked_flags = st.multiselect(
        "2) 의심 요소를 모두 선택해 보세요",
        options=ALL_POSSIBLE_FLAGS,
        default=answer_state["checked_flags"],
        key=f"flags_{current_email['id']}"
    )

    response_action = st.selectbox(
        "3) 가장 적절한 대응은 무엇입니까?",
        options=ALL_ACTIONS,
        index=ALL_ACTIONS.index(answer_state["response_action"]),
        key=f"action_{current_email['id']}"
    )

    memo = st.text_area(
        "4) 판단 근거를 간단히 작성해 보세요",
        value=answer_state["memo"],
        placeholder="예: 발신자 도메인이 공식 학교 도메인이 아니고, 긴급하게 비밀번호 변경을 유도하므로 피싱으로 판단함.",
        key=f"memo_{current_email['id']}",
        height=120
    )

    col_a, col_b = st.columns(2)

    with col_a:
        if st.button("답안 제출", use_container_width=True):
            st.session_state.answers[current_email["id"]] = {
                "classification": classification,
                "checked_flags": checked_flags,
                "response_action": response_action,
                "memo": memo,
                "submitted": True,
                "submitted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            st.success("답안이 저장되었습니다.")

    with col_b:
        if st.button("현재 답안 초기화", use_container_width=True):
            reset_current_answer(current_email["id"])
            st.rerun()

    st.markdown("---")

    if st.session_state.answers.get(current_email["id"], {}).get("submitted", False):
        submitted_answer = st.session_state.answers[current_email["id"]]
        st.markdown("### 내 제출 내용")
        st.write(f"**분류:** {submitted_answer.get('classification')}")
        st.write(f"**의심 요소:** {', '.join(submitted_answer.get('checked_flags', [])) if submitted_answer.get('checked_flags') else '없음'}")
        st.write(f"**대응:** {submitted_answer.get('response_action')}")
        st.write(f"**메모:** {submitted_answer.get('memo') if submitted_answer.get('memo') else '없음'}")
        st.caption(f"저장 시각: {submitted_answer.get('submitted_at', '-')}")

# ------------------------------------------------------------
# 8. 하단 안내
# ------------------------------------------------------------
st.markdown("---")
st.markdown("### 실습 포인트")
st.write(
    """
1. 보낸 사람 이름이 아니라 **실제 이메일 주소**를 확인합니다.  
2. 링크 텍스트가 아니라 **실제 도메인**을 확인합니다.  
3. **긴급·위협·보상**을 내세우며 즉시 행동을 요구하는지 봅니다.  
4. `.html`, `.zip`, `.exe` 같은 **첨부파일 실행 유도**를 경계합니다.  
5. 실제 확인이 필요하면 메일 속 링크가 아니라 **공식 홈페이지/앱/전화**로 별도 확인합니다.
    """
)
