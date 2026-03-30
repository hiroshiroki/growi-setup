"""
GROWIエンジニア向け説明資料 - 編集可能なPPTX生成スクリプト
python-pptxを使用してテキスト編集可能なスライドを生成する
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# ---- カラーパレット ----
BG_DARK      = RGBColor(0x0f, 0x17, 0x2a)   # スライド背景
BG_CARD      = RGBColor(0x1e, 0x29, 0x3b)   # コードブロック背景
ACCENT_BLUE  = RGBColor(0x38, 0xbd, 0xf8)   # 見出し
ACCENT_LIGHT = RGBColor(0x7d, 0xd3, 0xfc)   # サブ見出し・表ヘッダー
TH_BG        = RGBColor(0x1e, 0x3a, 0x5f)   # 表ヘッダー背景
TD_ALT       = RGBColor(0x0f, 0x2a, 0x45)   # 表偶数行背景
TEXT_MAIN    = RGBColor(0xe2, 0xe8, 0xf0)   # 本文テキスト
TEXT_CODE    = RGBColor(0x86, 0xef, 0xac)   # コードテキスト
BORDER_BLUE  = RGBColor(0x0e, 0xa5, 0xe9)   # 罫線アクセント

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)


def new_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width  = SLIDE_W
    prs.slide_height = SLIDE_H
    return prs


def blank_slide(prs: Presentation):
    """真っ白なブランクレイアウトを追加"""
    layout = prs.slide_layouts[6]  # Blank
    slide  = prs.slides.add_slide(layout)
    # 背景色
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK
    return slide


def add_textbox(slide, left, top, width, height,
                text="", font_size=18, bold=False,
                color=TEXT_MAIN, align=PP_ALIGN.LEFT,
                wrap=True):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    txBox.word_wrap = wrap
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return txBox, tf


def add_paragraph(tf, text, font_size=16, bold=False,
                  color=TEXT_MAIN, align=PP_ALIGN.LEFT, space_before=6):
    from pptx.util import Pt as _Pt
    p = tf.add_paragraph()
    p.alignment = align
    p.space_before = _Pt(space_before)
    run = p.add_run()
    run.text = text
    run.font.size = _Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return p


def slide_header(slide, title: str):
    """共通タイトルバー"""
    # タイトル背景ライン
    line = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        Inches(0.4), Inches(0.25),
        Inches(12.53), Pt(2)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER_BLUE
    line.line.fill.background()

    # タイトルテキスト
    add_textbox(slide,
                Inches(0.4), Inches(0.3),
                Inches(12.5), Inches(0.6),
                text=title, font_size=28,
                bold=True, color=ACCENT_BLUE)


def add_bullet_tf(slide, left, top, width, height,
                  items: list, font_size=16, indent_size=20):
    """箇条書きテキストボックス"""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    txBox.word_wrap = True
    tf = txBox.text_frame
    tf.word_wrap = True
    first = True
    for item in items:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.space_before = Pt(4)
        run = p.add_run()
        run.text = item
        run.font.size = Pt(font_size)
        run.font.color.rgb = TEXT_MAIN
    return txBox


def add_table(slide, left, top, width, rows_data, col_widths=None):
    """スタイル付きテーブル rows_data[0] = ヘッダー行"""
    rows  = len(rows_data)
    cols  = len(rows_data[0])
    row_h = Inches(0.38)

    tbl = slide.shapes.add_table(rows, cols, left, top, width, row_h * rows).table

    if col_widths:
        for i, w in enumerate(col_widths):
            tbl.columns[i].width = w

    for r_idx, row_data in enumerate(rows_data):
        for c_idx, cell_text in enumerate(row_data):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = str(cell_text)

            # 背景色
            fill = cell.fill
            fill.solid()
            if r_idx == 0:
                fill.fore_color.rgb = TH_BG
            elif r_idx % 2 == 0:
                fill.fore_color.rgb = TD_ALT
            else:
                fill.fore_color.rgb = RGBColor(0x0f, 0x17, 0x2a)

            # フォント
            for para in cell.text_frame.paragraphs:
                para.alignment = PP_ALIGN.LEFT
                for run in para.runs:
                    run.font.size  = Pt(13)
                    run.font.bold  = (r_idx == 0)
                    run.font.color.rgb = ACCENT_LIGHT if r_idx == 0 else TEXT_MAIN

    return tbl


def add_code_block(slide, left, top, width, height, code_lines: list, font_size=11):
    """コードブロック（背景付きテキストボックス）"""
    # 背景矩形
    rect = slide.shapes.add_shape(
        1, left, top, width, height
    )
    rect.fill.solid()
    rect.fill.fore_color.rgb = BG_CARD
    rect.line.color.rgb = BORDER_BLUE

    # テキスト
    txBox = slide.shapes.add_textbox(
        left + Inches(0.15), top + Inches(0.1),
        width - Inches(0.3), height - Inches(0.2)
    )
    txBox.word_wrap = False
    tf = txBox.text_frame
    tf.word_wrap = False
    first = True
    for line in code_lines:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        run = p.add_run()
        run.text = line
        run.font.size  = Pt(font_size)
        run.font.color.rgb = TEXT_CODE
        run.font.name  = "Consolas"


# ============================================================
# スライド生成
# ============================================================

def slide_title(prs):
    """1. タイトルスライド"""
    slide = blank_slide(prs)

    # アクセントライン
    line = slide.shapes.add_shape(1,
        Inches(1.5), Inches(2.8), Inches(10.3), Pt(3))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER_BLUE
    line.line.fill.background()

    add_textbox(slide,
                Inches(1.5), Inches(1.5), Inches(10), Inches(1.1),
                "GROWI", font_size=60, bold=True,
                color=ACCENT_BLUE, align=PP_ALIGN.CENTER)

    add_textbox(slide,
                Inches(1.5), Inches(2.9), Inches(10), Inches(0.8),
                "エンジニア向け説明資料", font_size=28,
                color=TEXT_MAIN, align=PP_ALIGN.CENTER)

    add_textbox(slide,
                Inches(1.5), Inches(3.8), Inches(10), Inches(0.5),
                "チームWikiシステム 構築・活用ガイド", font_size=18,
                color=ACCENT_LIGHT, align=PP_ALIGN.CENTER)

    add_textbox(slide,
                Inches(1.5), Inches(6.6), Inches(10), Inches(0.4),
                "2026-03-31", font_size=14,
                color=ACCENT_LIGHT, align=PP_ALIGN.CENTER)


def slide_agenda(prs):
    """2. アジェンダ"""
    slide = blank_slide(prs)
    slide_header(slide, "アジェンダ")

    items = [
        "1.  GROWIとは          — 概要・特徴",
        "2.  システム構成       — アーキテクチャ",
        "3.  主な機能           — 編集・検索・図表",
        "4.  ページ設計         — 推奨ディレクトリ構成",
        "5.  REST API連携       — 自動化・外部連携",
        "6.  AI機能             — ナレッジアシスタント",
        "7.  プラグイン         — 開発チーム向け拡張",
        "8.  セキュリティ・運用 — 設定・バックアップ",
    ]
    add_bullet_tf(slide, Inches(1.2), Inches(1.3),
                  Inches(10.9), Inches(5.5), items, font_size=20)


def slide_what_is_growi(prs):
    """3. GROWIとは"""
    slide = blank_slide(prs)
    slide_header(slide, "GROWIとは")

    # 左カラム - 概要
    add_textbox(slide, Inches(0.4), Inches(1.15), Inches(5.5), Inches(0.35),
                "概要", font_size=18, bold=True, color=ACCENT_LIGHT)

    left_items = [
        "・チームWikiシステム（OSS）",
        "・Markdownベースでページ作成・編集",
        "・Docker Composeで5分で構築",
        "・GitHub Stars: 2,000+",
        "・バージョン: v7.x",
    ]
    add_bullet_tf(slide, Inches(0.4), Inches(1.55),
                  Inches(5.5), Inches(1.8), left_items, font_size=16)

    add_textbox(slide, Inches(0.4), Inches(3.45), Inches(5.5), Inches(0.35),
                "特徴", font_size=18, bold=True, color=ACCENT_LIGHT)

    feat_items = [
        "・日本語フレンドリーなUI",
        "・ページ階層管理（パスベース）",
        "・Elasticsearch全文検索",
        "・Draw.io統合（図表埋め込み）",
    ]
    add_bullet_tf(slide, Inches(0.4), Inches(3.85),
                  Inches(5.5), Inches(1.5), feat_items, font_size=16)

    # 右カラム - ユースケース表
    add_textbox(slide, Inches(6.5), Inches(1.15), Inches(6.4), Inches(0.35),
                "ユースケース", font_size=18, bold=True, color=ACCENT_LIGHT)

    rows = [
        ["用途",       "内容"],
        ["開発ドキュメント", "設計・仕様・ADR"],
        ["運用手順書",   "インフラ・障害対応"],
        ["議事録管理",   "スプリント・MTG"],
        ["オンボーディング", "新メンバー向けガイド"],
        ["ナレッジ共有", "How-to・トラブル事例"],
    ]
    add_table(slide, Inches(6.5), Inches(1.55),
              Inches(6.4), rows,
              col_widths=[Inches(2.8), Inches(3.5)])


def slide_architecture(prs):
    """4. システム構成"""
    slide = blank_slide(prs)
    slide_header(slide, "システム構成")

    code = [
        "┌────────────────────────────────────────────────────┐",
        "│                  Docker Compose                    │",
        "│                                                    │",
        "│  ブラウザ                                          │",
        "│     │ :3000                                        │",
        "│     ▼                                              │",
        "│  ┌────────┐    ┌───────────┐   ┌──────────────┐   │",
        "│  │ GROWI  │───▶│  MongoDB  │   │Elasticsearch │   │",
        "│  │  v7.x  │    │   v8.0    │   │    v9.x      │   │",
        "│  │        │◀───│ (データ   │   │  (全文検索)  │   │",
        "│  └──┬─────┘    │  永続化)  │   └──────────────┘   │",
        "│     │          └───────────┘                       │",
        "│     ├──▶ pdf-converter :3010  (PDF一括エクスポート) │",
        "│     └──▶ draw.io        :8080  (図表編集)          │",
        "└────────────────────────────────────────────────────┘",
    ]
    add_code_block(slide, Inches(0.4), Inches(1.1),
                   Inches(7.5), Inches(4.0), code, font_size=12)

    rows = [
        ["サービス",     "イメージ",                   "役割"],
        ["app",          "growilabs/growi:7",           "WikiアプリUI"],
        ["mongo",        "mongo:8.0",                   "データ永続化"],
        ["elasticsearch","カスタムビルド",              "全文検索"],
        ["pdf-converter","growilabs/pdf-converter:1",   "PDFエクスポート"],
        ["drawio",       "jgraph/drawio",               "図表編集"],
    ]
    add_table(slide, Inches(8.1), Inches(1.1),
              Inches(4.8), rows,
              col_widths=[Inches(1.4), Inches(2.0), Inches(1.4)])


def slide_features(prs):
    """5. 主な機能"""
    slide = blank_slide(prs)
    slide_header(slide, "主な機能")

    # 左：編集機能
    add_textbox(slide, Inches(0.4), Inches(1.15), Inches(6.2), Inches(0.35),
                "編集機能", font_size=18, bold=True, color=ACCENT_LIGHT)
    edit_items = [
        "・Markdown記法（GFM拡張）",
        "・分割プレビュー（左入力・右表示）",
        "・D&Dファイル・画像アップロード",
        "・Draw.io図表の埋め込み",
        "・MathJax数式サポート",
        "・コメント機能",
        "",
        "内蔵プラグイン",
        "・$lsx()  — ページ階層ツリー表示",
        "・$gallery() — 添付ファイルギャラリー",
    ]
    add_bullet_tf(slide, Inches(0.4), Inches(1.55),
                  Inches(6.0), Inches(3.5), edit_items, font_size=15)

    # 右：検索
    add_textbox(slide, Inches(6.8), Inches(1.15), Inches(6.1), Inches(0.35),
                "検索機能", font_size=18, bold=True, color=ACCENT_LIGHT)
    search_rows = [
        ["記法",          "説明",     "例"],
        ["スペース区切り","AND検索",  "AWS EC2"],
        ['"..."',         "フレーズ", '"環境構築"'],
        ["-keyword",      "除外",     "手順書 -旧版"],
        ["prefix:",       "パス絞込", "prefix:/tech"],
    ]
    add_table(slide, Inches(6.8), Inches(1.55),
              Inches(6.1), search_rows,
              col_widths=[Inches(1.8), Inches(1.8), Inches(2.3)])

    # 右：ショートカット
    add_textbox(slide, Inches(6.8), Inches(3.9), Inches(6.1), Inches(0.35),
                "ショートカット", font_size=18, bold=True, color=ACCENT_LIGHT)
    sc_rows = [
        ["キー",      "動作"],
        ["e",         "ページ編集開始"],
        ["Ctrl+S",    "保存"],
        ["Esc",       "編集キャンセル"],
    ]
    add_table(slide, Inches(6.8), Inches(4.3),
              Inches(6.1), sc_rows,
              col_widths=[Inches(2.0), Inches(4.0)])


def slide_page_design(prs):
    """6. ページ設計"""
    slide = blank_slide(prs)
    slide_header(slide, "ページ設計（推奨構成）")

    tree = [
        "/",
        "├── projects/                    ← プロジェクト別ナレッジ",
        "│   └── project-a/",
        "│       ├── overview             # 概要・目的・メンバー",
        "│       ├── spec/                # 仕様・要件定義",
        "│       ├── architecture/        # 設計・構成図（Draw.io活用）",
        "│       ├── dev/                 # 開発ガイド・環境構築手順",
        "│       ├── ops/                 # 運用・障害対応手順",
        "│       ├── decisions/           # ADR（技術的意思決定の記録）",
        "│       └── minutes/             # 議事録（YYYY-MM-DD形式）",
        "│",
        "├── tech/                        ← 技術資産（プロジェクト横断）",
        "│   ├── standards/               # コーディング規約・設計標準",
        "│   ├── how-to/                  # 技術的なHow-to・チュートリアル",
        "│   ├── infra/                   # インフラ・環境構成",
        "│   └── troubleshooting/         # 障害・トラブル事例集",
        "│",
        "└── team/                        ← チーム共通",
        "    └── onboarding/              # 新メンバー向け導入ガイド",
    ]
    add_code_block(slide, Inches(0.4), Inches(1.1),
                   Inches(12.5), Inches(5.3), tree, font_size=12)

    add_textbox(slide, Inches(0.4), Inches(6.55), Inches(12.5), Inches(0.5),
                "設計のポイント: URLがそのままドキュメント階層になるため、パスを見ただけで「何が書いてあるか」わかる命名を心がける",
                font_size=13, color=ACCENT_LIGHT)


def slide_api(prs):
    """7. REST API連携"""
    slide = blank_slide(prs)
    slide_header(slide, "REST API連携")

    add_textbox(slide, Inches(0.4), Inches(1.1), Inches(3), Inches(0.35),
                "認証方式", font_size=18, bold=True, color=ACCENT_LIGHT)
    auth_code = [
        '# アクセストークン（推奨）: スコープ設定可・個別無効化可',
        'curl -H "Authorization: Bearer <token>" http://localhost:3000/_api/v3/...',
    ]
    add_code_block(slide, Inches(0.4), Inches(1.5),
                   Inches(12.5), Inches(0.85), auth_code, font_size=12)

    # 左：エンドポイント一覧
    add_textbox(slide, Inches(0.4), Inches(2.55), Inches(6.5), Inches(0.35),
                "主なエンドポイント", font_size=18, bold=True, color=ACCENT_LIGHT)
    ep_rows = [
        ["操作",          "メソッド", "パス"],
        ["最近のページ一覧", "GET",   "/_api/v3/pages/recent"],
        ["ページ作成",    "POST",     "/_api/v3/page/"],
        ["ページ更新",    "PUT",      "/_api/v3/page/"],
        ["ページ存在確認","GET",      "/_api/v3/page/exist?path="],
        ["ヘルスチェック","GET",      "/_api/v3/healthcheck"],
    ]
    add_table(slide, Inches(0.4), Inches(2.95),
              Inches(6.5), ep_rows,
              col_widths=[Inches(1.8), Inches(1.0), Inches(3.6)])

    # 右：Pythonサンプル
    add_textbox(slide, Inches(7.2), Inches(2.55), Inches(5.7), Inches(0.35),
                "一括ページ作成（Python）", font_size=18, bold=True, color=ACCENT_LIGHT)
    py_code = [
        "import json, urllib.request",
        "",
        'TOKEN = "your-token"',
        'BASE  = "http://localhost:3000/_api/v3/page/"',
        "",
        "def create_page(path, body):",
        '    data = json.dumps({',
        '        "path": path,',
        '        "body": body,',
        '        "grant": 1  # 1=全員公開',
        "    }).encode()",
        "    req = urllib.request.Request(",
        "        BASE, data=data,",
        '        headers={"Authorization":',
        '            f"Bearer {TOKEN}",',
        '            "Content-Type": "application/json"},',
        '        method="POST")',
        "    urllib.request.urlopen(req)",
    ]
    add_code_block(slide, Inches(7.2), Inches(2.95),
                   Inches(5.7), Inches(3.8), py_code, font_size=11)


def slide_ai(prs):
    """8. AI機能"""
    slide = blank_slide(prs)
    slide_header(slide, "AI機能（v7.1以降）")

    # 左：機能説明
    add_textbox(slide, Inches(0.4), Inches(1.15), Inches(6.2), Inches(0.35),
                "ナレッジアシスタント", font_size=18, bold=True, color=ACCENT_LIGHT)
    na_items = [
        "・GROWIページをRAGとして活用",
        "・チャット形式で質問・回答",
        "・最大 3,000ページ を参照",
        "・チャット履歴保持（3日間）",
        "",
        "活用例:",
        "  「環境構築の手順は？」",
        "  「EC2インスタンス作成方法は？」",
        "  「コーディング規約を教えて」",
    ]
    add_bullet_tf(slide, Inches(0.4), Inches(1.55),
                  Inches(6.0), Inches(2.5), na_items, font_size=15)

    add_textbox(slide, Inches(0.4), Inches(4.1), Inches(6.2), Inches(0.35),
                "エディターアシスタント", font_size=18, bold=True, color=ACCENT_LIGHT)
    ea_items = [
        "・編集中にAIが文章生成",
        "・選択テキストの書き換え指示",
        "・「議事録を表形式に整理して」",
    ]
    add_bullet_tf(slide, Inches(0.4), Inches(4.5),
                  Inches(6.0), Inches(1.2), ea_items, font_size=15)

    # 右：セットアップ
    add_textbox(slide, Inches(6.8), Inches(1.15), Inches(6.1), Inches(0.35),
                "セットアップ", font_size=18, bold=True, color=ACCENT_LIGHT)
    setup_code = [
        "# docker-compose.yml",
        "environment:",
        "  - AI_ENABLED=true",
        "  - OPENAI_SERVICE_TYPE=openai",
        "  - OPENAI_API_KEY=${OPENAI_API_KEY}",
        "  - OPENAI_CHAT_ASSISTANT_MODEL=gpt-4o-mini",
    ]
    add_code_block(slide, Inches(6.8), Inches(1.55),
                   Inches(6.1), Inches(1.7), setup_code, font_size=13)

    add_textbox(slide, Inches(6.8), Inches(3.45), Inches(6.1), Inches(0.35),
                "対応サービス", font_size=18, bold=True, color=ACCENT_LIGHT)
    svc_rows = [
        ["サービス",     "サポート"],
        ["OpenAI API",   "✅ 公式サポート"],
        ["Azure OpenAI", "🔜 対応予定"],
        ["AWS Bedrock",  "⚠️ LiteLLM経由（非公式）"],
    ]
    add_table(slide, Inches(6.8), Inches(3.85),
              Inches(6.1), svc_rows,
              col_widths=[Inches(2.5), Inches(3.5)])

    # 警告
    add_textbox(slide, Inches(6.8), Inches(5.3), Inches(6.1), Inches(0.8),
                "⚠️ 機密ページをアシスタント参照対象に含めると、ページ権限を持たないユーザーにも情報が漏れる可能性あり",
                font_size=13, color=RGBColor(0xfb, 0xbf, 0x24))


def slide_plugins(prs):
    """9. プラグイン"""
    slide = blank_slide(prs)
    slide_header(slide, "プラグイン（開発チーム向け）")

    add_textbox(slide, Inches(0.4), Inches(1.1), Inches(12.5), Inches(0.4),
                "インストール方法: 管理画面 → プラグイン → GitHubリポジトリのURLを入力するだけ",
                font_size=15, color=ACCENT_LIGHT)

    add_textbox(slide, Inches(0.4), Inches(1.65), Inches(12.5), Inches(0.35),
                "推奨プラグイン", font_size=18, bold=True, color=ACCENT_LIGHT)
    plugin_rows = [
        ["優先度", "プラグイン",                 "活用シーン"],
        ["★★★",  "datatables",                  "バグ管理表・機能一覧にフィルタ/ソート/CSV出力"],
        ["★★★",  "copy-code-to-clipboard",       "手順書コードブロックにワンクリックコピーボタン"],
        ["★★☆",  "gantt（コミュニティ）",        "スプリント計画・マイルストーン管理をWiki内で完結"],
        ["★★☆",  "quickchart（コミュニティ）",   "バーンダウンチャート・テスト結果グラフをMarkdownで描画"],
        ["★☆☆",  "templates-for-office",         "障害報告・リリースノートのテンプレートを標準化"],
    ]
    add_table(slide, Inches(0.4), Inches(2.05),
              Inches(12.5), plugin_rows,
              col_widths=[Inches(0.9), Inches(2.8), Inches(8.6)])

    add_textbox(slide, Inches(0.4), Inches(4.55), Inches(12.5), Inches(0.35),
                "内蔵済み（追加不要）", font_size=18, bold=True, color=ACCENT_LIGHT)
    builtin_rows = [
        ["プラグイン",       "記法",                             "用途"],
        ["lsx",              "$lsx(/projects/project-a)",        "ページ階層をツリー一覧表示"],
        ["attachment-refs",  "$gallery()",                       "添付ファイルをギャラリー表示"],
    ]
    add_table(slide, Inches(0.4), Inches(4.95),
              Inches(12.5), builtin_rows,
              col_widths=[Inches(1.8), Inches(3.5), Inches(7.0)])


def slide_security_ops(prs):
    """10. セキュリティ・運用"""
    slide = blank_slide(prs)
    slide_header(slide, "セキュリティ・運用")

    # 左：セキュリティ
    add_textbox(slide, Inches(0.4), Inches(1.15), Inches(6.0), Inches(0.35),
                "セキュリティ設定", font_size=18, bold=True, color=ACCENT_LIGHT)
    sec_code = [
        "# 初回起動前に必ず変更",
        "- PASSWORD_SEED=<openssl rand -hex 32>",
        "",
        "# 強制プライベートモード（推奨）",
        "- FORCE_WIKI_MODE='private'",
        "",
        "# APIキーは .env で管理",
        "- OPENAI_API_KEY=${OPENAI_API_KEY}",
    ]
    add_code_block(slide, Inches(0.4), Inches(1.55),
                   Inches(6.0), Inches(2.3), sec_code, font_size=13)

    add_textbox(slide, Inches(0.4), Inches(4.0), Inches(6.0), Inches(0.35),
                "管理画面での設定", font_size=16, bold=True, color=ACCENT_LIGHT)
    sec_items = [
        "・ゲストアクセス → 無効",
        "・ユーザー登録 → 招待制",
        "・全文検索インデックス → 初回構築必須",
    ]
    add_bullet_tf(slide, Inches(0.4), Inches(4.4),
                  Inches(6.0), Inches(1.2), sec_items, font_size=15)

    # 右：運用コマンド
    add_textbox(slide, Inches(6.8), Inches(1.15), Inches(6.1), Inches(0.35),
                "運用コマンド", font_size=18, bold=True, color=ACCENT_LIGHT)
    ops_code = [
        "# 起動 / 停止",
        "docker compose up -d",
        "docker compose down",
        "",
        "# ログ確認",
        "docker compose logs -f app",
        "",
        "# 状態確認",
        "docker compose ps",
    ]
    add_code_block(slide, Inches(6.8), Inches(1.55),
                   Inches(6.1), Inches(2.3), ops_code, font_size=13)

    add_textbox(slide, Inches(6.8), Inches(4.0), Inches(6.1), Inches(0.35),
                "バックアップ", font_size=16, bold=True, color=ACCENT_LIGHT)
    bk_code = [
        "# MongoDB バックアップ",
        "docker compose exec mongo mongodump --out /dump",
        "docker cp growi-mongo-1:/dump ./backup-$(date +%Y%m%d)",
        "",
        "# リストア",
        "docker cp ./backup-YYYYMMDD growi-mongo-1:/dump",
        "docker compose exec mongo mongorestore /dump",
    ]
    add_code_block(slide, Inches(6.8), Inches(4.4),
                   Inches(6.1), Inches(2.0), bk_code, font_size=12)


def slide_summary(prs):
    """11. まとめ"""
    slide = blank_slide(prs)
    slide_header(slide, "まとめ")

    rows = [
        ["機能カテゴリ",   "ポイント"],
        ["構築",          "Docker Composeで即起動、MongoDB+ES構成"],
        ["編集",          "Markdown+Draw.io、D&Dアップロード"],
        ["検索",          "Elasticsearch全文検索、豊富な検索オプション"],
        ["API",           "Bearer認証、Pythonで一括操作可能"],
        ["AI",            "RAGベースのナレッジアシスタント（v7.1以降）"],
        ["プラグイン",    "UIだけでインストール、datatables等が強力"],
        ["セキュリティ",  "PASSWORD_SEED変更・プライベートモード必須"],
    ]
    # テーブルを横方向センタリング
    tbl_w = Inches(9.0)
    tbl_l = (SLIDE_W - tbl_w) / 2
    add_table(slide, tbl_l, Inches(1.3),
              tbl_w, rows,
              col_widths=[Inches(2.2), Inches(6.6)])

    # 参考リンク（左揃え）
    add_textbox(slide, Inches(0.4), Inches(5.4), Inches(12.5), Inches(0.35),
                "参考リンク", font_size=16, bold=True, color=ACCENT_LIGHT)
    link_items = [
        "・GROWI公式ドキュメント: https://docs.growi.org/ja/",
        "・GROWI GitHub: https://github.com/growilabs/growi",
        "・REST API v3: https://docs.growi.org/en/api/rest-v3.html",
    ]
    add_bullet_tf(slide, Inches(0.4), Inches(5.8),
                  Inches(12.5), Inches(1.2), link_items, font_size=14)


# ============================================================
# メイン
# ============================================================

def main():
    prs = new_prs()

    slide_title(prs)
    slide_agenda(prs)
    slide_what_is_growi(prs)
    slide_architecture(prs)
    slide_features(prs)
    slide_page_design(prs)
    slide_api(prs)
    slide_ai(prs)
    slide_plugins(prs)
    slide_security_ops(prs)
    slide_summary(prs)

    out = "/home/hiroshiroki/project/growi/docs/GROWI_Engineer_Guide_editable.pptx"
    prs.save(out)
    print(f"保存完了: {out}")
    print(f"スライド数: {len(prs.slides)}")


if __name__ == "__main__":
    main()
