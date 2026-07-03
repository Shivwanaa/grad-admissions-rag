# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

Graduate school application knowledge is genuinely hard to find in one place. Official program pages tell you *what* to submit but never *how* to do it well. The real guidance lives scattered across Reddit threads, personal blogs, professor websites, and forum posts — each covering one slice of the process from a different angle with no single authoritative source.

This RAG system makes that scattered knowledge searchable. A prospective applicant asking "how do I cold email a professor?" or "what is the difference between MS and PhD funding?" would otherwise spend hours piecing together an answer from dozens of sources. This guide surfaces the right answer instantly, grounded in real documents.

---

## Documents

| # | Source | Description | URL or location |
|---|--------|-------------|-----------------|
| 1 | Cornell Graduate School | SOP writing guide | https://gradschool.cornell.edu/inclusion/recruitment/prospective-students/writing-your-statement-of-purpose/ |
| 2 | Purdue OWL | Personal statement guide | https://owl.purdue.edu/owl/job_search_writing/preparing_an_application/writing_the_personal_statement/index.html |
| 3 | Cornell Graduate School | Application preparation guide | https://gradschool.cornell.edu/admissions/prepare/ |
| 4 | UC Berkeley Graduate Division | Application process guide | https://grad.berkeley.edu/admissions/steps-to-apply/ |
| 5 | MIT EECS | Graduate admissions process | https://www.eecs.mit.edu/academics/graduate-programs/admission-process/ |
| 6 | Stanford CS | Graduate admissions | https://cs.stanford.edu/admissions/graduate-admissions |
| 7 | CMU SCS | PhD admissions | https://www.cs.cmu.edu/academics/phd-admissions |
| 8 | Berkeley EECS | Graduate admissions | https://eecs.berkeley.edu/academics/graduate/admissions |
| 9 | Princeton CS | Graduate admissions | https://www.cs.princeton.edu/graduate/admissions |
| 10 | NSF GRFP | Fellowship application resources | https://www.nsfgrfp.org/applicants/application-resources/ |
| 11 | Alex Hunter Lang | NSF fellowship strategy guide | https://www.alexhunterlang.com/nsf-fellowship |
| 12 | UC Berkeley Graduate Division | Admissions FAQ | https://grad.berkeley.edu/admissions/faq/ |
| 13 | Cornell Graduate School | Admissions FAQ | https://gradschool.cornell.edu/admissions/prepare/questions/ |
| 14 | EducationUSA | Studying in the US guide | https://educationusa.state.gov/your-5-steps-us-study |
| 15 | EducationUSA | Student visa process | https://educationusa.state.gov/your-5-steps-us-study/apply-your-student-visa |
| 16 | CMU | Funding and financial support | https://www.cmu.edu/fso/ |
| 17 | Cornell Graduate School | Graduate funding and assistantships | https://gradschool.cornell.edu/financial-support/ |
| 18 | WriteIvy | Comprehensive graduate SOP guide | https://writeivy.com/structure-is-magic-a-guide-to-the-graduate-sop/ |
| 19 | WriteIvy | Statement of purpose tutorial | https://writeivy.com/how-to-write-your-grad-school-statement-of-purpose/ |
| 20 | CSRankings | Advice for applying to CS PhD programs | https://csrankings.org/advice.html |
| 21 | WriteIvy | Graduate school admissions advice archive | https://writeivy.com/category/graduate-school/ |

---

## Chunking Strategy

<!-- How will you split documents into chunks?
     State your chunk size (in tokens or characters), overlap size, and explain why those
     numbers fit the structure of your documents.
     A review-heavy corpus warrants different chunking than a long FAQ. -->

**Chunk size:** 512 tokens

**Overlap:** 75 tokens

**Reasoning:**
The corpus spans multiple document types — long-form blog posts and guides (WriteIvy, CSRankings), structured FAQ pages (Berkeley, Cornell), and official admissions pages with dense policy information. A chunk size of 512 tokens is a sensible standard middle ground: large enough to capture complete thoughts from narrative SOP guides, but not so large that it dilutes relevance for retrieval. For FAQs, a shorter chunk would theoretically be more precise, but if an FAQ answer exceeds 512 tokens it would be truncated mid-thought — keeping 512 avoids that edge case while remaining reusable across both document types. An overlap of 75 tokens (~15% of chunk size) preserves continuity across boundaries, ensuring that a sentence split across two chunks can still be retrieved in context. This overlap is intentionally modest — enough to prevent hard cut-offs at paragraph breaks without inflating the number of redundant chunks stored in the vector database.

---

## Retrieval Approach

<!-- Which embedding model are you using (e.g., all-MiniLM-L6-v2 via sentence-transformers)?
     How many chunks will you retrieve per query (top-k)?
     If you were deploying this for real users and cost wasn't a constraint, what tradeoffs
     would you weigh in choosing a different embedding model — context length, multilingual
     support, accuracy on domain-specific text, latency? -->

**Embedding model:** `all-MiniLM-L6-v2` via `sentence-transformers`

**Top-k:** 4

**Production tradeoff reflection:**
`all-MiniLM-L6-v2` is fast and lightweight, making it ideal for a local prototype, but it has a 256-token context window — meaning it truncates any chunk longer than that before embedding, which could lose information from our 512-token chunks. In a production setting, I would weigh the following tradeoffs when choosing a different model:

- **Context length:** A model like `text-embedding-3-large` (OpenAI) or `e5-large-v2` handles longer sequences without truncation, which matters for our longer SOP guides and FAQ entries.
- **Domain-specific accuracy:** General-purpose embeddings may not distinguish well between closely related admissions concepts (e.g., "funding" vs. "assistantship" vs. "fellowship"). A model fine-tuned on academic or legal text would retrieve more precisely.
- **Multilingual support:** Given that many prospective PhD applicants are international students (our corpus even includes EducationUSA visa guides), a multilingual model like `paraphrase-multilingual-MiniLM-L12-v2` could serve non-English speakers better.
- **Latency vs. accuracy:** Larger, more accurate models (e.g., `text-embedding-ada-002`) increase inference time and cost per query. For a real-time chatbot, a distilled model with slightly lower accuracy may be preferable to maintain sub-second response times.

---

## Evaluation Plan

| # | Question | Expected answer |
|---|----------|-----------------|
| 1 | What should I include in the opening paragraph of my statement of purpose? | The SOP should open with a compelling hook that establishes your research interests and motivation — not a generic life story. Cornell and WriteIvy both emphasize connecting your background to a specific research question early. |
| 2 | What is the difference between an RA and a TA funding package for PhD students? | An RA (Research Assistantship) funds a student to work on a faculty member's research; a TA (Teaching Assistantship) funds them to assist with coursework. Both typically include a stipend and tuition waiver. Cornell's funding page explains both models. |
| 3 | What GRE scores does MIT EECS require for graduate admission? | MIT EECS does not have a minimum GRE cutoff and the GRE is optional or not required for many programs — the admissions page emphasizes research experience and recommendations over test scores. |
| 4 | What visa do international students need to study in the US, and what documents are required? | Most international students need an F-1 student visa. Required documents include a valid passport, Form I-20 from the university, proof of financial support, and a visa application fee payment. EducationUSA outlines the full process. |
| 5 | How should I approach the NSF GRFP personal statement differently from a standard SOP? | The NSF GRFP personal statement focuses on Intellectual Merit and Broader Impacts as explicit review criteria — it should highlight the societal value of your proposed research and your leadership or outreach activities, which differ from a standard SOP's focus on fit with a specific program or advisor. |

---

## Anticipated Challenges

1. **Chunk boundary splits disrupting key information:** Many of the documents (especially FAQ pages and WriteIvy guides) have tightly coupled question-answer pairs or numbered list items. A 512-token chunk with 75-token overlap may split a question from its answer, or cut a multi-step process mid-step. This would cause the retrieved chunk to be incomplete and potentially misleading. Mitigation: prefer paragraph-aware splitting (splitting on `\n\n`) over hard character/token counts where possible, and verify chunk quality by spot-checking retrieved results on evaluation questions.

2. **Off-topic retrieval from broad official pages:** Several sources (Cornell admissions prep, Berkeley application steps) cover many topics on one page — financial aid, deadlines, visa info, and SOP advice all appear together. This means a query about SOP writing could retrieve a chunk that's actually about application deadlines, because the embedding is pulled toward the general admissions context. Mitigation: tag chunks with source metadata (URL and document type) and include that in the generation prompt so the LLM can assess relevance, and consider filtering by topic tag at retrieval time.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         RAG PIPELINE                                │
└─────────────────────────────────────────────────────────────────────┘

  ┌──────────────────┐
  │  1. INGESTION    │  Tools: requests / BeautifulSoup
  │                  │  Input: URLs from sources list
  │  Fetch HTML/PDF  │  Output: raw text per document
  └────────┬─────────┘
           │ raw text
           ▼
  ┌──────────────────┐
  │  2. CHUNKING     │  
  │                  │  Chunk size: 512 tokens
  │  Split into      │  Overlap: 75 tokens
  │  overlapping     │  Output: list of text chunks + metadata
  │  chunks          │  (source URL, doc_id, chunk index)
  └────────┬─────────┘
           │ chunks + metadata
           ▼
  ┌──────────────────────────────┐
  │  3. EMBEDDING + VECTOR STORE │  Embedding: sentence-transformers
  │                              │    all-MiniLM-L6-v2
  │  Encode each chunk →         │  Vector store: ChromaDB (local)
  │  768-dim vector              │  Output: persisted Chroma collection
  └──────────────────┬───────────┘
                     │ vector index on disk
                     ▼
  ┌──────────────────────────────┐
  │  4. RETRIEVAL                │  Tool: ChromaDB similarity search
  │                              │  Top-k: 4 chunks
  │  Query → embed → cosine      │  Output: top-4 chunks + metadata
  │  similarity search           │
  └──────────────────┬───────────┘
                     │ retrieved chunks
                     ▼
  ┌──────────────────────────────┐
  │  5. GENERATION               │  LLM: groq==0.15.0
  │                              │  Interface: Streamlit
  │  Prompt = system + retrieved │  Output: grounded answer with
  │  chunks + user question      │  source citations
  └──────────────────────────────┘
```

---

## AI Tool Plan

**Milestone 3 — Ingestion and chunking:**
- **Tool:** Claude (claude.ai chat)
- **Input:** The Domain section, Documents table, and Chunking Strategy section of this planning.md
- **Task:** Ask Claude to implement `ingest.py` containing (a) a `fetch_documents(urls)` function using `requests` + `BeautifulSoup` for HTML , and (b) a `chunk_text(text, chunk_size=512, overlap=75)` function using `tiktoken`, returning a list of dicts with `{text, source_url, chunk_index}`.
- **Verification:** Run the script on 3 sample URLs and manually inspect that chunks are ~512 tokens, that overlap is present (compare end of chunk N with start of chunk N+1), and that metadata fields are populated correctly.

**Milestone 4 — Embedding and retrieval:**
- **Tool:** Claude (claude.ai chat)
- **Input:** Architecture diagram (stage 3 and 4), Retrieval Approach section, and the output schema from Milestone 3
- **Task:** Ask Claude to implement `embed.py` that (a) loads chunks from Milestone 3, (b) encodes them with `sentence-transformers` (`all-MiniLM-L6-v2`), (c) stores vectors + metadata in a local ChromaDB collection, and (d) exposes a `retrieve(query, k=4)` function that returns the top-k chunks as a list of dicts.
- **Verification:** Run the 5 evaluation questions through `retrieve()` and manually check that the returned chunks are topically relevant. Flag any clearly off-topic retrievals and note which documents they came from.

**Milestone 5 — Generation and interface:**
- **Tool:** Claude (claude.ai chat)
- **Input:** Architecture diagram (stage 5), Evaluation Plan section, and a sample retrieved chunk list
- **Task:** Ask Claude to implement `generate.py` with a `generate_answer(query, retrieved_chunks)` function that constructs a prompt concatenating the system instruction, the retrieved chunks (with source URLs), and the user question, then calls the Claude API. Also ask it to wrap this in a minimal Streamlit interface (`app.py`) with a text input and output display.
- **Verification:** Run all 5 evaluation questions end-to-end through the full pipeline and compare answers against the expected answers in the Evaluation Plan. Check that source citations appear in the output and match the chunks that were retrieved.