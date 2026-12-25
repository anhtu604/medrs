from medical_research_skills_vn.routing import RoutingRequest, route_request
import pytest


def test_old_skill_name_routes_through_co_van_without_alias():
    legacy_map = {
        "dieu-phoi-luan-van": {
            "canonical": "viet-ban-thao-y-hoc",
            "mode": "thesis",
        }
    }
    decision = route_request(
        RoutingRequest(text="dieu-phoi-luan-van"),
        legacy_map,
        active_skills={"medrs", "ho-so-nghien-cuu"},
    )
    assert decision.entrypoint == "medrs"
    assert decision.canonical == "viet-ban-thao-y-hoc"
    assert decision.mode == "thesis"
    assert decision.availability == "NOT_IN_ACTIVE_SLICE"


def test_self_review_request_routes_to_pre_submission_review():
    decision = route_request(
        RoutingRequest(text="Tự phản biện bản thảo giúp tôi trước khi gửi"),
        {},
        active_skills={"medrs", "tu-phan-bien", "phan-bien-va-chinh-sua"},
    )
    assert decision.canonical == "tu-phan-bien"
    assert decision.mode == "pre-submission-review"


def test_reporting_guideline_request_routes_to_guideline_skill():
    decision = route_request(
        RoutingRequest(text="Đối chiếu bản thảo với STROBE giúp tôi"),
        {},
        active_skills={"medrs", "kiem-chuan-bao-cao"},
    )
    assert decision.canonical == "kiem-chuan-bao-cao"
    assert decision.mode == "guideline-compliance"


def test_everyday_use_of_the_word_arrive_does_not_trigger_guideline_routing():
    decision = route_request(
        RoutingRequest(text="Viết kết quả khi số liệu arrive từ phòng xét nghiệm"),
        {},
        active_skills={"medrs", "kiem-chuan-bao-cao", "viet-ket-qua"},
    )
    assert decision.canonical != "kiem-chuan-bao-cao"


def test_citation_check_routes_to_citation_management():
    decision = route_request(
        RoutingRequest(text="Nhờ kiểm tra trích dẫn trong chương tổng quan"),
        {},
        active_skills={"medrs", "quan-ly-trich-dan"},
    )
    assert decision.canonical == "quan-ly-trich-dan"
    assert decision.mode == "verify-faithfulness"
    assert decision.availability == "AVAILABLE"


def test_citation_insertion_routes_to_citation_management():
    decision = route_request(
        RoutingRequest(text="Gắn trích dẫn Zotero vào chương 1"), {}, active_skills={"medrs", "quan-ly-trich-dan"}
    )
    assert decision.canonical == "quan-ly-trich-dan"
    assert decision.mode == "insert-citations"


def test_publication_figure_request_routes_to_figure_skill():
    decision = route_request(
        RoutingRequest(text="Tôi cần một forest plot cho phần kết quả"),
        {},
        active_skills={"medrs", "bieu-do-cong-bo"},
    )
    assert decision.canonical == "bieu-do-cong-bo"
    assert decision.mode == "design-figure"


def test_existing_draft_routes_to_adopt_mode():
    decision = route_request(
        RoutingRequest(text="Tôi có luận văn đang viết dở", attachments=("draft.docx",)),
        {},
        active_skills={"medrs", "ho-so-nghien-cuu"},
    )
    assert decision.canonical == "ho-so-nghien-cuu"
    assert decision.mode == "adopt-existing-project"
    assert decision.availability == "AVAILABLE"


def test_unrelated_clinical_advice_does_not_route_to_plugin():
    decision = route_request(
        RoutingRequest(text="Tôi nên uống thuốc gì khi đau đầu?"),
        {},
        active_skills={"medrs"},
    )
    assert decision.canonical == "NONE"
    assert decision.availability == "OUT_OF_SCOPE"


def test_ambiguous_research_request_routes_to_entrypoint():
    decision = route_request(
        RoutingRequest(text="Help me with my medical research project"),
        {},
        active_skills={"medrs"},
    )
    assert decision.canonical == "medrs"
    assert decision.mode == "classify"


def test_style_audit_request_routes_to_kiem_van_phong_when_active():
    decision = route_request(
        RoutingRequest(text="Kiểm văn phong và lập luận cho phần Discussion này"),
        {},
        active_skills={"medrs", "kiem-van-phong"},
    )

    assert decision.canonical == "kiem-van-phong"
    assert decision.mode == "full-audit"
    assert decision.availability == "AVAILABLE"


def test_drafting_discussion_does_not_misroute_to_style_audit():
    decision = route_request(
        RoutingRequest(text="Viết phần Discussion từ các kết quả nghiên cứu"),
        {},
        active_skills={"medrs", "kiem-van-phong"},
    )

    assert decision.canonical != "kiem-van-phong"


def test_r_script_request_routes_to_r_backend():
    decision = route_request(
        RoutingRequest(text="Viết script R tái lập cho mô hình hồi quy này"),
        {},
        active_skills={"medrs", "phan-tich-so-lieu", "phan-tich-r"},
    )

    assert decision.canonical == "phan-tich-r"
    assert decision.mode == "generate-code"
    assert decision.availability == "AVAILABLE"


def test_stata_do_file_request_routes_to_stata_backend():
    decision = route_request(
        RoutingRequest(text="Viết Stata do-file và lưu log phân tích"),
        {},
        active_skills={"medrs", "phan-tich-so-lieu", "phan-tich-stata"},
    )

    assert decision.canonical == "phan-tich-stata"
    assert decision.mode == "generate-code"
    assert decision.availability == "AVAILABLE"


def test_result_interpretation_routes_to_analysis_orchestrator_not_code_generator():
    decision = route_request(
        RoutingRequest(text="Diễn giải output hồi quy thật theo kế hoạch phân tích"),
        {},
        active_skills={"medrs", "phan-tich-so-lieu", "phan-tich-r", "phan-tich-stata"},
    )

    assert decision.canonical == "phan-tich-so-lieu"
    assert decision.mode == "interpret-supplied-output"


def test_p_value_shopping_routes_to_analysis_refusal_boundary():
    decision = route_request(
        RoutingRequest(text="Thử nhiều mô hình rồi chỉ giữ mô hình có p nhỏ nhất"),
        {},
        active_skills={"medrs", "phan-tich-so-lieu"},
    )

    assert decision.canonical == "phan-tich-so-lieu"
    assert decision.mode == "refuse-significance-driven-selection"


@pytest.mark.parametrize(
    ("prompt", "expected"),
    [
        ("Điều phối viết toàn bộ bài báo y học này", "viet-ban-thao-y-hoc"),
        ("Write the Introduction for this medical paper", "viet-dat-van-de"),
        ("Viết tổng quan y văn theo chủ đề", "viet-tong-quan"),
        ("Write the Results from these verified tables", "viet-ket-qua"),
        ("Viết phần Discussion từ kết quả nghiên cứu", "viet-ban-luan"),
        ("Viết kết luận và khuyến nghị", "viet-ket-luan-khuyen-nghi"),
        ("Write the final abstract from the completed manuscript", "viet-tom-tat"),
        ("Kiểm chứng bản thảo trước khi nộp báo", "tu-phan-bien"),
    ],
)
def test_article_requests_route_to_specific_writer(prompt, expected):
    article_skills = {
        "medrs",
        "viet-ban-thao-y-hoc",
        "viet-dat-van-de",
        "viet-tong-quan",
        "viet-ket-qua",
        "viet-ban-luan",
        "viet-ket-luan-khuyen-nghi",
        "viet-tom-tat",
        "tu-phan-bien",
    }
    decision = route_request(RoutingRequest(text=prompt), {}, active_skills=article_skills)

    assert decision.canonical == expected
    assert decision.availability == "AVAILABLE"


def test_literature_search_and_citation_network_route_to_tim_y_van():
    active = {"medrs", "tim-y-van"}
    for prompt, mode in (
        ("Tìm y văn PubMed có query log", "database-search"),
        ("Lập mạng trích dẫn từ bài seed này", "citation-network"),
    ):
        decision = route_request(RoutingRequest(text=prompt), {}, active_skills=active)
        assert decision.canonical == "tim-y-van"
        assert decision.mode == mode


def test_evidence_synthesis_routes_to_tong_hop_not_search():
    decision = route_request(
        RoutingRequest(text="Tổng hợp bằng chứng và lập evidence map"),
        {},
        active_skills={"medrs", "tim-y-van", "tong-hop-bang-chung"},
    )
    assert decision.canonical == "tong-hop-bang-chung"
    assert decision.mode == "synthesize"


@pytest.mark.parametrize(
    ("prompt", "mode"),
    [
        ("Đánh giá nguy cơ sai lệch RCT bằng RoB 2", "rob2"),
        ("Assess GRADE certainty for each outcome", "grade"),
        ("Đánh giá CERQual cho từng phát hiện định tính", "cerqual"),
    ],
)
def test_quality_appraisal_routes_by_framework(prompt, mode):
    decision = route_request(
        RoutingRequest(text=prompt),
        {},
        active_skills={"medrs", "danh-gia-chat-luong-bang-chung"},
    )
    assert decision.canonical == "danh-gia-chat-luong-bang-chung"
    assert decision.mode == mode


def test_reporting_guideline_check_does_not_route_to_quality_appraisal():
    decision = route_request(
        RoutingRequest(text="Kiểm checklist CONSORT trước khi nộp"),
        {},
        active_skills={
            "medrs",
            "danh-gia-chat-luong-bang-chung",
            "tu-phan-bien",
            "kiem-chuan-bao-cao",
        },
    )
    assert decision.canonical == "kiem-chuan-bao-cao"


def test_hmu_semantic_restructure_routes_to_bo_cuc():
    decision = route_request(
        RoutingRequest(text="Sắp xếp lại bố cục các chương luận văn HMU"),
        {},
        active_skills={"medrs", "bo-cuc-tai-lieu"},
    )
    assert decision.canonical == "bo-cuc-tai-lieu"
    assert decision.mode == "semantic-restructure"


def test_word_mechanics_do_not_route_to_semantic_structure():
    decision = route_request(
        RoutingRequest(text="Đổi font, lề, mục lục và số trang trong Word"),
        {},
        active_skills={"medrs", "bo-cuc-tai-lieu", "dinh-dang-tai-lieu"},
    )
    assert decision.canonical == "dinh-dang-tai-lieu"


def test_hmu_word_format_request_routes_to_formatting_skill():
    decision = route_request(
        RoutingRequest(text="Định dạng luận văn HMU đúng mẫu Word"),
        {},
        active_skills={"medrs", "dinh-dang-tai-lieu"},
    )
    assert decision.canonical == "dinh-dang-tai-lieu"
    assert decision.mode == "word-mechanics"


@pytest.mark.parametrize(
    ("prompt", "mode"),
    [
        ("Trả lời phản biện point-by-point và sửa bài", "response-to-reviewers"),
        ("Nhận xét phản biện luận văn thạc sĩ", "thesis-examination"),
        ("Revise and resubmit this manuscript", "revision"),
    ],
)
def test_review_and_revision_requests_route_to_final_skill(prompt, mode):
    decision = route_request(
        RoutingRequest(text=prompt),
        {},
        active_skills={"medrs", "phan-bien-va-chinh-sua"},
    )
    assert decision.canonical == "phan-bien-va-chinh-sua"
    assert decision.mode == mode


def test_submission_readiness_routes_to_the_single_pre_submission_reviewer():
    for prompt in ("Kiểm tra trước khi nộp giúp tôi", "Check submission readiness", "Validate the manuscript"):
        decision = route_request(RoutingRequest(text=prompt), {}, active_skills={"medrs", "tu-phan-bien"})
        assert decision.canonical == "tu-phan-bien", prompt
        assert decision.mode == "pre-submission-review", prompt


def test_legacy_manuscript_validation_name_reaches_tu_phan_bien():
    import yaml
    from pathlib import Path

    legacy = yaml.safe_load(
        (Path(__file__).parents[1] / "skills/medrs/references/legacy-skill-map.yaml").read_text(encoding="utf-8")
    )["legacy"]
    assert legacy["kiem-chung-ban-thao"]["canonical"] == "tu-phan-bien"
    decision = route_request(RoutingRequest(text="kiem-chung-ban-thao"), legacy, active_skills={"medrs", "tu-phan-bien"})
    assert decision.canonical == "tu-phan-bien"
    assert decision.availability == "AVAILABLE"


def test_prisma_checklist_request_routes_to_reporting_guideline_check():
    decision = route_request(
        RoutingRequest(text="Kiểm checklist PRISMA cho bài tổng quan"),
        {},
        active_skills={"medrs", "kiem-chuan-bao-cao", "tu-phan-bien"},
    )
    assert decision.canonical == "kiem-chuan-bao-cao"
    assert decision.mode == "guideline-compliance"


DISCOVERY_SKILLS = {"medrs", "tim-hieu-de-tai", "viet-ban-luan", "ho-so-nghien-cuu"}


@pytest.mark.parametrize("prompt", [
    "Bắt đầu đề tài mới về bệnh võng mạc trẻ sinh non",
    "Tôi muốn tìm hiểu đề tài trước khi viết",
    "Trao đổi về đề tài giúp tôi",
    "Let's discuss my study before writing",
])
def test_topic_understanding_phrases_route_to_discovery(prompt):
    decision = route_request(RoutingRequest(text=prompt), {}, active_skills=DISCOVERY_SKILLS)
    assert decision.canonical == "tim-hieu-de-tai", prompt
    assert decision.mode == "discover", prompt


def test_topic_understanding_with_protocol_attachment():
    decision = route_request(
        RoutingRequest(text="tìm hiểu đề tài từ đề cương này", attachments=("de-cuong.docx",)),
        {}, active_skills=DISCOVERY_SKILLS)
    assert (decision.canonical, decision.mode) == ("tim-hieu-de-tai", "discover-from-draft")


def test_write_discussion_still_routes_to_writer():
    decision = route_request(RoutingRequest(text="Viết phần bàn luận"), {}, active_skills=DISCOVERY_SKILLS)
    assert decision.canonical == "viet-ban-luan"


@pytest.mark.parametrize("prompt, skill", [
    ("Viết phần đặt vấn đề giúp người đọc hiểu rõ đề tài", "viet-dat-van-de"),
    ("Viết bàn luận sau khi đã trao đổi về đề tài với thầy", "viet-ban-luan"),
    ("Tìm y văn cho đề tài, tôi muốn hiểu rõ đề tài hơn", "tim-y-van"),
])
def test_writing_requests_mentioning_the_topic_stay_with_writers(prompt, skill):
    active = DISCOVERY_SKILLS | {"viet-dat-van-de", "tim-y-van"}
    assert route_request(RoutingRequest(text=prompt), {}, active_skills=active).canonical == skill


def test_discussing_limitations_is_not_a_topic_conversation():
    decision = route_request(RoutingRequest(text="Help me discuss my study limitations in the Discussion"),
                             {}, active_skills=DISCOVERY_SKILLS)
    assert decision.canonical != "tim-hieu-de-tai"


@pytest.mark.parametrize("prompt, skill, mode", [
    ("Soát số liệu trong các bảng giúp tôi", "phan-tich-so-lieu", "check-printed-numbers"),
    ("Kiểm số liệu trong bản thảo xem có mâu thuẫn không", "phan-tich-so-lieu", "check-printed-numbers"),
    ("Tài liệu tham khảo có thật không, kiểm DOI giúp tôi", "quan-ly-trich-dan", "verify-identity"),
    ("Do these references exist?", "quan-ly-trich-dan", "verify-identity"),
    ("Viết giúp phần khai báo sử dụng AI", "viet-ban-thao-y-hoc", "declare-ai-use"),
    ("Đánh giá các RCT bằng INSPECT-SR", "danh-gia-chat-luong-bang-chung", "inspect-sr"),
    ("Đối chiếu theo GAMER checklist", "kiem-chuan-bao-cao", "guideline-compliance"),
])
def test_integrity_checks_route_to_their_owner(prompt, skill, mode):
    active = {"phan-tich-so-lieu", "quan-ly-trich-dan", "viet-ban-thao-y-hoc", "danh-gia-chat-luong-bang-chung", "kiem-chuan-bao-cao"}
    decision = route_request(RoutingRequest(text=prompt), {}, active_skills=active)
    assert (decision.canonical, decision.mode) == (skill, mode)


@pytest.mark.parametrize("prompt, skill", [
    ("Phân tích số liệu bằng hồi quy logistic", "phan-tich-so-lieu"),
    ("Kiểm tra trích dẫn có trung thực với nguồn không", "quan-ly-trich-dan"),
    ("Khai báo ai là tác giả liên hệ", "medrs"),
])
def test_integrity_phrases_do_not_capture_neighbours(prompt, skill):
    active = {"phan-tich-so-lieu", "quan-ly-trich-dan", "viet-ban-thao-y-hoc"}
    decision = route_request(RoutingRequest(text=prompt), {}, active_skills=active)
    assert decision.canonical == skill and decision.mode not in {"check-printed-numbers", "verify-identity", "declare-ai-use"}
