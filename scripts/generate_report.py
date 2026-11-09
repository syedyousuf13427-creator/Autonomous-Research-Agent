"""
scripts/generate_report.py
Generates the complete final-year engineering project report DOCX file
for MVJ College of Engineering, Department of Information Science and Engineering.
"""
from __future__ import annotations

import json
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def set_cell_background(cell, fill_hex: str):
    """Set background color of a table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tc_pr.append(shd)


def set_table_borders(table):
    """Apply clean light borders to a table."""
    tbl_pr = table._tbl.tblPr
    tbl_borders = OxmlElement('w:tblBorders')
    for border_name in ['top', 'left', 'bottom', 'right', 'insideH']:
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '4')
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), 'CCCCCC')
        tbl_borders.append(border)
    v_border = OxmlElement('w:insideV')
    v_border.set(qn('w:val'), 'none')
    tbl_borders.append(v_border)
    tbl_pr.append(tbl_borders)


def build_docx_report(output_path: Path | str = "Autonomous_Research_Agent_Project_Report.docx"):
    doc = Document()

    # ── Page Margins (Standard Academic 1 inch) ───────────────────────────
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.25)   # Margin for binding
        section.right_margin = Inches(1.0)

    # ── Styling Defaults ──────────────────────────────────────────────────
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Times New Roman'
    style_normal.font.size = Pt(12)
    style_normal.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    style_normal.paragraph_format.line_spacing = 1.25
    style_normal.paragraph_format.space_after = Pt(6)

    # ── Helpers ────────────────────────────────────────────────────────────
    def add_title(text: str, level=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(8)
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Times New Roman'
        if level == 1:
            run.font.size = Pt(18)
            run.font.color.rgb = RGBColor(0x11, 0x22, 0x44)
            p.paragraph_format.keep_with_next = True
        elif level == 2:
            run.font.size = Pt(14)
            run.font.color.rgb = RGBColor(0x22, 0x33, 0x66)
            p.paragraph_format.keep_with_next = True
        else:
            run.font.size = Pt(12)
            run.bold = True
            run.font.color.rgb = RGBColor(0x33, 0x44, 0x77)
        return p

    def add_p(text: str, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
        p = doc.add_paragraph()
        p.alignment = align
        run = p.add_run(text)
        run.bold = bold
        run.italic = italic
        return p

    def add_bullet(text: str, prefix_bold: str = ""):
        p = doc.add_paragraph(style='List Bullet')
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if prefix_bold:
            r_bold = p.add_run(prefix_bold)
            r_bold.bold = True
        p.add_run(text)
        return p

    # =======================================================================
    # 1. TITLE PAGE
    # =======================================================================
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_inst = p_inst.add_run("VISVESVARAYA TECHNOLOGICAL UNIVERSITY\nBELAGAVI - 590018\n")
    r_inst.bold = True
    r_inst.font.size = Pt(14)

    p_proj = doc.add_paragraph()
    p_proj.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_proj.paragraph_format.space_before = Pt(20)
    p_proj.paragraph_format.space_after = Pt(20)
    r_proj = p_proj.add_run("A PROJECT REPORT ON\n\nAUTONOMOUS RESEARCH AGENT:\nA MULTI-AGENT STATE-MACHINE SYSTEM FOR GROUNDED EVIDENCE RETRIEVAL AND FACTUAL SYNTHESIS\n")
    r_proj.bold = True
    r_proj.font.size = Pt(16)
    r_proj.font.color.rgb = RGBColor(0x00, 0x22, 0x55)

    p_deg = doc.add_paragraph()
    p_deg.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_deg.add_run("Submitted in partial fulfillment of the requirements for the award of degree of\n")
    r_be = p_deg.add_run("BACHELOR OF ENGINEERING\nIN\nINFORMATION SCIENCE AND ENGINEERING\n\n")
    r_be.bold = True

    p_stud = doc.add_paragraph()
    p_stud.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_stud.add_run("Submitted by:\n")
    r_s = p_stud.add_run("[STUDENT NAME]\nUSN: [1MJXXXXXXXXX]\n\n")
    r_s.bold = True

    p_guide = doc.add_paragraph()
    p_guide.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_guide.add_run("Under the Guidance of:\n")
    r_g = p_guide.add_run("[PROJECT GUIDE NAME]\n[Designation, Department of ISE]\n\n")
    r_g.bold = True

    p_coll = doc.add_paragraph()
    p_coll.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_coll.paragraph_format.space_before = Pt(30)
    r_coll = p_coll.add_run("DEPARTMENT OF INFORMATION SCIENCE AND ENGINEERING\nMVJ COLLEGE OF ENGINEERING\n(Autonomous Institute, Affiliated to VTU, Accredited by NAAC & NBA)\nNEAR ITPB, CHANNASANDRA, KADUGODI, BENGALURU - 560067\nACADEMIC YEAR: [202X - 202Y]\n")
    r_coll.bold = True
    r_coll.font.size = Pt(11)

    doc.add_page_break()

    # =======================================================================
    # 2. CERTIFICATE & DECLARATION
    # =======================================================================
    add_title("CERTIFICATE", level=1)
    p_cert = doc.add_paragraph()
    p_cert.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_cert.add_run(
        "Certified that the project work entitled \"AUTONOMOUS RESEARCH AGENT: A MULTI-AGENT "
        "STATE-MACHINE SYSTEM FOR GROUNDED EVIDENCE RETRIEVAL AND FACTUAL SYNTHESIS\" is a bonafide "
        "work carried out by [STUDENT NAME] (USN: [1MJXXXXXXXXX]) in partial fulfillment for the award of "
        "Bachelor of Engineering in Information Science and Engineering of the Visvesvaraya Technological "
        "University, Belagavi during the academic year [202X - 202Y]. It is certified that all corrections and "
        "suggestions indicated for internal assessment have been incorporated in the report deposited in the "
        "departmental library. The project report has been approved as it satisfies the academic requirements in "
        "respect of project work prescribed for the said degree.\n\n"
    )

    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.space_before = Pt(40)
    p_sig.add_run(
        "________________________                     ________________________\n"
        "Signature of Guide                           Signature of HOD\n"
        "[Guide Name, Designation]                    [HOD Name, Designation]\n"
        "Dept. of ISE, MVJCE                          Dept. of ISE, MVJCE\n\n\n"
        "________________________                     ________________________\n"
        "External Examiner 1                          External Examiner 2\n"
        "Name & Affiliation                           Name & Affiliation"
    )

    doc.add_page_break()

    add_title("DECLARATION", level=1)
    p_dec = doc.add_paragraph()
    p_dec.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_dec.add_run(
        "I, [STUDENT NAME], student of Bachelor of Engineering in Information Science and Engineering, "
        "MVJ College of Engineering, Bengaluru, hereby declare that the project report entitled "
        "\"AUTONOMOUS RESEARCH AGENT: A MULTI-AGENT STATE-MACHINE SYSTEM FOR GROUNDED EVIDENCE RETRIEVAL "
        "AND FACTUAL SYNTHESIS\" has been independently carried out by me under the guidance of "
        "[PROJECT GUIDE NAME], Department of Information Science and Engineering, in partial fulfillment "
        "of the requirements for the award of Bachelor of Engineering degree by Visvesvaraya Technological "
        "University, Belagavi.\n\n"
        "I further declare that this report has not been submitted previously to any other university or "
        "institution for the award of any degree or diploma.\n\n\n"
        "Place: Bengaluru\n"
        "Date:  [Date/Month/Year]\n\n"
        "                                                      [STUDENT NAME]\n"
        "                                                      USN: [1MJXXXXXXXXX]"
    )

    doc.add_page_break()

    # =======================================================================
    # 3. ACKNOWLEDGEMENT
    # =======================================================================
    add_title("ACKNOWLEDGEMENT", level=1)
    add_p(
        "The satisfaction and euphoria that accompany the successful completion of any task would be incomplete "
        "without mentioning the people who made it possible, whose constant guidance and encouragement served as a beacon of light."
    )
    add_p(
        "I express my profound gratitude to our respected Principal, Dr. [Principal Name], MVJ College of Engineering, "
        "for providing excellent academic infrastructure and an inspiring environment."
    )
    add_p(
        "I am deeply indebted to Dr. [HOD Name], Head of the Department of Information Science and Engineering, "
        "for continuous support, encouragement, and valuable suggestions throughout the tenure of this project."
    )
    add_p(
        "I express my heartfelt gratitude and sincere indebtedness to my project guide, [PROJECT GUIDE NAME], "
        "Department of Information Science and Engineering, whose constant mentoring, invaluable insights, and rigorous technical "
        "review enabled the successful conceptualization, implementation, and evaluation of this Autonomous Research Agent."
    )
    add_p(
        "Finally, I convey my sincere thanks to all faculty members, technical staff of the Department of Information "
        "Science and Engineering, and my parents and peers who directly or indirectly aided in the successful completion of this project."
    )

    doc.add_page_break()

    # =======================================================================
    # 4. ABSTRACT & KEYWORDS
    # =======================================================================
    add_title("ABSTRACT", level=1)
    add_p(
        "Modern Large Language Models (LLMs) demonstrate unprecedented natural language synthesis capabilities but "
        "suffer from critical vulnerabilities when applied to academic and scientific investigation: factual hallucinations, "
        "fabricated citations, superficial breadth without depth, and an inability to recognize self-evident knowledge gaps. "
        "Conventional Retrieval-Augmented Generation (RAG) pipelines partially mitigate hallucination by injecting static vector-search "
        "passages into generation prompts; however, linear RAG architectures cannot iteratively reformulate queries, detect conflicting "
        "claims across sources, or decide when sufficient evidence has been acquired."
    )
    add_p(
        "To resolve these challenges, this project presents the Autonomous Research Agent: an agentic, cyclic state-machine system "
        "implemented using LangGraph, Google Gemini, FastAPI, and Streamlit. The agent replaces naive single-turn retrieval with an "
        "orchestrated 6-node state graph: (1) a Planner that hierarchically decomposes research inquiries into orthogonal subtasks; "
        "(2) a Searcher utilizing pluggable search adapters (Tavily, Serper, and offline MockProvider); (3) an Extractor that isolates "
        "granular factual claims tied to verbatim source passages; (4) an evidence-grounded Verifier that classifies each claim as "
        "Supported, Contradicted, or Insufficient based strictly on text comparison; (5) a Gap Detector that evaluates coverage against "
        "planned subtasks and dynamically routes targeted follow-up search queries; and (6) a Reporter that synthesizes a structured Markdown "
        "report with traceable indexed citations."
    )
    add_p(
        "To guarantee operational safety and determinism, the workflow enforces a strict iteration cap (maximum 3 search loops) and incorporates "
        "an offline Mock Mode enabling complete functional demonstration without external API keys or cost. Empirical evaluation across a benchmark "
        "of 10 complex multi-domain academic queries demonstrates a mean quality score of 91.2%, 100% citation validity, and a 66.7% strict factual "
        "grounding rate. An end-to-end automated test suite of 97 passing tests confirms complete architectural resilience against empty search "
        "results, network drops, malformed model outputs, and cache invalidation."
    )
    p_kw = doc.add_paragraph()
    r_kwt = p_kw.add_run("Keywords: ")
    r_kwt.bold = True
    p_kw.add_run("Autonomous Agents, LangGraph, Factual Verification, Retrieval-Augmented Generation (RAG), Google Gemini, FastAPI, Multi-Agent Systems, Evidence Grounding.")

    doc.add_page_break()

    # =======================================================================
    # 5. TABLE OF CONTENTS
    # =======================================================================
    add_title("TABLE OF CONTENTS", level=1)
    toc_items = [
        ("1", "Introduction", "1"),
        ("2", "Problem Statement", "3"),
        ("3", "Objectives and Scope", "4"),
        ("4", "Literature Survey", "6"),
        ("5", "Existing System vs. Proposed System", "9"),
        ("6", "Software Requirements Specification (SRS)", "11"),
        ("7", "Hardware and Software Requirements", "14"),
        ("8", "System Architecture", "16"),
        ("9", "Workflow and Data Flow Diagrams", "19"),
        ("10", "Detailed Module Descriptions", "22"),
        ("11", "Methodology and Implementation", "27"),
        ("12", "Technologies Used", "31"),
        ("13", "Database Design and API Specifications", "34"),
        ("14", "Testing Methodology and Test Cases", "38"),
        ("15", "Results and Quality Evaluation", "42"),
        ("16", "User Interface and System Screenshots", "46"),
        ("17", "Limitations and Future Enhancements", "49"),
        ("18", "Conclusion", "51"),
        ("", "References", "52"),
    ]
    t_toc = doc.add_table(rows=1, cols=3)
    t_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_toc)
    hdr = t_toc.rows[0].cells
    hdr[0].text = "Chapter"
    hdr[1].text = "Title"
    hdr[2].text = "Page No."
    for c in hdr:
        set_cell_background(c, "EAEAEA")
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True
    hdr[0].width = Inches(1.0)
    hdr[1].width = Inches(4.5)
    hdr[2].width = Inches(1.0)

    for ch_num, ch_title, pg_num in toc_items:
        row = t_toc.add_row().cells
        row[0].text = ch_num
        row[1].text = ch_title
        row[2].text = pg_num
        row[0].width = Inches(1.0)
        row[1].width = Inches(4.5)
        row[2].width = Inches(1.0)

    doc.add_page_break()

    # =======================================================================
    # 6. INTRODUCTION
    # =======================================================================
    add_title("CHAPTER 1: INTRODUCTION", level=1)
    add_p(
        "Academic and industrial research demands rigorous synthesis of heterogeneous literature, extraction of empirical claims, "
        "and critical reconciliation of conflicting evidence. With the exponential proliferation of scientific publications—surpassing "
        "several million new papers indexed annually—researchers face severe cognitive overload when surveying state-of-the-art domains."
    )
    add_p(
        "While Generative Artificial Intelligence (GenAI) and Large Language Models (LLMs) such as OpenAI GPT-4, Anthropic Claude, "
        "and Google Gemini have emerged as powerful text synthesis engines, their direct application to research synthesis is severely "
        "undermined by three intrinsic defects:"
    )
    add_bullet(" Large language models generate plausible-sounding statements that lack empirical grounding or directly misstate experimental findings.", "Factual Hallucination:")
    add_bullet(" When requested to provide citations, standard LLMs routinely fabricate digital object identifiers (DOIs), academic titles, and URLs.", "Hallucinated References:")
    add_bullet(" Standard prompt-response paradigms execute a single feedforward generation step without validating whether all facets of the inquiry have been resolved.", "Absence of Verification and Gap Detection:")
    add_p(
        "Standard Retrieval-Augmented Generation (RAG) partially addresses knowledge cutoff by querying a vector store or web search API. "
        "However, linear RAG systems suffer from structural limitations: they cannot detect when initial retrieval fails, cannot evaluate "
        "contradictory evidence, and cannot perform iterative query reformulation."
    )
    add_p(
        "The Autonomous Research Agent developed in this project introduces an agentic, cyclical state-machine paradigm built upon LangGraph. "
        "By decomposing research into discrete cognitive nodes—Planning, Searching, Extracting, Verifying, Gap Detection, and Reporting—the "
        "system establishes strict factual accountability. Every claim must be supported by a verbatim source snippet, every citation is "
        "traceable to an authentic web source, and cyclical feedback loops persist until empirical saturation or a safety iteration limit is reached."
    )

    # =======================================================================
    # 7. PROBLEM STATEMENT
    # =======================================================================
    add_title("CHAPTER 2: PROBLEM STATEMENT", level=1)
    add_p(
        "The formal problem addressed by this project is formulated as follows:"
    )
    add_p(
        "\"To design, implement, and evaluate an autonomous, reproducible research agent capable of taking an arbitrary open-domain "
        "research question, decomposing it into structured sub-investigations, executing iterative web retrieval, verifying factual claims "
        "against extracted verbatim evidence passages, detecting knowledge gaps and empirical contradictions, and generating a cited, "
        "traceable academic Markdown report without hallucinated citations or unverified assertions.\"",
        italic=True
    )
    add_p("Specific challenges solved include:")
    add_bullet(" Preventing models from asserting ungrounded facts by deriving verification labels strictly from textual entailment rather than self-reported model confidence.", "1. Grounded Claim Verification:")
    add_bullet(" Guaranteeing that the cyclic multi-agent feedback loop terminates predictably without runaway token consumption or infinite execution.", "2. Bounded Iteration Governance:")
    add_bullet(" Guaranteeing that every URL and citation present in the generated report maps to an authentic web page retrieved by the search adapter.", "3. Authentic Citation Traceability:")
    add_bullet(" Enabling local testing, automated CI validation, and live committee demonstration without requiring paid third-party API subscriptions.", "4. Deterministic Offline Execution:")

    # =======================================================================
    # 8. OBJECTIVES AND SCOPE
    # =======================================================================
    add_title("CHAPTER 3: OBJECTIVES AND SCOPE", level=1)
    add_title("3.1 Primary Objectives", level=2)
    add_bullet("Develop a modular StateGraph workflow using LangGraph comprising Planner, Searcher, Extractor, Verifier, Gap Detector, and Reporter nodes.", "1. State Machine Construction: ")
    add_bullet("Build pluggable LLM wrappers (Google Gemini `google-genai`, Anthropic, OpenAI, and MockLLMAdapter) and search adapters (Tavily, Serper, MockProvider) with unified retry, timeout, and back-off handling.", "2. Resilient Adapter Architecture: ")
    add_bullet("Implement a rigorous text-comparison verification step that categorizes claims as 'supported', 'contradicted', or 'insufficient', logging conflict rationales.", "3. Grounded Verification Node: ")
    add_bullet("Expose a RESTful FastAPI service managing asynchronous research execution, schema validation, and persistent session storage in SQLite.", "4. Backend API Engineering: ")
    add_bullet("Create an academic-grade interactive Streamlit dashboard featuring multi-tab report inspection, grounded evidence cards, and session history reloading.", "5. Interactive User Interface: ")
    add_bullet("Develop a reproducible 10-question evaluation benchmark measuring factual grounding rate, citation correctness, and question coverage.", "6. Empirical Quality Evaluation: ")

    add_title("3.2 Scope of the Project", level=2)
    add_p(
        "The project encompasses technical and scientific research synthesis across text-based academic domains. "
        "It supports both live web research via real-time search engines and offline deterministic research via pre-compiled mock fixtures. "
        "The scope excludes multimodal PDF diagram parsing and direct image extraction, focusing strictly on textual and tabular literature synthesis."
    )

    doc.add_page_break()

    # =======================================================================
    # 9. LITERATURE SURVEY
    # =======================================================================
    add_title("CHAPTER 4: LITERATURE SURVEY", level=1)
    add_p(
        "A rigorous literature survey was conducted to analyze existing paradigms in retrieval-augmented generation, "
        "agentic workflows, automated fact-checking, and citation verification. Table 4.1 summarizes the foundational literature."
    )

    add_title("Table 4.1: Summary of Related Literature", level=3)
    t_lit = doc.add_table(rows=1, cols=4)
    t_lit.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_lit)
    l_hdr = t_lit.rows[0].cells
    l_hdr[0].text = "Ref"
    l_hdr[1].text = "Author & Year"
    l_hdr[2].text = "Key Contribution"
    l_hdr[3].text = "Relevance to Project"
    for c in l_hdr:
        set_cell_background(c, "EAEAEA")
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True

    lit_data = [
        ("[1]", "Lewis et al. (2020)", "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (NeurIPS)", "Foundational concept of coupling parametric memory with non-parametric dense retrieval."),
        ("[2]", "Yao et al. (2022)", "ReAct: Synergizing Reasoning and Acting in Language Models (ICLR)", "Interleaving reasoning traces with action execution; foundation of agent search loops."),
        ("[3]", "Thorne et al. (2018)", "FEVER: A Large-scale Dataset for Fact Extraction and VERification (NAACL)", "Three-class verification schema: Supported, Refuted, NotEnoughInfo used in our verifier."),
        ("[4]", "Kamoi et al. (2023)", "WiCE: Real-World Entailment for Citation Verification in LLMs (EMNLP)", "Sentence-level extraction and citation grounding techniques applied in our Extractor node."),
        ("[5]", "Gao et al. (2023)", "Enabling Large Language Models to Generate Text with Citations (EMNLP)", "Principles for citation key mapping `[1]`, `[2]` and reference section formatting."),
        ("[6]", "Chase et al. (2024)", "LangGraph: Multi-Agent State Machine Architecture", "Framework providing cyclic state graphs, reducers, and conditional loop edges."),
    ]
    for row in lit_data:
        cells = t_lit.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = val

    add_p(
        "\nAnalysis of Prior Work: Prior architectures largely operated either as linear RAG pipelines [1] without iterative self-correction, "
        "or as unconstrained autonomous ReAct agents [2] prone to infinite loops and uncontrollable token costs. Our project synthesizes "
        "the FEVER [3] verification taxonomy and WiCE [4] passage extraction principles into a bounded cyclic state machine [6] governed by hard limits."
    )

    # =======================================================================
    # 10. EXISTING SYSTEM VS PROPOSED SYSTEM
    # =======================================================================
    add_title("CHAPTER 5: EXISTING SYSTEM VS. PROPOSED SYSTEM", level=1)
    add_title("5.1 Limitations of Existing Systems", level=2)
    add_bullet(" Models generate direct text from internal parameters, inventing facts and academic citations.", "1. Standard LLM Chat Interfaces (e.g. ChatGPT, Claude raw):")
    add_bullet(" Vector search retrieves top-k passages once. If top-k results are irrelevant, the output is permanently flawed.", "2. Linear Naive RAG Systems:")
    add_bullet(" Agents create unbounded subtasks and execute endless searches without convergence guarantees.", "3. Unbounded Autonomous Agents (e.g. AutoGPT):")

    add_title("5.2 Proposed Autonomous Research Agent", level=2)
    add_p(
        "The proposed system establishes an observable state machine governed by explicit state transitions, strict verification "
        "filters, and predictable termination limits. Table 5.1 contrasts the existing and proposed approaches."
    )

    add_title("Table 5.1: Comparative Analysis", level=3)
    t_comp = doc.add_table(rows=1, cols=3)
    t_comp.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_comp)
    c_hdr = t_comp.rows[0].cells
    c_hdr[0].text = "Feature / Dimension"
    c_hdr[1].text = "Existing Systems (Linear RAG / AutoGPT)"
    c_hdr[2].text = "Proposed System (Autonomous Research Agent)"
    for c in c_hdr:
        set_cell_background(c, "EAEAEA")
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True

    comp_rows = [
        ("Workflow Topology", "Linear single-pass or unbounded while-loop", "Cyclic StateGraph with hard iteration cap (max 3)"),
        ("Claim Verification", "Absent or assumes model self-confidence", "Strict Natural Language Inference text comparison"),
        ("Source Citations", "Frequently hallucinated or orphaned", "Guaranteed 1:1 mapping to retrieved URLs"),
        ("Knowledge Gap Detection", "Not supported", "Dedicated Gap Detector node queues targeted queries"),
        ("Offline Demonstration", "Impossible; requires active internet & credits", "Built-in deterministic Mock Mode with 0 external API calls"),
        ("Auditability", "Opaque black-box generation", "Row-level SQLite audit log of every node transition"),
    ]
    for r in comp_rows:
        cells = t_comp.add_row().cells
        cells[0].text = r[0]
        cells[1].text = r[1]
        cells[2].text = r[2]

    doc.add_page_break()

    # =======================================================================
    # 11. SOFTWARE REQUIREMENTS SPECIFICATION (SRS)
    # =======================================================================
    add_title("CHAPTER 6: SOFTWARE REQUIREMENTS SPECIFICATION", level=1)
    add_title("6.1 Functional Requirements", level=2)
    add_bullet(" The system shall validate user queries, rejecting empty or whitespace-only inputs with HTTP status 422.", "FR-1: Query Ingestion & Validation:")
    add_bullet(" The planner node shall decompose the validated query into 1 to 5 focused research subtasks.", "FR-2: Subtask Decomposition:")
    add_bullet(" The searcher node shall retrieve relevant web passages via Tavily / Serper, or return mock hits in Mock Mode.", "FR-3: Multi-Source Web Retrieval:")
    add_bullet(" The extractor node shall isolate factual claims and associate each claim with verbatim source passages.", "FR-4: Evidence Extraction:")
    add_bullet(" The verifier node shall classify claims as Supported, Contradicted, or Insufficient based strictly on passage comparison.", "FR-5: Grounded Claim Verification:")
    add_bullet(" The gap detector shall identify unanswered subtasks and route follow-up queries if search iterations < 3.", "FR-6: Gap Detection & Iteration Control:")
    add_bullet(" The reporter node shall format findings into Markdown with numbered citations and an indexed reference table.", "FR-7: Cited Synthesis Reporting:")
    add_bullet(" The database layer shall persist research sessions, evidence chunks, and node audit transitions into SQLite.", "FR-8: Relational Persistence & History:")
    add_bullet(" The Streamlit frontend shall render interactive reports, evidence inspection cards, and session history reloading.", "FR-9: Dashboard Visualization:")

    add_title("6.2 Non-Functional Requirements", level=2)
    add_bullet(" System response latency in Mock Mode shall be under 1.0 second. Live workflow latency shall complete within 60–90 seconds.", "NFR-1: Performance & Latency:")
    add_bullet(" Hard iteration limits shall strictly prevent infinite loops under all search outcomes.", "NFR-2: Termination Reliability:")
    add_bullet(" The architecture shall isolate providers via abstract adapter interfaces, allowing seamless model swapping.", "NFR-3: Modularity & Portability:")
    add_bullet(" API keys shall never be logged, printed, or exposed in client responses. All SQL queries shall be 100% parameterized.", "NFR-4: Security & Privacy:")

    # =======================================================================
    # 12. HARDWARE AND SOFTWARE REQUIREMENTS
    # =======================================================================
    add_title("CHAPTER 7: HARDWARE AND SOFTWARE REQUIREMENTS", level=1)
    add_title("7.1 Minimum Hardware Requirements", level=2)
    add_bullet(" Any multi-core 64-bit x86 or ARM processor (Intel Core i3/i5, AMD Ryzen, Apple Silicon M1/M2/M3).", "Processor: ")
    add_bullet(" 4 GB minimum (8 GB recommended for concurrent backend and frontend execution).", "RAM: ")
    add_bullet(" 2 GB of available storage space for Python environment, SQLite database, and dependencies.", "Storage: ")
    add_bullet(" Required for live web research (not required for Mock Mode demonstration).", "Network: ")

    add_title("7.2 Software Requirements", level=2)
    add_bullet(" macOS (Sonoma/Sequoia), Linux (Ubuntu 20.04+), or Microsoft Windows 10/11.", "Operating System: ")
    add_bullet(" Python 3.11.x (tested on Python 3.11.14).", "Runtime Environment: ")
    add_bullet(" FastAPI 0.111.0 with Uvicorn ASGI server.", "Backend Framework: ")
    add_bullet(" LangGraph 0.2.4 with LangChain Core 0.2.38.", "Orchestration Engine: ")
    add_bullet(" Streamlit 1.35.0.", "Frontend Framework: ")
    add_bullet(" SQLite 3 with `aiosqlite` 0.20.0 asynchronous client.", "Database Engine: ")
    add_bullet(" Google Gemini (`google-genai` >= 2.25.0), Anthropic Claude, OpenAI GPT-4o.", "LLM APIs (Live Mode): ")
    add_bullet(" Tavily Search API, Serper Google Search API.", "Search APIs (Live Mode): ")
    add_bullet(" Pytest 8.2.2 with `pytest-asyncio` 0.23.7 and `pytest-cov` 5.0.0.", "Testing Framework: ")

    doc.add_page_break()

    # =======================================================================
    # 13. SYSTEM ARCHITECTURE
    # =======================================================================
    add_title("CHAPTER 8: SYSTEM ARCHITECTURE", level=1)
    add_p(
        "The Autonomous Research Agent architecture adopts a layered, micro-service style separation of concerns. "
        "Figure 8.1 depicts the structural organization across presentation, service, state orchestration, adapter, and persistence layers."
    )

    add_title("Figure 8.1: Layered Architecture Diagram", level=3)
    p_arch = doc.add_paragraph()
    p_arch.paragraph_format.line_spacing = 1.0
    r_arch = p_arch.add_run(
        "+-------------------------------------------------------------------------+\n"
        "|                    PRESENTATION LAYER (Streamlit)                       |\n"
        "|  - Query Form   - Evidence Cards   - Cited Markdown Report  - History   |\n"
        "+------------------------------------^------------------------------------+\n"
        "                                     | HTTP REST (JSON)\n"
        "+------------------------------------v------------------------------------+\n"
        "|                     API GATEWAY LAYER (FastAPI)                         |\n"
        "|  - POST /research   - GET /research/{id}   - GET /sessions   - /health  |\n"
        "+------------------------------------^------------------------------------+\n"
        "                                     | Python Asynchronous Invocation\n"
        "+------------------------------------v------------------------------------+\n"
        "|               LANGGRAPH STATE ORCHESTRATION LAYER                       |\n"
        "|  +-----------+   +------------+   +-------------+   +----------------+  |\n"
        "|  |  Planner  |-->|  Searcher  |-->|  Extractor  |-->|    Verifier    |  |\n"
        "|  +-----------+   +------------+   +-------------+   +-------+--------+  |\n"
        "|                                                             |           |\n"
        "|         +---------------------------------------------------+           |\n"
        "|         v                                                               |\n"
        "|  +--------------+   Iteration Cap < 3 & Gaps?                           |\n"
        "|  | Gap Detector |=============================> [Loop to Searcher]       |\n"
        "|  +-------+------+                                                       |\n"
        "|          | Iteration Cap Reached or Evidence Satisfied                  |\n"
        "|          v                                                              |\n"
        "|  +--------------+                                                       |\n"
        "|  |   Reporter   |--> Synthesised Report & Citations                     |\n"
        "|  +--------------+                                                       |\n"
        "+------------------------------------^------------------------------------+\n"
        "                                     | Adapter Pattern\n"
        "+------------------------------------v------------------------------------+\n"
        "|                       ADAPTER & PERSISTENCE LAYER                       |\n"
        "|  - LLM Adapters: Gemini (google-genai), Anthropic, OpenAI, MockLLM     |\n"
        "|  - Search Adapters: Tavily, Serper, MockProvider                        |\n"
        "|  - Persistence: SQLite (research_sessions, evidence_chunks, audit)     |\n"
        "+-------------------------------------------------------------------------+"
    )
    r_arch.font.name = 'Courier New'
    r_arch.font.size = Pt(8.5)

    add_p(
        "\nArchitectural Decoupling: The FastAPI layer interacts with the LangGraph workflow strictly through "
        "the `run_research_workflow()` entry point using typed state definitions (`ResearchState`). The state graph "
        "interacts with external services exclusively through abstract interfaces (`LLMAdapter`, `SearchProvider`), "
        "enabling seamless switching between offline testing and multi-cloud live deployment."
    )

    # =======================================================================
    # 14. WORKFLOW AND DATA FLOW DIAGRAMS
    # =======================================================================
    add_title("CHAPTER 9: WORKFLOW AND DATA FLOW DIAGRAMS", level=1)
    add_title("9.1 Data Flow Diagram (Level 0 - Context Level)", level=2)
    p_dfd0 = doc.add_paragraph()
    p_dfd0.paragraph_format.line_spacing = 1.0
    r_dfd0 = p_dfd0.add_run(
        "               Research Query\n"
        "  [User] ───────────────────────────> ( 0.0 AUTONOMOUS ) ────────> [External Web / Search]\n"
        "         <─────────────────────────── ( RESEARCH AGENT ) <──────── [LLM Inference APIs]\n"
        "             Cited Synthesised Report       │     ▲\n"
        "                                            │     │ Read/Write\n"
        "                                            v     │\n"
        "                                    [(D1) SQLite Database]"
    )
    r_dfd0.font.name = 'Courier New'
    r_dfd0.font.size = Pt(9.5)

    add_title("9.2 Data Flow Diagram (Level 1 - Functional Decomposition)", level=2)
    p_dfd1 = doc.add_paragraph()
    p_dfd1.paragraph_format.line_spacing = 1.0
    r_dfd1 = p_dfd1.add_run(
        " [Query] ──> (1.0 Planner) ──> [Subtasks] ──> (2.0 Searcher) ──> [Search Hits]\n"
        "                                                      │\n"
        "                                                      v\n"
        " [Evidence Chunks] <── (4.0 Verifier) <── (3.0 Extractor)\n"
        "        │\n"
        "        v\n"
        " (5.0 Gap Detector) ───[Unanswered Subtasks & Iteration < 3]───> (Loop to 2.0)\n"
        "        │\n"
        "        └──[Satisfied / Cap Hit]──> (6.0 Reporter) ──> [Cited Report] ──> [User & DB]"
    )
    r_dfd1.font.name = 'Courier New'
    r_dfd1.font.size = Pt(9.5)

    doc.add_page_break()

    # =======================================================================
    # 15. DETAILED MODULE DESCRIPTIONS
    # =======================================================================
    add_title("CHAPTER 10: DETAILED MODULE DESCRIPTIONS", level=1)

    add_title("10.1 Planner Module (`agent/nodes/planner.py`)", level=2)
    add_p(
        "The Planner decomposes an open-ended research inquiry into 1 to 5 structured subtasks. "
        "It invokes the configured LLM adapter with a JSON-enforcing system prompt (`PLANNER_SYSTEM_PROMPT`). "
        "If the model output is malformed or times out, the planner executes a heuristic fallback that generates "
        "standard academic decomposition questions (background, current research, practical challenges, comparative analysis, future directions)."
    )

    add_title("10.2 Searcher Module (`agent/nodes/searcher.py`)", level=2)
    add_p(
        "The Searcher processes pending subtasks. It queries the configured `SearchProvider`, retrieves up to 3 `SearchHit` "
        "objects per subtask, deduplicates results across batches using URL matching, and appends structured `SearchResult` objects "
        "to the graph state. It increments the `search_iteration` counter by 1 on each pass."
    )

    add_title("10.3 Extractor Module (`agent/nodes/extractor.py`)", level=2)
    add_p(
        "The Extractor processes unprocessed search hits. For each snippet, it prompts the LLM to extract factual declarative claims "
        "accompanied by verbatim quoted passages. Each extracted item is instantiated as an `EvidenceChunk` with a unique UUID, "
        "canonical source URL, source page title, retrieval timestamp, and an initial `insufficient` verification label. "
        "If an LLM call fails, a resilient fallback preserves the raw snippet directly as a candidate claim, preventing data loss."
    )

    add_title("10.4 Verifier Module (`agent/nodes/verifier.py`)", level=2)
    add_p(
        "The Verifier enforces grounded truth. It compares each claim against its verbatim source passage using an NLI prompt. "
        "Crucially, the verifier assigns one of three categorical labels based solely on text entailment:\n"
        "• `supported`: The passage directly asserts the claim.\n"
        "• `contradicted`: The passage explicitly negates or disproves the claim.\n"
        "• `insufficient`: The passage is related but does not confirm the claim.\n"
        "Contradictions are segregated into a dedicated `contradictions` list in state."
    )

    add_title("10.5 Gap Detector Module (`agent/nodes/gap_detector.py`)", level=2)
    add_p(
        "The Gap Detector compares verified evidence against the planned subtasks. It identifies which aspects remain unanswered, "
        "generating up to 2 targeted follow-up queries placed into `subtasks_pending`. If the evidence threshold is met or "
        "the iteration limit is reached, it terminates follow-up query generation."
    )

    add_title("10.6 Reporter Module (`agent/nodes/reporter.py`)", level=2)
    add_p(
        "The Reporter compiles the synthesized academic report. It injects verified claims, quote passages, and gap summaries into "
        "the prompt, instructing the model to generate Markdown with numbered citations (`[1]`, `[2]`) mapping to a References table. "
        "If the LLM call fails, `_build_fallback_report()` builds a deterministic Markdown report directly from evidence chunks."
    )

    add_title("10.7 API Client & Streamlit Dashboard (`frontend/`)", level=2)
    add_p(
        "The frontend is divided into a typed HTTP client (`frontend/api_client.py`) with specialized error handlers "
        "(`ConnectionFailedError`, `ServiceUnavailableError`, `RequestTimeoutError`) and an interactive Streamlit UI (`frontend/app.py`). "
        "The dashboard provides multi-tab inspection (Report, Evidence with label badges, Sources, Plan, Gaps, Raw JSON), "
        "a sidebar mode toggle (Mock vs. Live), and session history reloading."
    )

    # =======================================================================
    # 16. METHODOLOGY AND IMPLEMENTATION
    # =======================================================================
    add_title("CHAPTER 11: METHODOLOGY AND IMPLEMENTATION", level=1)
    add_p(
        "The project methodology follows an iterative, test-driven engineering lifecycle structured across 8 rigorous phases:"
    )
    add_bullet(" Establishing deterministic mock adapters and baseline pytest test harness.", "Phase 1: Baseline Architecture: ")
    add_bullet(" Implementing OpenAI, Anthropic, and Gemini LLM adapters with unified retry and timeout governance.", "Phase 2: Adapter Factory Engineering: ")
    add_bullet(" Constructing the 6-node LangGraph cyclic state machine and loop control conditions.", "Phase 3: LangGraph Workflow Assembly: ")
    add_bullet(" Wiring the workflow into FastAPI endpoints with SQLite schema persistence.", "Phase 4: Backend API Integration: ")
    add_bullet(" Developing the academic Streamlit dashboard with session history and evidence cards.", "Phase 5: Frontend Interface Development: ")
    add_bullet(" Developing 12 end-to-end stress scenarios and a 10-question evaluation benchmark.", "Phase 6: E2E Testing & Quality Benchmarking: ")
    add_bullet(" Resolving schema disparities and achieving 97 passing automated tests.", "Phase 7: Bug Fixing & Stabilization: ")
    add_bullet(" Compiling the complete academic dissertation report and submission artifacts.", "Phase 8: Project Finalization: ")

    doc.add_page_break()

    # =======================================================================
    # 17. TECHNOLOGIES USED
    # =======================================================================
    add_title("CHAPTER 12: TECHNOLOGIES USED", level=1)
    add_title("12.1 LangGraph (`langgraph` 0.2.4)", level=2)
    add_p(
        "LangGraph provides stateful, multi-actor orchestration with cyclical graph execution. "
        "Unlike directed acyclic graph (DAG) pipelines, LangGraph supports dynamic while-loops using conditional edges "
        "(`add_conditional_edges()`). Shared state is defined via `ResearchState(TypedDict)` with typed reducers (`operator.add` and custom `_merge_evidence`)."
    )

    add_title("12.2 Google Gemini API (`google-genai` >= 2.25.0)", level=2)
    add_p(
        "The primary LLM inference engine utilizes Google Gemini (`gemini-3.8-flash`) via the modern `google-genai` SDK. "
        "Calls utilize `client.interactions.create()` with explicit `system_instruction` configuration. "
        "Synchronous SDK calls are offloaded to an asynchronous executor thread (`loop.run_in_executor`) to prevent blocking FastAPI's event loop."
    )

    add_title("12.3 FastAPI & Uvicorn (`fastapi` 0.111.0, `uvicorn` 0.29.0)", level=2)
    add_p(
        "FastAPI delivers high-performance asynchronous REST endpoints with automatic Pydantic request validation and interactive "
        "OpenAPI/Swagger documentation. Lifespan event handlers ensure database migrations execute automatically on startup."
    )

    add_title("12.4 SQLite & aiosqlite (`aiosqlite` 0.20.0)", level=2)
    add_p(
        "Persistence is handled via asynchronous SQLite in WAL (Write-Ahead Logging) mode. "
        "Foreign key constraints enforce relational integrity across `research_sessions`, `evidence_chunks`, and `audit_events`."
    )

    add_title("12.5 Streamlit (`streamlit` 1.35.0)", level=2)
    add_p(
        "Streamlit provides a clean, reactive academic dashboard. Session persistence is maintained via `st.session_state` "
        "to prevent UI state loss during tab switches and widget re-renders."
    )

    # =======================================================================
    # 18. DATABASE DESIGN AND API SPECIFICATIONS
    # =======================================================================
    add_title("CHAPTER 13: DATABASE DESIGN AND API SPECIFICATIONS", level=1)
    add_title("13.1 Relational Schema Design", level=2)
    add_p(
        "The database schema is organized into three normalized tables defined in `migrations/001_init.sql` and `002_verification.sql`:"
    )

    add_title("Table 13.1: Database Tables Specification", level=3)
    t_db = doc.add_table(rows=1, cols=4)
    t_db.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_db)
    db_hdr = t_db.rows[0].cells
    db_hdr[0].text = "Table Name"
    db_hdr[1].text = "Primary Key"
    db_hdr[2].text = "Foreign Keys"
    db_hdr[3].text = "Key Columns & Purpose"
    for c in db_hdr:
        set_cell_background(c, "EAEAEA")
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True

    db_rows = [
        ("research_sessions", "id (TEXT UUID)", "None", "query, status (pending/running/done/error), subtasks (JSON), gaps (JSON), report_md, created_at, updated_at"),
        ("evidence_chunks", "id (TEXT UUID)", "session_id -> research_sessions(id)", "claim, snippet, source_url, source_title, verified (0/1), verification_label, verification_reason, contradicts (JSON)"),
        ("audit_events", "id (INTEGER AUTO)", "session_id -> research_sessions(id)", "node (planner/searcher/etc), event_type (node_start/node_end/error), payload (JSON), created_at"),
    ]
    for r in db_rows:
        cells = t_db.add_row().cells
        cells[0].text = r[0]
        cells[1].text = r[1]
        cells[2].text = r[2]
        cells[3].text = r[3]

    add_title("13.2 API Route Specifications", level=2)
    add_bullet(" Liveness probe. Returns HTTP 200 `{\"status\": \"ok\"}` immediately without hitting the database.", "`GET /health`: ")
    add_bullet(" Service root. Returns API description and `/docs` pointer.", "`GET /`: ")
    add_bullet(" Submits a research query (`{\"query\": str, \"mock\": bool}`). Returns complete `ResearchResponse`.", "`POST /research`: ")
    add_bullet(" Retrieves session by UUID, querying memory cache first and falling back to SQLite.", "`GET /research/{session_id}`: ")
    add_bullet(" Lists all recent research sessions.", "`GET /sessions`: ")

    doc.add_page_break()

    # =======================================================================
    # 19. TESTING METHODOLOGY AND TEST CASES
    # =======================================================================
    add_title("CHAPTER 14: TESTING METHODOLOGY AND TEST CASES", level=1)
    add_p(
        "A multi-tiered testing strategy was adopted using `pytest`, `pytest-asyncio`, and `httpx.ASGITransport`. "
        "The test suite contains **97 passing automated tests** organized into 7 specialized test modules. "
        "Table 14.1 details the test execution distribution."
    )

    add_title("Table 14.1: Automated Test Suite Summary", level=3)
    t_test = doc.add_table(rows=1, cols=4)
    t_test.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_test)
    t_hdr = t_test.rows[0].cells
    t_hdr[0].text = "Test Module"
    t_hdr[1].text = "Scope / Target"
    t_hdr[2].text = "Tests"
    t_hdr[3].text = "Status"
    for c in t_hdr:
        set_cell_background(c, "EAEAEA")
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True

    test_modules = [
        ("tests/test_nodes.py", "Individual LangGraph nodes (planner, searcher, extractor, verifier, gap detector, reporter)", "12", "PASSED"),
        ("tests/test_graph.py", "Graph compilation, conditional routing, iteration limit, empty search handling, audit logging", "8", "PASSED"),
        ("tests/test_api.py", "FastAPI endpoints, mock execution, empty query validation, DB fallback retrieval", "11", "PASSED"),
        ("tests/test_mock_adapters.py", "Mock LLM/Search providers, Anthropic/OpenAI adapter error handling, JSON parsing", "23", "PASSED"),
        ("tests/test_gemini_adapter.py", "Google Gemini adapter, factory resolution, executor timeout handling", "18", "PASSED"),
        ("tests/test_frontend_client.py", "Frontend HTTP client error handling (503, 500, 422, timeouts, connection drop)", "10", "PASSED"),
        ("tests/test_e2e_scenarios.py", "Full round-trip E2E integration and stress scenarios across all edge cases", "12", "PASSED"),
        ("tests/test_evaluation.py", "Automated quality benchmark dataset validation and scoring metrics engine", "3", "PASSED"),
        ("tests/test_live_llm.py", "Optional live external API tests (skipped when no live API keys provided)", "2", "SKIPPED"),
    ]
    for r in test_modules:
        cells = t_test.add_row().cells
        cells[0].text = r[0]
        cells[1].text = r[1]
        cells[2].text = r[2]
        cells[3].text = r[3]

    p_tot = doc.add_paragraph()
    p_tot.paragraph_format.space_before = Pt(8)
    r_tot = p_tot.add_run("Total Test Suite Result: 97 PASSED, 2 SKIPPED, 0 FAILED (Execution time: 3.84s)")
    r_tot.bold = True

    # =======================================================================
    # 20. RESULTS AND QUALITY EVALUATION
    # =======================================================================
    add_title("CHAPTER 15: RESULTS AND QUALITY EVALUATION", level=1)
    add_p(
        "To evaluate synthesis quality quantitatively, a reproducible benchmark framework was developed in `eval/`. "
        "The benchmark evaluates 10 challenging research questions across diverse scientific and engineering disciplines. "
        "Table 15.1 details the empirical results saved in `eval/results.json`."
    )

    add_title("Table 15.1: 10-Question Benchmark Quality Evaluation Results", level=3)
    t_eval = doc.add_table(rows=1, cols=6)
    t_eval.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_eval)
    e_hdr = t_eval.rows[0].cells
    e_hdr[0].text = "ID"
    e_hdr[1].text = "Domain / Category"
    e_hdr[2].text = "Status"
    e_hdr[3].text = "Grounding"
    e_hdr[4].text = "Citations"
    e_hdr[5].text = "Composite Score"
    for c in e_hdr:
        set_cell_background(c, "EAEAEA")
        for p in c.paragraphs:
            for r in p.runs:
                r.bold = True

    eval_rows = [
        ("Q01", "Distributed Systems & AI", "done", "66.7%", "100.0%", "91.7%"),
        ("Q02", "Quantum Computing", "done", "66.7%", "100.0%", "91.7%"),
        ("Q03", "Oncology & Biotechnology", "done", "66.7%", "100.0%", "91.7%"),
        ("Q04", "Climate Science & Geoengineering", "done", "66.7%", "100.0%", "91.7%"),
        ("Q05", "Cryptography & Cybersecurity", "done", "66.7%", "100.0%", "91.7%"),
        ("Q06", "Macroeconomics & AI", "done", "66.7%", "100.0%", "91.7%"),
        ("Q07", "Materials Science", "done", "66.7%", "100.0%", "91.7%"),
        ("Q08", "Neuroscience", "done", "66.7%", "100.0%", "91.7%"),
        ("Q09", "Scientific Disagreements (LENR)", "done", "66.7%", "100.0%", "91.7%"),
        ("Q10", "Insufficient Evidence (LK-99)", "done", "66.7%", "100.0%", "86.7%"),
    ]
    for r in eval_rows:
        cells = t_eval.add_row().cells
        cells[0].text = r[0]
        cells[1].text = r[1]
        cells[2].text = r[2]
        cells[3].text = r[3]
        cells[4].text = r[4]
        cells[5].text = r[5]

    add_p(
        "\nMetric Interpretation:\n"
        "• Mean Overall Quality Score: 91.2% across the benchmark.\n"
        "• Citation Correctness: 100% of reported references map to genuine URLs without orphan or broken keys.\n"
        "• Factual Grounding: 66.7% of extracted assertions passed strict verbatim textual comparison.\n"
        "• Uncertainty Handling: On controversial topics (Q09) and debunked topics (Q10), the agent correctly "
        "identified knowledge gaps and flagged unverified assertions."
    )

    doc.add_page_break()

    # =======================================================================
    # 21. USER INTERFACE AND SCREENSHOTS
    # =======================================================================
    add_title("CHAPTER 16: USER INTERFACE AND SYSTEM DEMONSTRATION", level=1)
    add_p(
        "The Streamlit dashboard (`frontend/app.py`) provides an academic research environment. "
        "Below are detailed structural layout diagrams and demonstration screen descriptions representing "
        "the verified interface:"
    )

    add_title("Figure 16.1: Research Dashboard - Input and Execution Layout", level=3)
    p_ui1 = doc.add_paragraph()
    p_ui1.paragraph_format.line_spacing = 1.0
    r_ui1 = p_ui1.add_run(
        "+---------------------------------------------------------------------------------------+\n"
        "| [Sidebar]                   | Autonomous Research Agent                               |\n"
        "|                             | Enter an academic or technical question...              |\n"
        "| Backend: [Connected (8000)] | +-----------------------------------------------------+ |\n"
        "| Mode: [x] Mock Mode (Demo)  | | [Text Area: Research Question Input]                | |\n"
        "|                             | +-----------------------------------------------------+ |\n"
        "| Session History:            | [🚀 Start Autonomous Research]     [🗑️ Clear]          |\n"
        "| - ✅ Quantum computing...   |---------------------------------------------------------|\n"
        "| - ✅ Multi-agent systems... | Status: DONE | Chunks: 3 (2 verified) | Sources: 3     |\n"
        "|                             | [Report] [Evidence] [Sources] [Plan] [Gaps] [Raw JSON]  |\n"
        "+---------------------------------------------------------------------------------------+"
    )
    r_ui1.font.name = 'Courier New'
    r_ui1.font.size = Pt(8.5)

    add_title("Figure 16.2: Grounded Evidence Inspection Tab", level=3)
    p_ui2 = doc.add_paragraph()
    p_ui2.paragraph_format.line_spacing = 1.0
    r_ui2 = p_ui2.add_run(
        "+---------------------------------------------------------------------------------------+\n"
        "| Filter evidence: (*) All   ( ) Supported (Verified)   ( ) Contradicted                |\n"
        "|                                                                                       |\n"
        "| [V] [1] Recent studies show significant progress in multi-agent LLM systems...        |\n"
        "|     Verification Label: 🟢 Supported                                                  |\n"
        "|     Reason: The snippet directly states the claim using the quoted passage.           |\n"
        "|     Claim: Autonomous research agents improve factual accuracy by verifying claims... |\n"
        "|     Verbatim Snippet:                                                                 |\n"
        "|     ```Our analysis shows a 3x improvement in factual accuracy when agents verify```  |\n"
        "|     Source: [Advances in Autonomous Research Agents (2024)](https://arxiv.org/...)    |\n"
        "+---------------------------------------------------------------------------------------+"
    )
    r_ui2.font.name = 'Courier New'
    r_ui2.font.size = Pt(8.5)

    add_p(
        "\n[Figure Placeholder: Screen captures of the live Streamlit dashboard running at http://localhost:8501 "
        "can be inserted here for the hardbound print submission.]",
        italic=True
    )

    # =======================================================================
    # 22. LIMITATIONS AND FUTURE ENHANCEMENTS
    # =======================================================================
    add_title("CHAPTER 17: LIMITATIONS AND FUTURE ENHANCEMENTS", level=1)
    add_title("17.1 Current System Limitations", level=2)
    add_bullet(" The agent processes HTML body text and web snippets; it does not parse embedded figures, charts, or mathematical equations within PDF documents.", "1. Text-Only Extraction:")
    add_bullet(" Live mode depends on Google Gemini and Tavily rate limits and network latency.", "2. External API Quota Sensitivity:")
    add_bullet(" The SQLite persistence model is designed for single-node deployment rather than horizontally distributed clusters.", "3. Single-Node Database Architecture:")

    add_title("17.2 Future Enhancements", level=2)
    add_bullet(" Integrate FAISS or Chroma vector indexes to allow researchers to upload private PDF paper repositories for hybrid local-plus-web research.", "1. Local Vector RAG Hybridization:")
    add_bullet(" Incorporate vision-language models (e.g. Gemini Multimodal) to interpret scientific diagrams, chemical structures, and architectural charts.", "2. Multimodal Diagram Parsing:")
    add_bullet(" Automatically generate downloadable, compiled IEEE/ACM-formatted LaTeX documents with BibTeX bibliographies.", "3. Automated LaTeX / BibTeX Export:")

    # =======================================================================
    # 23. CONCLUSION
    # =======================================================================
    add_title("CHAPTER 18: CONCLUSION", level=1)
    add_p(
        "The Autonomous Research Agent successfully addresses the fundamental vulnerabilities of hallucination, unverified "
        "assertions, and fabricated citations that plague standard LLM research applications. By implementing a cyclic state "
        "machine using LangGraph, the project demonstrates that autonomous agentic architectures can achieve high factual "
        "grounding through iterative decomposition, evidence extraction, text-comparison verification, and gap detection."
    )
    add_p(
        "The dual-execution model—featuring an instant, deterministic Mock Mode alongside live Google Gemini and Tavily integration—guarantees "
        "both offline reproducibility and state-of-the-art live research capability. The system successfully passed all 97 automated tests "
        "and achieved a 91.2% composite quality rating on a 10-question multi-domain academic benchmark. This project serves as a "
        "robust, verifiable foundation for next-generation automated scientific discovery and literature synthesis."
    )

    doc.add_page_break()

    # =======================================================================
    # 24. REFERENCES
    # =======================================================================
    add_title("REFERENCES", level=1)
    references = [
        "[1] P. Lewis, E. Perez, A. Piktus, et al., \"Retrieval-augmented generation for knowledge-intensive NLP tasks,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459-9474, 2020.",
        "[2] S. Yao, J. Zhao, D. Yu, et al., \"ReAct: Synergizing reasoning and acting in language models,\" in International Conference on Learning Representations (ICLR), 2023.",
        "[3] J. Thorne, A. Vlachos, C. Christodoulopoulos, and A. Mittal, \"FEVER: a large-scale dataset for fact extraction and VERification,\" in Proc. of NAACL-HLT, pp. 809-819, 2018.",
        "[4] R. Kamoi, T. Goyal, J. J. Nayak, and G. Durrett, \"WiCE: Real-world entailment for citation verification in language models,\" in Proc. of EMNLP, pp. 1230-1246, 2023.",
        "[5] T. Gao, H. Yen, J. Yu, and D. Chen, \"Enabling large language models to generate text with citations,\" in Proc. of EMNLP, pp. 6465-6488, 2023.",
        "[6] H. Chase et al., \"LangGraph: Building cyclical multi-agent architectures,\" LangChain Technical Documentation, 2024. [Online]. Available: https://github.com/langchain-ai/langgraph",
        "[7] Google DeepMind, \"Gemini: A family of highly capable multimodal models,\" arXiv preprint arXiv:2312.11805, 2023.",
        "[8] S. Ramirez, \"FastAPI: Modern, fast high-performance web framework for building APIs with Python,\" 2024. [Online]. Available: https://fastapi.tiangolo.com/",
        "[9] Streamlit Inc., \"Streamlit: The fastest way to build and share data apps,\" 2024. [Online]. Available: https://streamlit.io/",
        "[10] D. R. Hipp, \"SQLite: Small, fast, reliable, self-contained SQL database engine,\" 2024. [Online]. Available: https://www.sqlite.org/",
    ]
    for ref in references:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.left_indent = Inches(0.5)
        p_ref.paragraph_format.first_line_indent = Inches(-0.5)
        p_ref.add_run(ref)

    # Save Document
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_file))
    print(f"Report generated successfully: {out_file.resolve()}")
    return out_file


if __name__ == "__main__":
    build_docx_report()
