# The Unofficial Guide — Project 1

> **How to use this template:**
> Complete each section *after* you've built and tested the corresponding part of your system.
> Do not write placeholder text — if a section isn't done yet, leave it blank and come back.
> Every section below is required for submission. One-liners will not receive full credit.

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

### Chunk Size

**512 tokens per chunk**

The documents in this project consist primarily of graduate admissions guides, faculty-contacting advice, SOP writing resources, and FAQ-style webpages. A chunk size of **512 tokens** was chosen as a balanced middle ground between preserving context and maintaining retrieval precision.

While longer documents can sometimes benefit from larger chunk sizes and FAQ-style documents may benefit from smaller chunks, using a single chunk size across the entire corpus simplifies the pipeline and ensures consistent embedding and retrieval behavior. Therefore, a chunk size of **512 tokens** was selected for all documents.

### Overlap

**75 tokens**

A token overlap of **75 tokens** was used between consecutive chunks.

The overlap helps preserve context that may otherwise be lost at chunk boundaries. Important information in admissions-related documents often spans multiple paragraphs, and overlap increases the likelihood that related content remains available within at least one retrieved chunk.

### Preprocessing Before Chunking

Before chunking, each webpage underwent a cleaning and extraction pipeline:

1. Webpages were downloaded using `requests`.
2. Main content was extracted using **Trafilatura**.
3. If Trafilatura returned insufficient content, a fallback extraction using **BeautifulSoup** was applied.
4. Non-content HTML elements such as scripts, styles, navigation bars, headers, footers, forms, iframes, and sidebars were removed.
5. Extracted text was cleaned by:
   - Normalizing line endings
   - Removing excess whitespace
   - Collapsing multiple blank lines
   - Stripping leading and trailing whitespace

After preprocessing, the cleaned text was tokenized using OpenAI's `cl100k_base` tokenizer through the `tiktoken` library and split into overlapping token windows.

### Why These Choices Fit the Documents

The collected documents contain detailed explanations, step-by-step advice, and long-form guidance related to graduate admissions. A chunk size of **512 tokens** preserves sufficient context for semantic retrieval while remaining small enough for efficient embedding generation.

The **75-token overlap** improves continuity between neighboring chunks and reduces the risk of losing relevant information at chunk boundaries. This balance provides good retrieval performance without introducing excessive duplication.

### Final Chunk Count

**Total chunks created: 56**

---

## Embedding Model

**Model used:** `all-MiniLM-L6-v2` (SentenceTransformers)

The system uses the **all-MiniLM-L6-v2** embedding model from the SentenceTransformers library to convert text chunks and user queries into dense vector representations for semantic search.

This model was chosen because it provides a strong balance between retrieval quality, speed, and computational efficiency. It is lightweight, widely used in RAG systems, and can be run entirely locally without requiring paid API access. This made it particularly suitable for a course project where simplicity, reproducibility, and cost-effectiveness were important considerations.

Key advantages of this model include:

- Fast embedding generation on consumer hardware
- Good semantic retrieval performance for general English text
- Small model size and low memory requirements
- No API costs or rate limits
- Easy integration with ChromaDB and SentenceTransformers

Although larger embedding models may achieve higher retrieval accuracy, all-MiniLM-L6-v2 provides strong performance while remaining lightweight enough for rapid experimentation and development.

### Production Tradeoff Reflection

If this system were deployed for real users and cost was not a constraint, several additional factors would influence the choice of embedding model.

A larger and more powerful embedding model could improve retrieval quality, especially for complex queries, nuanced graduate admissions advice, and semantically similar concepts expressed using different wording. Models with stronger multilingual capabilities would also be valuable if the system needed to support users from multiple language backgrounds.

Other important tradeoffs include:

- **Retrieval Accuracy:** Larger embedding models generally produce more semantically meaningful vector representations and may improve retrieval precision.
- **Context Length:** Some embedding models support longer input contexts, reducing the need to split documents aggressively and preserving more information within individual chunks.
- **Multilingual Support:** If supporting international users, a multilingual embedding model would improve retrieval performance across different languages.
- **Latency:** Larger models often increase embedding generation time, which may affect responsiveness for real-time applications.
- **Local vs API-hosted Deployment:** Local models provide greater privacy, lower operational dependence, and no per-request costs, while API-hosted models may offer stronger performance and continuous improvements.
- **Domain Adaptation:** For a production graduate admissions assistant, a model trained or fine-tuned on educational, academic, and admissions-related content could potentially outperform general-purpose embedding models.

Overall, if cost were not a concern, the primary tradeoff would be between higher retrieval accuracy and the increased latency, infrastructure requirements, and operational complexity associated with larger embedding models.

---

## Grounded Generation

The system follows a retrieval-augmented generation (RAG) workflow in which the language model receives only the most relevant retrieved chunks from the document collection along with the user's question.

To reduce hallucinations and encourage grounded responses, the system uses a strict system prompt that explicitly restricts the model to the retrieved context.

### System Prompt Grounding Instruction

```text
You are a strict retrieval-based assistant.

RULES:
- Answer ONLY using the provided context.
- If the answer is not in the context, say:
  "I don't have enough information in the provided documents."
- Do NOT use external knowledge.
- Always cite sources like [Source 1], [Source 2].
```

This instruction prevents the model from relying on its pretrained knowledge when answering questions. If the retrieved documents do not contain the requested information, the model is directed to explicitly state that the answer cannot be determined from the available sources.

### Additional Grounding Mechanisms

Beyond the system prompt, the system incorporates several structural safeguards:

1. **Retrieval First Workflow**
   - User queries are embedded using the same embedding model as the document chunks.
   - ChromaDB performs similarity search to retrieve the most relevant chunks.
   - Only the retrieved chunks are provided to the language model.

2. **Chunk-Based Context Construction**
   - Responses are generated from retrieved document chunks rather than the full document collection.
   - This limits the model's available information to content deemed relevant by the retriever.

3. **Source Metadata Preservation**
   - Each chunk retains metadata including:
     - Document ID
     - Topic
     - Source URL
     - Description
   - This metadata can be used to trace generated answers back to their original source documents.

4. **Consistent Source Referencing**
   - Retrieved chunks are numbered before being inserted into the prompt context.
   - The model is instructed to reference these chunks when generating answers.

### How Source Attribution is Surfaced in the Response

Retrieved chunks are presented to the model as numbered sources such as:

```text
[Source 1]
<retrieved chunk text>

[Source 2]
<retrieved chunk text>

[Source 3]
<retrieved chunk text>
```

The model is then instructed to cite the supporting source when generating an answer. This allows users to identify which retrieved document contributed to a particular statement and improves transparency and trustworthiness of the generated response.

By combining semantic retrieval, strict prompt instructions, limited context windows, and explicit source attribution, the system encourages grounded responses and reduces the likelihood of unsupported or hallucinated answers.

---

## Evaluation Report

<!-- Run your 5 test questions from planning.md through your system and record the results.
     Be honest — a partially accurate or inaccurate result that you explain well is more
     valuable than a suspiciously perfect result. -->

| # | Question | Expected Answer Summary | RAG System Answer Summary | Evaluation |
|---|----------|------------------------|---------------------------|------------|
| 1 | What should I include in the opening paragraph of my statement of purpose? | The SOP should open with a compelling hook that establishes research interests and motivation early, connecting background to a specific academic or research direction rather than telling a generic life story. | The system stated that the opening paragraph should introduce the applicant, describe academic interests, explain how those interests developed, and highlight unique qualities or experiences. It cited multiple retrieved sources. | **Partially Correct.** The answer captured the need to introduce interests and motivation but did not explicitly emphasize the importance of a research-focused hook or avoiding generic autobiographical narratives. |
| 2 | What is the difference between an RA and a TA funding package for PhD students? | An RA (Research Assistantship) funds research work under a faculty member, while a TA (Teaching Assistantship) funds teaching-related responsibilities. Both often include stipends and tuition support. | The system correctly identified assistantships as funding tied to teaching and/or research responsibilities but stated that the retrieved documents did not provide enough information to distinguish between RA and TA roles. | **Partially Correct.** The system appropriately avoided hallucinating and acknowledged missing information, but it failed to provide the specific distinction between RA and TA funding packages contained in the expected answer. |
| 3 | What GRE scores does MIT EECS require for graduate admission? | MIT EECS does not require a GRE score and emphasizes research experience and recommendation letters over standardized test scores. | The system noted that the retrieved context did not explicitly mention MIT EECS GRE requirements and therefore responded that there was insufficient information in the provided documents. | **Incorrect Retrieval / Grounded Response.** The answer remained grounded and avoided guessing, but the retrieval stage did not surface sufficient evidence to answer the question correctly. |
| 4 | What visa do international students need to study in the US, and what documents are required? | Most international students require an F-1 visa along with a valid passport, Form I-20, proof of financial support, and visa application documentation. | The system identified student visa categories (F, J, or M visas) and discussed the general application process, but it stated that the required supporting documents were not present in the retrieved context. | **Partially Correct.** The visa information was generally accurate, but the answer was incomplete because it did not provide the specific required documents listed in the expected answer. |
| 5 | How should I approach the NSF GRFP personal statement differently from a standard SOP? | The NSF GRFP personal statement should explicitly address Intellectual Merit and Broader Impacts, emphasizing societal impact, leadership, outreach, and research potential in addition to academic achievements. | The system correctly explained that the NSF GRFP differs from a standard SOP by requiring explicit discussion of Intellectual Merit and Broader Impacts and noted that reviewers evaluate applicants differently from standard admissions committees. | **Correct.** The answer successfully captured the primary distinction between the NSF GRFP personal statement and a traditional statement of purpose while remaining grounded in the retrieved sources. |


---



## Failure Case Analysis

**Question that failed:**

What GRE scores does MIT EECS require for graduate admission?

**Expected Answer:**

MIT EECS does not have a minimum GRE cutoff and the GRE is optional or not required for many programs. The admissions process emphasizes research experience and recommendation letters more than standardized test scores.

**What the system returned:**

The system stated that it could not find information about MIT EECS GRE requirements in the retrieved documents and responded:

"I don't have enough information in the provided documents."

**Root cause (tied to a specific pipeline stage):**

The failure occurred during the retrieval stage. The retrieved context contained information about Berkeley EECS GRE policies but did not contain the relevant MIT EECS admissions information needed to answer the question. Since the correct chunk was not retrieved, the language model did not have sufficient evidence to generate the expected answer.

The generation stage behaved correctly by following the grounding instructions and refusing to answer without supporting evidence.

**What you would change to fix it:**

To improve retrieval, I would increase the number of retrieved chunks (`top_k`), experiment with a stronger embedding model, and use hybrid retrieval combining vector search with keyword matching. These changes would increase the likelihood of retrieving the correct MIT EECS admissions information.

## Spec Reflection

### One Way the Spec Helped During Implementation

The specification provided a clear roadmap for building the RAG pipeline, from document collection to retrieval and generation. Having the pipeline and chunking strategy planned in advance made implementation more organized and reduced trial-and-error during development.

### One Way My Implementation Diverged from the Spec, and Why

The final implementation added a BeautifulSoup fallback extractor in addition to Trafilatura because some webpages were not extracted reliably using a single method. I also chose a fixed-size token-based chunking strategy (512 tokens with 75-token overlap) because it was simple, consistent, and worked well across all document types in the corpus.

---

# AI Usage

## Instance 1

- **What I gave the AI:**
  
  I provided my document collection plan, source URLs, and chunking requirements from `planning.md`, including the desired chunk size (512 tokens), overlap (75 tokens), and the requirement to process webpage-based admissions resources.

- **What it produced:**
  
  The AI generated an ingestion and chunking pipeline that downloaded webpages, extracted text, cleaned the content, and split documents into chunks suitable for embedding.

- **What I changed or overrode:**
  
  I modified the generated ingestion code by adding a BeautifulSoup fallback when Trafilatura returned insufficient content. I also verified and adjusted the chunking implementation to use token-based chunking with `tiktoken` rather than character-based splitting to better match embedding model requirements.

## Instance 2

- **What I gave the AI:**
  
  I provided the project requirements for building a retrieval-augmented generation (RAG) system, including the need for grounded responses, source attribution, ChromaDB storage, and a strict retrieval-only prompt.

- **What it produced:**
  
  The AI generated code for embedding chunks using the `all-MiniLM-L6-v2` model, storing vectors in ChromaDB, retrieving relevant chunks, and constructing prompts for the language model.

- **What I changed or overrode:**
  
  I customized the system prompt to explicitly prevent the language model from using external knowledge and to require source citations. I also adjusted retrieval parameters and integrated source metadata so retrieved chunks could be traced back to their original documents.