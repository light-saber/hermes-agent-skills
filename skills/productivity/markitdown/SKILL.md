---
name: markitdown
description: Use when converting PDF, PowerPoint, Word, Excel, images, or other office documents to Markdown for analysis. Converts files to clean markdown via markitdown CLI.
version: 1.0.0
author: <user>
license: MIT
metadata:
  hermes:
    tags: [document-conversion, pdf, office, markdown, ocr]
    related_skills: [ocr-and-documents, nano-pdf]
support_files: [references/vision-setup.md]
---

# MarkItDown — Document to Markdown Converter

## Overview
MarkItDown is Microsoft's Python tool for converting various file formats (PDF, PowerPoint, Word, Excel, images, audio, HTML, etc.) to clean Markdown. Useful when you need to extract and analyze content from binary document formats.

## When to Use
- User shares a PDF, DOCX, PPTX, or XLSX file and wants the content analyzed
- Extracting text from images (OCR support built-in)
- Transcribing audio files to text
- Converting ZIP archives containing mixed document types
- Extracting content from YouTube URLs or EPUBs

**Don't use for:** Plain text, CSV, JSON (use direct file reading instead).

## Installation

```bash
pip install 'markitdown[all]'
```

Requires Python 3.10+.

## Usage

### Convert a file to markdown
```bash
markitdown /path/to/file.pdf
```

### Output to a specific file
```bash
markitdown /path/to/file.pdf -o output.md
```

### Convert from stdin
```bash
cat file.docx | markitdown --input-format docx
```

### Supported formats
| Format | Extension | Notes |
|--------|----------|-------|
| PDF | .pdf | Text + table extraction |
| PowerPoint | .pptx | Slides, text, structure |
| Word | .docx | Text, headings, tables |
| Excel | .xlsx | Sheet data, tables |
| Images | .jpg, .png | OCR text extraction |
| Audio | .mp3, .wav | Speech transcription |
| HTML | .html | Web page content |
| CSV | .csv | Tabular data |
| ZIP | .zip | Iterates over contents |

## Image Analysis — Vision Toolset vs markitdown

For general **visual understanding** (describing scenes, identifying objects, reading text from photos, explaining charts/diagrams):

1. **Try the `vision` toolset first** — it is enabled in this environment. Check `hermes tools list | grep vision`. If the toolset reports `disabled` or returns no tool, the vision API is not configured. Proceed to step 2.

2. **API key required** — the vision toolset needs `OPENROUTER_API_KEY` or `GOOGLE_API_KEY` set in `~/.hermes/.env`. See `references/vision-setup.md` for the full diagnostic and setup procedure.

3. **Fallback: markitdown for text extraction from images** — if the vision API is unavailable, markitdown can OCR text from images (`markitdown image.png`), but it cannot describe visual content (scenes, objects, charts).

## Common Pitfalls
1. **Large files** — markitdown processes the full file in memory; very large PDFs may be slow.
2. **Image OCR** — requires pytesseract or similar OCR engine; may need `tesseract` system package.
3. **Vision toolset shows enabled but returns no result** — almost always means no API key configured. Do NOT retry; set up the API key per `references/vision-setup.md`.
3. **Protected/Password-protected PDFs** — markitdown has NO `--password` flag. It will error or produce nothing. To handle password-protected PDFs:
   - **Check available libraries first:** `pip3 list | grep -iE "pdf|pypdf|mupdf|fitz|pike"` — this environment had `pypdfium2` available.
   - **Use pypdfium2 to decrypt and extract text directly** (no external password tool needed):
     ```python
     python3 -c "
     import pypdfium2 as pdf
     doc = pdf.PdfDocument('/path/to/file.pdf', password='PASSWORD')
     print(f'Pages: {len(doc)}')
     for i in range(len(doc)):
         page = doc[i]
         tc = page.get_textpage()
         print(tc.get_text_bounded())
     "
     ```
   - **Alternatively:** `pip install pypdf` and use `PdfReader(file, password='...').pages[0].extract_text()`
4. **Output format** — output is LLM-friendly Markdown, not a faithful replica of the original formatting.
5. **Overlapping with ocr-and-documents** — both handle PDF/text extraction. Use markitdown for office docs (DOCX, PPTX, XLSX) and markdown conversion; use ocr-and-documents for scanned PDFs and image-based OCR.

## Verification
```bash
markitdown --version   # check installation
markitdown --help      # see all options
```
