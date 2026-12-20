# 수업 보고서 템플릿(template.pptx)에 데이터셋과 실험 0~4를 채워 Final_Report_draft.pptx를 만든다.
# 1차 실험 0~6 슬라이드와 1차 전처리 슬라이드는 2026-12-20 사용자 요청으로 뺐다 (이전 판: _v1_round1/).
# 숫자는 report/EXPERIMENTS.md, report/v2_exp0b_test9/result.md, assets/numbers.json(make_report_assets.py)에서 옮겼다.
#   python report/final_report/build_pptx.py      (python-pptx 필요)
import copy, json
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt, Emu

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
A = HERE / "assets"
N = json.loads((A / "numbers.json").read_text(encoding="utf-8"))

BLUE, DARK, TEAL, GREY = "006CB8", "454545", "49A09A", "7A8794"
CARD, ORANGE, WHITE, LINE = "EAF2FA", "E07B28", "FFFFFF", "D5DEE7"
CLS = {"롱킥": "E67E22", "패스": TEAL, "슛": BLUE}
rgb = RGBColor.from_string
X0, W0 = 0.6, 12.13            # 본문 왼쪽 끝, 본문 너비 (인치)


# ---------- 도형 도우미 ----------
def text(slide, x, y, w, h, paras, size=14, color=DARK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, margin=0.05, space=4):
    """paras: 문자열 또는 [(글, {옵션})] 목록. 문자열이 '- '로 시작하면 글머리표."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    paras = paras if isinstance(paras, list) else [paras]
    paras = [q for para in paras for q in (para.split("\n") if isinstance(para, str) else [para])]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(space)
        runs = para if isinstance(para, list) else [(para, {})]
        bullet = isinstance(para, str) and para.startswith("- ")
        if bullet:
            runs = [(para[2:], {})]
        for t, o in runs:
            r = p.add_run(); r.text = t
            f = r.font; f.size = Pt(o.get("size", size)); f.bold = o.get("bold", bold)
            f.color.rgb = rgb(o.get("color", color))
        if bullet:
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", str(Emu(Inches(0.2)))); pPr.set("indent", str(-Emu(Inches(0.2))))
            etree.SubElement(pPr, qn("a:buChar")).set("char", "•")
    return tb


def box(slide, x, y, w, h, fill=CARD, radius=0.06, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = radius
    s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(1)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def card(slide, x, y, w, h, title, body, size=13, title_color=BLUE, fill=CARD, title_size=16, space=4):
    box(slide, x, y, w, h, fill)
    text(slide, x + 0.2, y + 0.12, w - 0.4, 0.4, [[(title, {"bold": True, "color": title_color, "size": title_size})]])
    text(slide, x + 0.2, y + 0.55, w - 0.4, h - 0.65, body, size=size, space=space)


def tag(slide, x, y, label, w=1.3):
    s = box(slide, x, y, w, 0.32, ORANGE, radius=0.3)
    tf = s.text_frame; tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label; r.font.size = Pt(11); r.font.bold = True; r.font.color.rgb = rgb(WHITE)


def table(slide, x, y, widths, rows, size=11, head_fill=BLUE, row_h=0.3, fills=None, bold_first_col=False, head_h=0.42):
    shp = slide.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(row_h * len(rows)))
    t = shp.table
    t.first_row = True; t.horz_banding = False
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(head_h if i == 0 else row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.06); c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(head_fill if i == 0 else (fills or {}).get((i, j), WHITE if i % 2 else "F4F7FA"))
            tf = c.text_frame; tf.word_wrap = True
            runs = val if isinstance(val, list) else [x for k, part in enumerate(str(val).split("\n")) for x in ([("\n", {})] if k else []) + [(part, {})]]
            p = tf.paragraphs[0]
            for k, (t_, o) in enumerate(runs):
                if t_ == "\n":
                    p = tf.add_paragraph(); continue
                r = p.add_run(); r.text = t_
                r.font.size = Pt(o.get("size", size))
                r.font.bold = o.get("bold", i == 0 or (bold_first_col and j == 0))
                r.font.color.rgb = rgb(o.get("color", WHITE if i == 0 else DARK))
    return t


def picture(slide, path, x, y, w=None, h=None):
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)


def column_chart(slide, x, y, w, h, cats, series, colors, title, fmt='0"%"', maxv=None):
    cd = CategoryChartData(); cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    ch = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    ch.has_title = True; ch.chart_title.text_frame.text = title
    tp = ch.chart_title.text_frame.paragraphs[0]; tp.runs[0].font.size = Pt(14); tp.runs[0].font.bold = True; tp.runs[0].font.color.rgb = rgb(DARK)
    ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(11); ch.legend.font.color.rgb = rgb(DARK)
    plot = ch.plots[0]; plot.gap_width = 60; plot.overlap = -10
    plot.has_data_labels = True
    dl = plot.data_labels; dl.number_format = fmt; dl.number_format_is_linked = False
    dl.font.size = Pt(10); dl.font.color.rgb = rgb(DARK); dl.position = XL_LABEL_POSITION.OUTSIDE_END
    for s, c in zip(plot.series, colors):
        s.format.fill.solid(); s.format.fill.fore_color.rgb = rgb(c)
    va = ch.value_axis; va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = rgb("E3E8EE")
    va.tick_labels.font.size = Pt(10); va.tick_labels.font.color.rgb = rgb(GREY)
    va.tick_labels.number_format = fmt; va.tick_labels.number_format_is_linked = False
    va.format.line.fill.background()
    if maxv:
        va.maximum_scale = maxv; va.minimum_scale = 0
    ca = ch.category_axis; ca.tick_labels.font.size = Pt(11); ca.tick_labels.font.color.rgb = rgb(DARK)
    ca.format.line.color.rgb = rgb(LINE)
    return ch


# ---------- 슬라이드 만들기 ----------
prs = Presentation(HERE / "template.pptx")
S = list(prs.slides)
COVER, CONTENTS, SEC1, SEC2, SEC3, SEC4, THANKS = S
PRISTINE = {sl.slide_id: [copy.deepcopy(el) for el in sl.shapes._spTree.iterchildren()] for sl in S}


def dup(src):
    """구역 첫 장(제목·번호·로고 틀)을 복사해 같은 구역의 새 슬라이드를 만든다."""
    new = prs.slides.add_slide(src.slide_layout)
    for shp in list(new.shapes):
        shp._element.getparent().remove(shp._element)
    for el in PRISTINE[src.slide_id]:
        if el.tag.endswith(("}sp", "}pic", "}graphicFrame", "}grpSp", "}cxnSp")) and el.get("name") != "Code" and not any(
                n.get("name") == "Code" for n in el.iter(qn("p:cNvPr"))):
            new.shapes._spTree.append(copy.deepcopy(el))
    return new


def titled(sec, title):
    s = dup(sec) if sec.slide_id in USED else sec
    USED.add(sec.slide_id)
    for shp in s.shapes:
        if shp.name == "TextBox 6":
            shp.text_frame.paragraphs[0].runs[0].text = title
        if shp.name == "Code":
            shp._element.getparent().remove(shp._element)
    order.append(s)
    return s


order = [COVER, CONTENTS]

# 목차: 02를 실험 0~4 · 최종 모델로 바꾼다. 03 분석과 시각화, 04 재현성은 템플릿 그대로. 번호는 템플릿 도형 id
toc = {sh.shape_id: sh for sh in CONTENTS.shapes}
for run, val in zip([r for para in toc[102].text_frame.paragraphs for r in para.runs],
                    ["02  ", "실험 0 ~ 4 · 최종 모델", "   Experiments 0 – 4 · Final Model", "      후처리 · 전처리 · 킥 특징값 · 정의 특징값 · 이상적인 슛 테스트 · 실험 표 · 베이스라인 비교", "   Pre/Post-processing · Features · Ideal shots · Summary · Baseline"]):
    run.text = val
USED = set()

# 표지
text(COVER, 0.74, 4.45, 9.5, 0.5, [[("슛 · 패스 · 롱킥 킥 동작 분류", {"bold": True, "color": WHITE, "size": 22})]])
text(COVER, 0.74, 5.0, 9.5, 0.4, [[("MediaPipe 3D 키포인트 · 유튜브 클립 45개 · 손동일 · 20221432", {"color": "CFE3F5", "size": 14})]])

# 클립 목록은 다운로드 스크립트(LIST)에서 읽고, 실제 클립 파일과 맞는지 확인한다
CLIP_DIR = ROOT / "data/source/clips"
# 테스트 9개 = 실험 3-b (scripts/exp0v2b_test9.py + exp3v2b_test_swap.py)
TEST_STEMS = {"passguide_620.6_623.3", "op1gk_122.85_126.2", "vinnythegk_207.0_212.3",
              "pespecialist_156.4_158.0", "chukjeongwon_436.5_441.5", "noemie_013.0_017.4",
              "mattbrooks_000.6_004.3", "soccerfactorytv_116.0_120.5", "marinos_145.9_150.9"}
TEST_CH = {s.split("_")[0] for s in TEST_STEMS}
LIST = (ROOT / "data/source/cut_sheet_clips.py").read_text(encoding="utf-8").split('LIST = """')[1].split('"""')[0]
SRC = [ln.split("|") for ln in LIST.strip().splitlines()]          # 클래스 | 채널 | 구간들 | YouTube ID
assert sum(len(sp.split(", ")) for _, _, sp, _ in SRC) == len(list(CLIP_DIR.glob("*/*.mp4"))), "LIST와 클립 파일 수가 다름"
KO_CLS = {"longkick": "롱킥", "pass": "패스", "shoot": "슛"}
n_clip = {c: sum(len(sp.split(", ")) for k, _, sp, _ in SRC if k == c) for c in KO_CLS}
n_vid = {c: len({v for k, _, _, v in SRC if k == c}) for c in KO_CLS}

# ===== 01 데이터셋 =====
s = titled(SEC1, "01  데이터셋 · 문제와 라벨")
card(s, X0, 1.75, 5.7, 2.85, "왜 이 문제인가", [
    "- 축구를 좋아해서 주제로 골랐다. 슛·패스·롱킥은 모두 공을 차는 동작이라는 공통점이 있어 이 셋을 클래스로 나눠 봤다.",
    "- 목표 ① 자세만 보고 킥 종류를 맞힌다. ② 정의와 다른 '이상한 자세'를 찾아낸다.",
    "- 라벨별 정답 기준(오른쪽)에는 축구를 좋아하고 배운 적도 있는 작성자의 개인적인 견해가 들어가 있다.",
    "- 애매한 경우: 감아차기·무회전·공을 띄우는 슛은 위 슛 정의와 달라 지웠다 (5개). 패스 앞에 공을 받는 동작이 있으면 패스 부분만 잘랐다.",
], size=12)
for i, (k, en, rule) in enumerate([
        ("롱킥", "longkick", "상체가 옆이나 약간 뒤로 눕는다. 잔디를 쓸듯 공 아래(하단)를 차서 멀리 띄운다."),
        ("패스", "pass", "짧은 거리로 정확히 보낸다. 주로 발 안쪽으로 밀어 찬다. 도움닫기가 짧고 발이 느리다."),
        ("슛", "shoot", "상체 무게 중심이 앞. 달려온 힘을 그대로 싣고, 발목을 펴서 공 가운데를 찬다. 공이 낮고 강하게 나간다.")]):
    y = 1.75 + i * 0.97
    box(s, 6.5, y, 6.23, 0.87, CARD)
    text(s, 6.65, y + 0.08, 1.3, 0.7, [[(k, {"bold": True, "color": CLS[k], "size": 17})], [(en, {"color": GREY, "size": 11})]], space=0)
    text(s, 7.85, y + 0.07, 4.8, 0.75, rule, size=12.5, anchor=MSO_ANCHOR.MIDDLE)
picture(s, A / "class_examples.png", 1.85, 4.72, w=9.6)
text(s, X0, 7.0, W0, 0.3, "그림: 차는 순간 프레임 (학습 클립). 옆(op1gk)·정면 사선(primecoaching)·뒤(goale) 등 촬영 각도가 클립마다 다르다.", size=10, color=GREY)

s = titled(SEC1, "01  데이터셋 · 데이터 획득")
steps = [("① 첫 수집 (실패)", "Claude에게 시트 목록의 영상에서 51개 클립을 자르게 했다. 설명 장면, 여러 사람, 여러 번 차는 장면이 섞여 정답 하나를 붙일 수 없었다 → 전부 버림."),
         ("② 다시 찾고 직접 확인", "Claude가 프레임을 0.25~0.5초 간격으로 보며 아래 규칙에 맞는 구간만 받았다. 작성자가 직접 보고 라벨을 확정했다 → 21개."),
         ("③ 감아차기·무회전 빼기", "감아차기·무회전 같은 슛을 슛에 넣고 실험했더니 슛을 롱킥으로 헷갈리는 등 결과가 안 좋았다 → 이런 슛 5개를 빼고, 정의에 맞는 슛 3개를 새 채널에서 추가."),
         ("④ 추가 수집 → 45개", "새 채널에서 41개 추가. 부적합 13개, 패스·롱킥 각 1개를 지움.")]
for i, (t_, b_) in enumerate(steps):
    x = X0 + i * 3.08
    card(s, x, 1.72, 2.85, 2.1, t_, b_, size=11, title_size=14, title_color=ORANGE if i == 0 else BLUE)
    if i < 3:
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.88), Inches(2.64), Inches(0.17), Inches(0.25))
        a.fill.solid(); a.fill.fore_color.rgb = rgb("5FC9C0"); a.line.fill.background()
text(s, X0, 3.92, 12, 0.4, [[("시행착오에서 나온 수집 규칙", {"bold": True, "color": BLUE, "size": 15}),
                              ("   겪은 문제 → 왜 안 되는가 → 규칙", {"color": GREY, "size": 11})]])
rule_rows = [("한 사람만", "첫 수집 클립에 여러 사람이 함께 나왔다", "관절 추출이 다른 사람의 관절을 잡아 좌표가 섞인다"),
             ("킥 한 번", "한 클립에서 여러 번 찼다 (벽 패스 연습은 1~2초마다)", "클립 하나에 정답과 '차는 순간'이 하나씩이어야 한다"),
             ("5초 이내, 킥만", "드리블·설명이 끼었다. 패스 6개는 공을 받는 동작이 앞에 있어 잘라 냄", "다른 동작의 좌표가 그 클래스 라벨로 학습된다"),
             ("전신이 보임", "설명 장면은 하체가 잘린 화면이 많았다", "킥 종류는 다리·발에서 갈린다 → 발까지 보여야 한다"),
             ("장면 전환 없음", "드리블·역재생·다른 아이 장면이 섞였다 (3개는 다시 자름)", "장면이 바뀌면 다른 동작의 좌표가 이어 붙는다"),
             ("채널당 최대 3개", "한 영상(snowasmr)이 슛 11개 중 3개를 차지한 적이 있다", "같은 채널은 사람·장소·카메라가 같다 → 동작 대신 촬영 조건을 외운다")]
table(s, X0, 4.32, [1.75, 5.2, 5.18],
      [["규칙", "겪은 문제", "왜 안 되는가"]]
      + [[[(r, {"bold": True, "color": BLUE})], why, fix] for r, why, fix in rule_rows],
      size=11, row_h=0.36, head_h=0.34)
text(s, X0, 6.95, W0, 0.3, "슬로모션 클립 2개(롱킥 becomeelite_0401, cooket5)는 남겨 두고 기록했다.", size=10.5, color=GREY)

s = titled(SEC1, "01  데이터셋 · 데이터 구성과 출처")
text(s, X0, 1.68, W0, 0.35, [[(f"총 {sum(n_clip.values())}개 클립 · {len({v for *_, v in SRC})}개 영상(= 채널). ", {"bold": True, "color": BLUE}),
     ("출처: youtu.be/<YouTube ID>, 구간은 영상 안 시각. 다운로드·자르기: data/source/cut_sheet_clips.py", {"color": GREY, "size": 11})]], size=12.5)
for b, c in enumerate(KO_CLS):
    k, x = KO_CLS[c], X0 + b * 4.115
    rows = sorted([r for r in SRC if r[0] == c], key=lambda r: (r[1] in TEST_CH, r[1].lower()))
    box(s, x, 2.08, 3.9, 0.42, CARD)
    text(s, x + 0.1, 2.1, 3.7, 0.38, [[(k + "  ", {"bold": True, "color": CLS[k], "size": 14}),
                                       (f"{n_clip[c]}개 클립 · 영상 {n_vid[c]}개", {"size": 11.5})]], anchor=MSO_ANCHOR.MIDDLE)
    fills = {(i + 1, j): "FDEBD9" for i, r in enumerate(rows) if r[1] in TEST_CH for j in range(3)}
    table(s, x, 2.58, [1.3, 1.2, 1.4], [["채널", "YouTube ID", "구간"]]
          + [[r[1] + ((" (테스트)" if len(r[2].split(", ")) == 1 else "\n(테스트 1개)") if r[1] in TEST_CH else ""), r[3], r[2].replace(", ", "\n")] for r in rows],
          size=8.5, row_h=0.2, head_h=0.26, fills=fills, head_fill=CLS[k])
TRVAL = [q for q in CLIP_DIR.glob("*/*.mp4") if q.stem not in TEST_STEMS]
box(s, X0, 6.22, W0, 0.93, CARD)
text(s, X0 + 0.2, 6.25, W0 - 0.4, 0.9, [
    [("테스트 독립성: ", {"bold": True, "color": BLUE}), ("테스트 9개(주황, 클래스마다 3개) 중 8개는 학습·검증에 없는 채널 → 사람·장소·촬영 세션이 다르다. "
     "soccerfactorytv 슛 1개만 같은 채널의 다른 클립(2:09.6)이 학습에 있다.", {})],
    [("직접 촬영하지 않은 이유: ", {"bold": True, "color": BLUE}), ("같이 찍을 사람·장소가 없었다. 혼자서는 차는 사람과 찍는 사람을 동시에 할 수 없고, 공을 찰 수 있는 장소도 없었다.", {})],
    [(f"학습·검증 {len(TRVAL)}개(" + ", ".join(f"{KO_CLS[c]} {sum(q.parent.name == c for q in TRVAL)}" for c in KO_CLS)
      + f"), {len({q.stem.split('_')[0] for q in TRVAL})}채널. 수업 코드 p2는 클립 단위로 검증 20%를 뽑아 같은 채널이 학습·검증에 나뉠 수 있다 → 채널 하나를 통째로 빼는 교차검증으로 비교한다.",
      {"size": 10, "color": GREY})]], size=11, space=2)

# ===== 02 실험 0 =====
# 2차 실험 0-b (report/v2_exp0b_test9/result.md)를 보고서에서는 '실험 0'으로 부른다
s = titled(SEC2, "02  실험 0 · 테스트 9개 + 과제 2 후처리")
card(s, X0, 1.75, 5.9, 2.45, "실험 내용", [
    "- 테스트 9개 (클래스마다 3개). 클립이 하나뿐인 채널에서 골라, 같은 채널이 학습 쪽에 남지 않게 했다.",
    "- 과제 2 후처리를 모든 클립에 적용: 좌우 뒤바뀜 되돌리기 → 튄 값을 중앙값으로 → 스무딩 → 팔다리 뼈 길이 고정 → 높이 보정",
    "- 같은 분할로 원본과 후처리를 비교. 모델·학습은 수업 코드 MLP 그대로.",
], size=11.5)
table(s, X0, 4.35, [1.3, 0.85, 0.85, 0.9, 2.0], [
    ["조건", "테스트", "검증", "학습", "채널 교차검증"],
    ["원본", "4/9", "5/7", "28/29", "58% (53~61%)"],
    ["과제 2 후처리", "4/9", "6/7", "28/29", "59% (47~69%)"],
], size=12, row_h=0.4, bold_first_col=True)
text(s, X0, 5.62, 5.9, 0.3, "학습·검증 36개 (롱킥 14 · 패스 11 · 슛 11), 채널 25개. 찍기 기준 39%. 교차검증은 시드 5개 평균 (괄호 = 시드별 범위).",
     size=10, color=GREY)
OK, NG = "2A9D6F", "D9534F"
TEST9 = [("passguide", "롱킥", "슛", "롱킥"), ("op1gk", "롱킥", "롱킥", "롱킥"), ("vinnythegk", "롱킥", "롱킥", "롱킥"),
         ("pespecialist", "패스", "슛", "롱킥"), ("chukjeongwon", "패스", "롱킥", "롱킥"), ("noemie", "패스", "슛", "롱킥"),
         ("faletto", "슛", "롱킥", "롱킥"), ("ayso", "슛", "슛", "롱킥"), ("marinos", "슛", "슛", "슛")]
mark = lambda pred, true: [(("O " if pred == true else "X ") + pred, {"bold": True, "color": OK if pred == true else NG})]
table(s, 6.7, 1.75, [2.0, 0.9, 1.55, 1.58], [["테스트 클립", "정답", "원본 예측", "후처리 예측"]]
      + [[c, [(t, {"bold": True, "color": CLS[t]})], mark(r, t), mark(p, t)] for c, t, r, p in TEST9], size=11.5, row_h=0.29)
card(s, 6.7, 4.95, 6.03, 2.15, "결론", [
    "- 후처리 효과 없음: 교차검증 +1%p는 시드 차이보다 작고, 테스트는 둘 다 4/9.",
    "- 가장 큰 문제는 슛↔롱킥 혼동: 교차검증에서 슛 55번 중 33~35번을 롱킥으로 봤다.",
    "- 테스트 패스 3개를 모두 틀림 (패스 확률 0.00). 학습 패스 11개 중 6개는 1.4~1.6초로 잘린 클립이라, 4~5초인 테스트 패스와 길이가 다르다.",
    "- 후처리를 켜면 롱킥 쪽으로 더 기운다 (교차검증 롱킥 예측 85 → 99번).",
], size=11, title_size=14, space=3)

# 실험 1 (report/v2_exp1_preprocess/result.md)
s = titled(SEC2, "02  실험 1 · 전처리 (30fps · 시간 · 1.5초 · 각도)")
# 근거 숫자는 45개 클립(테스트 포함)의 원본 키포인트에서 계산 (2026-12-20)
text(s, X0, 1.68, 6.45, 0.55, [[("실험 0의 모델은 킥 동작보다 촬영 조건(fps·속도·길이·각도)을 보고 맞혔을 수 있다 → 촬영 조건을 같게 맞추고 킥 부분만 보게 했다.",
                              {"bold": True, "color": BLUE})]], size=11.5)
table(s, X0, 2.3, [1.2, 3.6, 1.65], [
    ["전처리", "왜 했나 (데이터 근거)", "방법"],
    ["30fps로\n맞추기", "60fps 7개와 25fps 2개는 모두 롱킥·슛이고, 패스 14개는 모두 30fps다. fps가 정답의 단서가 된다. 60fps 클립은 조각이 15~19개씩 나와 학습에 2배 가까이 반영된다.",
     "1초에 30프레임이 되게 보간"],
    ["시간 맞추기\n(슬로모션)", "슬로모션 2개(becomeelite_0401, cooket5)가 모두 롱킥이다. 그대로 두면 '느리면 롱킥'으로 배울 수 있다.",
     "배율(×3)만큼 빨리 돌림"],
    ["차는 순간\n앞뒤 1.5초", "30프레임 조각 370개 중 차는 순간이 든 조각은 86개(23%)뿐이다. 또 2초보다 짧은 클립 7개가 모두 패스라 길이가 정답을 알려 준다 (실험 0에서 4~5초 테스트 패스 3개를 모두 틀림).",
     "차는 순간(영상을 보고 직접 적음)을 가운데 두고 45프레임만 남김"],
    ["각도\n맞추기", "차는 순간의 엉덩이 선 방향이 클래스마다 사방으로 흩어져 있다 (슛 -166°~170°, 패스 -129°~117°, 롱킥 -75°~161°). 같은 킥도 좌표가 전혀 다르다.",
     "차는 순간 ±0.5초의 엉덩이 선이 +x를 보도록 세로축으로 한 번 돌림"],
], size=10.5, row_h=0.98, bold_first_col=True, head_h=0.36)
table(s, 7.25, 1.75, [2.4, 1.2, 1.88], [
    ["조건", "테스트", "채널 교차검증"],
    ["실험 0 (후처리)", "4/9", "59% (47~69%)"],
    ["실험 1 (+ 전처리)", [("5/9", {"bold": True})], [("65% (61~69%)", {"bold": True})]],
], size=11.5, row_h=0.36, bold_first_col=True, head_h=0.36)
OK, NG = "2A9D6F", "D9534F"
T1 = [("passguide", "롱킥", "롱킥", "롱킥"), ("op1gk", "롱킥", "롱킥", "패스"), ("vinnythegk", "롱킥", "롱킥", "롱킥"),
      ("pespecialist", "패스", "롱킥", "패스"), ("chukjeongwon", "패스", "롱킥", "패스"), ("noemie", "패스", "롱킥", "롱킥"),
      ("faletto", "슛", "롱킥", "롱킥"), ("ayso", "슛", "롱킥", "롱킥"), ("marinos", "슛", "슛", "슛")]
mark = lambda pred, true: [(("O " if pred == true else "X ") + pred, {"bold": True, "color": OK if pred == true else NG})]
table(s, 7.25, 3.0, [1.75, 0.75, 1.49, 1.49], [["테스트 클립", "정답", "실험 0", "실험 1"]]
      + [[c, [(t, {"bold": True, "color": CLS[t]})], mark(a, t), mark(b, t)] for c, t, a, b in T1], size=10.5, row_h=0.25, head_h=0.3)
card(s, 7.25, 5.6, 5.48, 1.5, "결론", [
    "- 교차검증 59% → 65%, 시드 5개 모두 61% 이상.",
    "- 슛을 롱킥으로 본 횟수 35 → 19. 테스트 패스 0/3 → 2/3.",
    "- 대신 롱킥을 패스로 본 횟수 5 → 15 (op1gk도 롱킥 → 패스).",
], size=10.5, title_size=13, space=2)

# 실험 2 (report/v2_exp2_features/result.md)
s = titled(SEC2, "02  실험 2 · 좌표 대신 킥 특징값")
text(s, X0, 1.68, 6.45, 0.85, [[("실험 0·1의 모델은 대부분을 롱킥으로 봤다 → 좌표가 아닌 다른 값을 넣어야 한다.", {"bold": True, "color": BLUE})],
                              [("틀린 테스트 예측 9개 중 8개가 롱킥. 좌표 입력은 조각 하나에 2,970개인데 학습 조각은 58개뿐이다.", {})]], size=11.5, space=3)
table(s, X0, 2.6, [3.2, 3.25], [
    ["넣은 킥 특징값 10개 (프레임마다)", ""],
    ["차는 다리 무릎 각도", "디딤발 무릎 각도"],
    ["차는 다리 엉덩이 각도 (다리를 든 정도)", "상체 앞뒤 기울기"],
    ["차는 발목 속도", "차는 발 높이 (디딤발 기준)"],
    ["발이 바깥으로 돌아간 각 (인사이드)", "발목 각도 (발끝을 편 정도)"],
    ["팔 벌림 (손목 거리 / 어깨 너비)", "골반이 도는 속도"],
], size=11, row_h=0.4, head_h=0.38)
card(s, X0, 5.15, 6.45, 1.95, "바꾼 방법", [
    "- 실험 1 좌표에서 계산. 조각 하나 = 30프레임 × 10개 = 300개 (좌표는 2,970개).",
    "- 차는 다리 = 차는 순간 발목이 더 빠른 다리 (좌표는 뒤집지 않음). 영상으로 확인해 둔 16개와 모두 일치.",
    "- 값마다 단위가 달라 표준화. 모델은 수업 코드 MLP에 입력 크기만 바꿈.",
], size=11, title_size=13, space=3)
table(s, 7.25, 1.75, [2.4, 1.5, 1.58], [
    ["조건", "테스트", "채널 교차검증"],
    ["실험 1 (좌표)", "5/9", "65% (61~69%)"],
    ["실험 2 (킥 특징값)", [("8/9", {"bold": True})], "64% (58~69%)"],
], size=11.5, row_h=0.36, bold_first_col=True, head_h=0.36)
T2 = [("passguide", "롱킥", "롱킥", "롱킥"), ("op1gk", "롱킥", "패스", "롱킥"), ("vinnythegk", "롱킥", "롱킥", "롱킥"),
      ("pespecialist", "패스", "패스", "패스"), ("chukjeongwon", "패스", "패스", "패스"), ("noemie", "패스", "롱킥", "슛"),
      ("faletto", "슛", "롱킥", "슛"), ("ayso", "슛", "롱킥", "슛"), ("marinos", "슛", "슛", "슛")]
table(s, 7.25, 3.0, [1.75, 0.75, 1.49, 1.49], [["테스트 클립", "정답", "실험 1", "실험 2"]]
      + [[c, [(t, {"bold": True, "color": CLS[t]})], mark(a, t), mark(b, t)] for c, t, a, b in T2], size=10.5, row_h=0.25, head_h=0.3)
card(s, 7.25, 5.6, 5.48, 1.5, "결론", [
    "- 테스트 5/9 → 8/9. 시드를 바꿔도 7~8개 (평균 7.1). 롱킥으로 틀린 것 3 → 0.",
    "- 교차검증은 그대로. 처음 보는 채널의 슛을 롱킥으로 본 횟수 19 → 33.",
    "- 확률이 0.3~0.5라 근소한 차이로 맞힘.",
], size=10.5, title_size=13, space=2)

# 실험 3 (report/v2_exp3b_test_swap/result.md: 테스트 슛 2개를 바꿔 다시 돌린 결과)
s = titled(SEC2, "02  실험 3 · 내가 정한 정의를 특징값으로")
text(s, X0, 1.68, 6.45, 0.85, [[("3쪽의 라벨 정의를 값으로 만들어 실험 2의 10개에 더했다 (프레임마다 18개).", {"bold": True, "color": BLUE})],
                              [("롱킥: 상체가 옆·뒤로 눕고 공 아래를 퍼 올린다. 슛: 무게 중심이 앞, 달려온 힘을 싣고 발목을 편다.", {})]], size=11.5, space=3)
G, R_, Y = "2A9D6F", "D9534F", "B7791F"
D3 = [("상체 앞뒤 기울기 (°)", "슛이 더 앞", "-3.8", "3.6", "-5.4", ("반대", R_)),
      ("상체 옆 기울기 (°)", "롱킥이 옆으로", "1.2", "-2.8", "1.5", ("반대", R_)),
      ("몸 중심이 앞선 거리 (m)", "슛이 더 앞", "-0.33", "-0.01", "-0.27", ("조금", Y)),
      ("몸 중심 앞 속도 (m/s)", "슛이 빠름", "-0.18", "0.22", "0.74", ("맞음", G)),
      ("차는 발끝 높이 (m)", "롱킥이 낮음", "0.07", "0.09", "0.09", ("조금", Y)),
      ("발목 위 속도 (m/s)", "롱킥이 퍼 올림", "-1.16", "-0.01", "-0.01", ("반대", R_)),
      ("발목 앞 속도 (m/s)", "패스가 느림", "2.58", "3.04", "2.76", ("반대", R_)),
      ("발목 각도 (°)", "슛이 발끝을 폄", "119", "92", "121", ("조금", Y))]
table(s, X0, 2.6, [1.95, 1.45, 0.72, 0.72, 0.72, 0.89], [["정의 특징값", "정의에서 기대", "롱킥", "패스", "슛", "데이터"]]
      + [[n, e, a, b, c, [(m_, {"bold": True, "color": col})]] for n, e, a, b, c, (m_, col) in D3], size=10.5, row_h=0.3, head_h=0.33)
text(s, X0, 5.42, 6.45, 0.35, ["차는 순간의 클래스 평균 (테스트 제외). 정의와 확실히 맞는 값은 '몸 중심 앞 속도' 하나."],
     size=10.5, color=GREY, space=3)
card(s, X0, 5.8, 6.45, 1.3, "느낀 점", [
    "- 테스트 슛 mattbrooks · soccerfactorytv · marinos는 자세가 무너진, 좋지 않은 슛이라고 봤다.",
    "- 그런데 모델이 mattbrooks · soccerfactorytv를 슛이 아니라고 판정해서 놀라웠다.",
], size=10.5, title_size=13, space=2)
table(s, 7.25, 1.75, [2.3, 1.0, 1.0, 1.18], [
    ["조건", "테스트", "시드 평균", "교차검증"],
    ["실험 2 (10개)", "8/9", "7.1", "64%"],
    ["실험 3 (18개)", "6/9", "6.0", [("76%", {"bold": True})]],
], size=11.5, row_h=0.36, bold_first_col=True, head_h=0.36)
T3 = [("passguide", "롱킥", "롱킥", "0.71 / 0.06 / 0.23"), ("op1gk", "롱킥", "롱킥", "0.47 / 0.34 / 0.19"),
      ("vinnythegk", "롱킥", "롱킥", "0.76 / 0.03 / 0.21"), ("pespecialist", "패스", "패스", "0.16 / 0.66 / 0.18"),
      ("chukjeongwon", "패스", "패스", "0.13 / 0.73 / 0.14"), ("noemie", "패스", "롱킥", "0.45 / 0.19 / 0.36"),
      ("mattbrooks", "슛", "롱킥", "0.59 / 0.09 / 0.32"), ("soccerfactorytv", "슛", "롱킥", "0.64 / 0.08 / 0.28"),
      ("marinos", "슛", "슛", "0.31 / 0.15 / 0.53")]
table(s, 7.25, 3.0, [1.75, 0.75, 1.24, 1.74], [["테스트 클립", "정답", "실험 3", "롱킥 / 패스 / 슛"]]
      + [[c, [(t, {"bold": True, "color": CLS[t]})], mark(a, t), pr] for c, t, a, pr in T3], size=10.5, row_h=0.25, head_h=0.3)
card(s, 7.25, 5.6, 5.48, 1.5, "결론", [
    "- 테스트 슛 faletto · ayso를 학습으로 옮기고 mattbrooks · soccerfactorytv로 바꿈.",
    "- 교차검증 64% → 76% (시드 5개 75~81%). 패스는 54/55.",
    "- 슛↔롱킥은 남음: 처음 보는 채널의 슛 55번 중 25번을 롱킥으로.",
], size=10.5, title_size=13, space=2)

# 실험 4 = EXPERIMENTS.md의 실험 3-c: 이상적인 슛을 테스트로 (report/v2_exp3c_ideal_test/result.md, scripts/exp3v2c_ideal_test.py)
s = titled(SEC2, "02  실험 4 · 내가 생각한 이상적인 슛을 테스트로")
text(s, X0, 1.64, W0, 0.7, [[("왜: ", {"bold": True, "color": BLUE}), ("실험 3에서 틀린 슛(mattbrooks · soccerfactorytv)은 내가 보기에 자세가 무너진 슛 → 이상적인 슛은 옳게 판단하는지 궁금했다.", {"bold": True})],
     [("바꾼 것: ", {"bold": True, "color": BLUE}), ("테스트 슛을 내가 잘 찼다고 생각한 goale · faletto · progressive로 (학습에 같은 채널 없음). 기존 테스트 슛 3개는 학습으로. 모델은 실험 3과 같다.", {"size": 11})]],
     size=12, space=2)
for i, stem in enumerate(["goale", "progressive", "faletto"]):
    picture(s, A / f"ideal_{stem}.png", X0 + 0.15 + i * 4.11, 2.45, w=3.75)
table(s, X0, 5.2, [1.75, 2.35, 1.3, 1.25], [
    ["이상적인 슛", "예측 (롱킥 / 패스 / 슛)", "시드 10번 중 슛", "슛 확률 평균"],
    ["goale", [("O 슛 (0.29 / 0.02 / 0.69)", {"bold": True, "color": OK})], "10/10", "0.82"],
    ["progressive", [("O 슛 (0.12 / 0.17 / 0.71)", {"bold": True, "color": OK})], "10/10", "0.75"],
    ["faletto", [("X 롱킥 (0.95 / 0.01 / 0.03)", {"bold": True, "color": NG})], "0/10", "0.07"],
], size=10.5, row_h=0.33, head_h=0.34, bold_first_col=True)
text(s, X0, 6.6, 6.65, 0.5, "시드 10번 = 시드 0~9로 다시 학습. 테스트 9개 전체 6/9, 채널 교차검증 74% (기존 테스트 조건 76%와 비슷).", size=10, color=GREY)
card(s, 7.45, 5.2, 5.28, 1.9, "결론", [
    "- 이상적인 슛 3개 중 2개(goale, progressive)는 높은 확률로 슛이라고 판단했다. 시드를 바꿔도 10번 모두 슛.",
    "- faletto는 10번 모두 롱킥(0.95). 자세가 무너진 슛(mattbrooks 등)이 학습에 없던 기존 조건의 교차검증에서는 5번 모두 슛으로 맞혔다 → 학습 슛의 자세가 섞인 영향일 수 있다 (확인은 안 함).",
], size=10.5, title_size=13, space=2)

# ===== 02 실험 표 (가이드라인: 진단 · 바꾼 것 · 결과 · 해석/다음) =====
s = titled(SEC2, "02  실험 표 · 최종 모델을 정하기까지")
EXP = [
    ("0", "수업 코드 그대로는 테스트 3개 중 1개만 맞힘 (모두 롱킥). 키포인트에 좌우 뒤바뀜·튐이 있다 (과제 2)",
     "과제 2 후처리\n(평가는 테스트 9개로)", "원본 4/9 · 58%\n후처리 4/9 · 59%",
     "후처리 효과 없음. 조각 370개 중 킥이 든 것은 23%뿐, 2초 미만 클립은 모두 패스, fps가 클래스와 엮임 → 전처리"),
    ("1", "조각 대부분이 킥과 상관없는 구간이고, 클립 길이·fps가 정답의 단서가 된다",
     "전처리: 30fps · 슬로모션 배속 · 킥 앞뒤 1.5초 · 각도", "5/9 · 65%",
     "슛→롱킥 35→19로 줄었지만 틀린 테스트 예측은 대부분 롱킥. 학습 조각 58개로 입력 2,970개를 배운다 → 좌표 대신 특징값"),
    ("2", "모델이 대부분을 롱킥으로 본다. 입력 크기(2,970)가 학습 조각 수(58)에 비해 너무 크다",
     "좌표 99개 → 킥 특징값 10개", "8/9 · 64%",
     "테스트는 올랐지만 교차검증은 그대로, 슛→롱킥 19→33으로 늘어남 → 슛과 롱킥을 가를 값(내 라벨 정의)을 넣는다"),
    ("3", "슛과 롱킥을 가를 값이 없다 (처음 보는 채널의 슛 55번 중 33번을 롱킥으로)",
     "정의 특징값 8개 추가 (18개)", "6/9 · 76%",
     "교차검증 최고, 시드 흔들림 최소(75~81%), 패스 54/55 → 최종 모델. 슛→롱킥 25/55는 남음 (03 분석)"),
    ("4", "실험 3에서 틀린 슛은 내가 보기에 자세가 무너진 슛 → 모델이 이상적인 슛은 옳게 판단하는가?",
     "테스트 슛을 이상적인 슛 3개로 (모델은 실험 3)", "6/9 · 74%",
     "이상적인 슛 3개 중 2개를 높은 확률로 슛으로 판단(시드 10번 모두). faletto는 롱킥 → 학습 슛의 자세 영향일 수 있음"),
]
table(s, X0, 1.72, [0.6, 3.2, 2.2, 1.45, 4.68], [["실험", "진단 (앞 결과에서 찾은 문제)", "바꾼 것", "테스트 · 교차검증", "해석 · 다음"]]
      + [[[(n, {"bold": True, "color": BLUE, "size": 14})], d, [(c, {"bold": True})], r, i] for n, d, c, r, i in EXP],
      size=10.5, row_h=0.8, head_h=0.36)
box(s, X0, 6.2, W0, 0.62, "006CB8", radius=0.15)
text(s, X0 + 0.25, 6.24, W0 - 0.5, 0.55, [[("최종 모델 = 실험 3  ", {"bold": True, "color": WHITE, "size": 15}),
     ("특징값 18개 + 수업 코드 MLP. 채널 교차검증 76%로 가장 높고, 시드 5개 범위(75~81%)가 가장 좁다.", {"color": WHITE, "size": 12.5})]],
     anchor=MSO_ANCHOR.MIDDLE)
text(s, X0, 6.88, W0, 0.3, "교차검증 = 채널 하나를 통째로 빼고 학습 → 뺀 채널 예측, 5시드 평균. 테스트 슛: 실험 0~2 faletto·ayso·marinos, 실험 3 mattbrooks·soccerfactorytv·marinos, 실험 4 goale·faletto·progressive.",
     size=10, color=GREY)

# ===== 02 최종 모델 · 베이스라인 MLP와 비교 (report/final_analysis/result.md) =====
FA = json.loads((ROOT / "report/final_analysis/numbers.json").read_text(encoding="utf-8"))
BC, FC = FA["baseline"]["conf"], FA["final"]["conf"]
s = titled(SEC2, "02  최종 모델 · 베이스라인 MLP와 비교")
card(s, X0, 1.72, 6.0, 1.95, "입력 텐서", [
    "- 클립 → 과제 2 후처리 → 30fps · 킥 앞뒤 1.5초(45프레임) · 각도 맞춤 → 프레임마다 특징값 18개 (킥 10 + 정의 8)",
    "- 30프레임 조각을 15프레임 간격으로 2개 → 한 조각 (30, 18), 배치 (N, 30, 18)",
    "- 특징값마다 단위가 달라 학습 조각의 평균·표준편차로 표준화",
], size=11, title_size=13, space=3)
table(s, X0, 3.8, [2.2, 1.5, 2.3], [
    ["층 (수업 코드 ActionMLP)", "출력", "파라미터"],
    ["Flatten", "540", "0"],
    ["Linear + ReLU", "128", "69,248"],
    ["Linear + ReLU", "64", "8,256"],
    ["Linear (→ 롱킥·패스·슛)", "3", "195"],
], size=11, row_h=0.3, head_h=0.34)
card(s, X0, 5.48, 6.0, 1.62, "하이퍼파라미터", [
    "- Adam, lr 0.001, batch 16, 30 에폭, CrossEntropy, 시드 42 (수업 코드 p3와 같음)",
    "- 검증 정확도가 가장 높은 에폭의 모델을 쓴다. 입력 크기 2,970 → 540만 바꿈",
    "- 클립 예측 = 조각 2개의 확률 평균 → 클립 하나에 라벨 하나",
], size=11, title_size=13, space=3)
pct = lambda c, i: f"{c[i][i] / sum(c[i]):.0%}"
table(s, 6.85, 1.72, [2.1, 1.89, 1.89], [
    ["", "베이스라인 MLP", "최종 모델"],
    ["입력", "좌표 99개 × 30", "특징값 18개 × 30"],
    ["파라미터 수", "388,739", "77,699"],
    ["테스트 (같은 9개)", FA["baseline"]["test"], [(FA["final"]["test"], {"bold": True})]],
    ["채널 교차검증", f"{FA['baseline']['cv']:.0%} ({min(FA['baseline']['cv_seeds']):.0%}~{max(FA['baseline']['cv_seeds']):.0%})",
     [(f"{FA['final']['cv']:.0%} ({min(FA['final']['cv_seeds']):.0%}~{max(FA['final']['cv_seeds']):.0%})", {"bold": True})]],
    ["슛을 롱킥으로", f"{BC[2][0]}/55", [(f"{FC[2][0]}/55", {"bold": True})]],
], size=11, row_h=0.33, bold_first_col=True, head_h=0.34)
column_chart(s, 6.85, 3.95, 5.88, 2.45, ["롱킥", "패스", "슛"],
             [("베이스라인 MLP", [round(100 * BC[i][i] / sum(BC[i])) for i in range(3)]),
              ("최종 모델", [round(100 * FC[i][i] / sum(FC[i])) for i in range(3)])],
             ["B8C4CF", BLUE], "클래스별 채널 교차검증 정확도", maxv=100)
text(s, 6.85, 6.45, 5.88, 0.65, ["베이스라인 = 수업 코드 그대로(원본 좌표, 후처리·전처리 없음)를 최종 모델과 같은 테스트 9개·같은 교차검증으로 다시 돌린 값 (scripts/final_analysis.py).",
                                 "세 클래스 모두 올랐고, 가장 약한 슛도 35% → 55%."], size=10, color=GREY, space=2)

# ===== 03 분석과 시각화 (report/final_analysis/result.md) =====
def heat(c):
    """혼동표 칸 색: 맞힌 칸은 파랑, 틀린 칸은 빨강. 비율이 클수록 진하게."""
    f = {}
    for i in range(3):
        for j in range(3):
            r = c[i][j] / sum(c[i])
            base = (0, 108, 184) if i == j else (217, 83, 79)
            f[(i + 1, j + 1)] = "".join(f"{round(255 - (255 - v) * min(r, 1) * 0.75):02X}" for v in base)
    return f
s = titled(SEC3, "03  분석 · 혼동 행렬과 조건별 정확도")
text(s, X0, 1.68, 6.2, 0.35, [[("최종 모델 채널 교차검증 혼동 행렬 (행 = 정답, 5시드 합계)", {"bold": True, "color": BLUE})]], size=12.5)
table(s, X0, 2.08, [1.6, 1.5, 1.5, 1.5], [["정답 → 예측", "롱킥", "패스", "슛"]]
      + [[f"{k} ({sum(FC[i])})"] + [[(str(FC[i][j]), {"bold": True, "size": 15})] for j in range(3)] for i, k in enumerate(["롱킥", "패스", "슛"])],
      size=12, row_h=0.48, head_h=0.36, fills=heat(FC), bold_first_col=True)
TC = FA["final"]["test_conf"]
text(s, X0, 3.95, 6.2, 0.3, "테스트 9개 혼동 행렬", size=11, color=GREY)
table(s, X0, 4.25, [1.6, 1.5, 1.5, 1.5], [["정답 → 예측", "롱킥", "패스", "슛"]]
      + [[k] + [str(TC[i][j]) for j in range(3)] for i, k in enumerate(["롱킥", "패스", "슛"])],
      size=11, row_h=0.3, head_h=0.32, fills=heat(TC), bold_first_col=True)
card(s, X0, 5.62, 6.1, 1.48, "가장 자주 헷갈린 쌍: 슛 ↔ 롱킥", [
    f"- 슛을 롱킥으로 {FC[2][0]}/55번 ({FC[2][0] / 55:.0%}), 롱킥을 슛으로 {FC[0][2]}/70번. 패스는 거의 안 헷갈림 ({FC[1][1]}/55).",
    "- 슛 11개 중 5개(7mlc 3개, nextmotivation, soccerfactorytv 2:09)는 5시드 모두 틀리고, 나머지 6개는 모두 맞힘 → 클립 단위로 갈린다.",
], size=10.5, title_size=13, space=2)
G = FA["groups"]
table(s, 7.0, 1.72, [3.25, 1.0, 1.48], [["조건 (교차검증 36개 클립)", "정확도", "클립 수"]]
      + [[g, [(f"{v['acc']:.0%}", {"bold": True})], f"{v['n']}개"] for g, v in G.items()],
      size=10.5, row_h=0.36, head_h=0.34)
card(s, 7.0, 4.42, 5.73, 2.68, "다른 사람·각도·환경에서는", [
    "- 옆에서 찍은 클립이 더 틀린다 (67% vs 79%). 단 옆 9개 중 5개가 슛이라 슛의 어려움과 섞여 있다.",
    "- 왼발은 71%로 오른발(77%)과 비슷하다. 좌표를 뒤집지 않고 차는 다리를 자동으로 골라서 크게 무너지지 않음 (왼발은 7개뿐).",
    "- fps(30 vs 25·60)에 따른 차이는 없다.",
    "- 테스트에서도 옆에서 찍은 4개 중 2개(mattbrooks, noemie)를 틀렸다. 정면·뒤 5개 중에서는 1개 → 옆 촬영, 자세가 흐트러진 슛, 세게 차는 패스에서 틀릴 것이다.",
], size=10.5, title_size=13, space=2)

# 틀린 테스트 클립 그림: test_grid.png(3×3, 칸 520×364)에서 잘라 낸다
from PIL import Image
grid = Image.open(A / "test_grid.png")
for idx, stem in [(5, "noemie"), (6, "mattbrooks"), (7, "soccerfactorytv")]:
    grid.crop(((idx % 3) * 520, (idx // 3) * 364, (idx % 3 + 1) * 520, (idx // 3 + 1) * 364)).save(A / f"wrong_{stem}.png")
s = titled(SEC3, "03  분석 · 틀린 테스트 클립 다시 보기")
WR = [("mattbrooks", "슛 → 롱킥 (0.59)",
       ["- 데이터: 작성자가 보기에 자세가 무너진, 좋지 않은 슛이다.",
        "- 모델: 차는 순간의 특징값 18개 중 롱킥 평균에 확실히 더 가까운 값은 없다 → 한 순간이 아니라 앞뒤 흐름에서 롱킥으로 봤고, 확신도도 낮다."]),
      ("soccerfactorytv", "슛 → 롱킥 (0.64)",
       ["- 데이터: 역시 자세가 무너진 슛. 같은 사람의 학습 클립(2:09)도 교차검증 5번 모두 롱킥으로 봤다.",
        "- 모델: 같은 사람의 클립이 학습·검증 쪽에 있는데도 맞히지 못했다 → 이 사람의 슛이 다른 학습 슛과 다르다."]),
      ("noemie", "패스 → 롱킥 (0.45)",
       ["- 데이터: 짧게 미는 패스(정의)보다 세게 찬다. 상체가 뒤로 눕고(-5.8° vs 패스 평균 +3.6°) 발목을 편다(115° vs 92°).",
        "- 모델: 골반 회전·팔 벌림·디딤발 무릎도 롱킥 평균에 더 가깝다 → 정의 경계에 있는 클립."])]
for i, (stem, head, body) in enumerate(WR):
    x = X0 + i * 4.11
    picture(s, A / f"wrong_{stem}.png", x, 1.72, w=3.9)
    box(s, x, 4.5, 3.9, 1.5, CARD)
    text(s, x + 0.12, 4.55, 3.66, 0.35, [[(stem + "  ", {"bold": True, "color": BLUE, "size": 12.5}), (head, {"bold": True, "color": NG, "size": 12})]])
    text(s, x + 0.12, 4.9, 3.66, 1.1, body, size=9.5, space=2)
box(s, X0, 6.08, W0, 1.04, CARD)
text(s, X0 + 0.2, 6.12, 2.0, 0.4, [[("시간이 더 있다면", {"bold": True, "color": BLUE, "size": 13})]])
text(s, X0 + 0.2, 6.45, W0 - 0.4, 0.66, [
    "- 슛 데이터를 늘린다: 실험 3에서 학습 슛을 2개 더하자 슛→롱킥이 31 → 25로 줄었다.",
    "- 공의 궤적을 입력에 더한다: 롱킥과 슛은 공이 뜨는 높이로 갈리는데, 키포인트에는 공이 없다.",
    "- 무너진 자세를 따로 찾는다 (목표 ②): 학습 클래스 평균과 먼 클립을 '이상한 자세'로 표시한다.",
], size=10, space=1)

s = titled(SEC3, "03  시각화 · 예측을 어떻게 보여 주나")
picture(s, A / "test_grid.png", X0, 1.7, w=7.2)
card(s, 8.4, 1.72, 4.33, 2.3, "왜 클립 단위로 보여 주나", [
    "- 수집 규칙상 클립 하나 = 킥 한 번 = 정답 하나.",
    "- 모델도 킥 앞뒤 조각 2개의 확률 평균으로 클립마다 한 번 판단한다. 프레임마다 보여 주면 킥과 상관없는 달려오는 구간(전처리 전 조각의 77%)의 예측까지 섞인다.",
], size=10.5, title_size=13, space=2)
card(s, 8.4, 4.12, 4.33, 2.98, "화면에서 보이는 것", [
    "- 무엇을 분류하나: 차는 순간 프레임 + 예측한 킥 종류.",
    "- 틀린 순간: 틀리면 빨강, 맞으면 초록. 정답도 같이 적는다.",
    "- 확신도: 예측 확률(%)과 롱킥/패스/슛 세 확률.",
    "- 데모 영상(MP4)과 3D 데모(scripts/p5_demo_viser.py)도 같은 정보를 보여 준다.",
], size=10.5, title_size=13, space=2)
text(s, X0, 6.8, 7.6, 0.3, "그림: 테스트 9개의 차는 순간 (위 롱킥, 가운데 패스, 아래 슛). 최종 모델 6/9.", size=10, color=GREY)

# ===== 04 재현성 =====
s = titled(SEC4, "04  재현성 · 실행 방법")
code = box(s, X0, 1.75, 7.6, 5.35, "263238", radius=0.03)
lines = [("# Python 3.10 · pip install -r requirements.txt · 저장소 최상위에서", "9FB3BF"),
         (".venv\\Scripts\\python.exe scripts\\run_classify.py", "E0E6EA"), ("#   베이스라인: 수업 코드 p1 → p2 → p3 → p4 그대로", "9FB3BF"),
         (".venv\\Scripts\\python.exe scripts\\exp0v2b_test9.py", "E0E6EA"), ("#   실험 0: 테스트 9개, 원본 vs 과제 2 후처리", "9FB3BF"),
         (".venv\\Scripts\\python.exe scripts\\exp1v2_preprocess.py", "E0E6EA"), ("#   실험 1: 후처리 + 전처리", "9FB3BF"),
         (".venv\\Scripts\\python.exe scripts\\exp2v2_features.py", "E0E6EA"), ("#   실험 2: 킥 특징값", "9FB3BF"),
         (".venv\\Scripts\\python.exe scripts\\exp3v2b_test_swap.py", "E0E6EA"), ("#   실험 3: + 정의 특징값 (테스트 슛 2개 바꿈)", "9FB3BF"),
         (".venv\\Scripts\\python.exe scripts\\exp3v2c_ideal_test.py", "E0E6EA"), ("#   실험 4: 테스트 슛을 이상적인 슛 3개로", "9FB3BF"),
         (".venv\\Scripts\\python.exe scripts\\final_analysis.py", "E0E6EA"), ("#   베이스라인 비교 · 혼동 행렬 · 조건별 정확도 · 그림", "9FB3BF"),
         (".venv\\Scripts\\python.exe scripts\\train_final.py", "E0E6EA"), ("#   최종 모델 학습·저장 → checkpoints/final_exp3b.pth", "9FB3BF"),
         (".venv\\Scripts\\python.exe scripts\\p5_demo_viser.py", "E0E6EA"), ("#   3D 데모 (영상 필요 없음)", "9FB3BF"),
         (".venv\\Scripts\\python.exe scripts\\make_demo_video.py", "E0E6EA"), ("#   데모 영상 MP4 (클립 영상 필요)", "9FB3BF"),
         ("#   결과: report/v2_exp*/, report/final_analysis/, report/EXPERIMENTS.md", "9FB3BF")]
tf = code.text_frame; tf.word_wrap = True
for side in ("left", "right", "top"):
    setattr(tf, f"margin_{side}", Inches(0.2))
tf.vertical_anchor = MSO_ANCHOR.TOP
for i, (ln, c) in enumerate(lines):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.alignment = PP_ALIGN.LEFT; p.space_after = Pt(2)
    r = p.add_run(); r.text = ln; r.font.size = Pt(11); r.font.name = "Courier New"; r.font.color.rgb = rgb(c)
card(s, 8.4, 1.75, 4.33, 2.75, "레포에 있는 것", [
    "- README: 설치 · 학습 · 데모 · 결과 요약 · 재현 순서",
    "- requirements.txt (README 옆)",
    "- 코드 (수업 코드는 그대로, 실험마다 새 파일)",
    "- 학습된 모델 checkpoints/final_exp3b.pth",
    "- 키포인트 .npz와 라벨(폴더 이름), 클립 fps"], size=11)
card(s, 8.4, 4.65, 4.33, 2.45, "영상 없이 재현", [
    "- 원본·클립·데모 영상은 올리지 않는다 (.gitignore).",
    "- 학습·평가는 키포인트와 clip_fps.json만으로 돌아간다. 영상 폴더를 숨기고 실험 3을 다시 돌려 같은 결과(6/9, 76%)를 확인했다.",
    "- 영상이 필요하면 data/source/cut_sheet_clips.py로 다시 받는다."], size=11)

order.append(THANKS)

# 슬라이드 순서 정리
lst = prs.slides._sldIdLst
ids = {sl.slide_id: el for el, sl in zip(list(lst), prs.slides)}
want = [ids[sl.slide_id] for sl in order]
for el in list(lst):
    lst.remove(el)
    if el not in want:              # 쓰지 않은 구역 틀
        prs.part.drop_rel(el.rId)
for el in want:
    lst.append(el)
assert len(order) == len(prs.slides)
out = HERE / "Final_Report_draft.pptx"
prs.save(out)
print(out, len(order), "slides")
