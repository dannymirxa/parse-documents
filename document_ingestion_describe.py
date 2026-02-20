from typing import Any
from pathlib import Path
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.types.doc import ImageRefMode
from docling.datamodel.pipeline_options import (
    PictureDescriptionApiOptions,
    PdfPipelineOptions,
    TableStructureOptions,
    TableFormerMode)
from docling.datamodel.base_models import InputFormat
from docling.backend.pypdfium2_backend import PyPdfiumDocumentBackend

OLLAMA_URL = "http://localhost:11434"
# VLM_MODEL = "ministral-3:3b",
VLM_MODEL = "qwen3-vl:2b"
VLM_PROMPT = "You are a research paper document parser, Explain what you see from the image in 1 sentence"

PAGE_BREAK_PLACEHOLDER = " <!-- page_break -->"
IMAGE_DESCRIPTION_START = "<image_description>"
IMAGE_DESCRIPTION_END = "</image_description>"

def create_picture_description_options() -> PictureDescriptionApiOptions:
    return PictureDescriptionApiOptions(
        url=f"{OLLAMA_URL}/v1/chat/completions",
            params=dict[str, Any](
            model=VLM_MODEL,
            think=False,
            seed=42,
            max_completion_tokens=256),
        prompt=VLM_PROMPT,
        timeout=90,
    )

def create_pdf_pipeline_options() -> PdfPipelineOptions:
    return PdfPipelineOptions(
        enable_remote_services=True,
        do_ocr=False,
        do_table_structure=True,
        generate_picture_images=True,
        do_picture_description=True,
        table_structure_options=TableStructureOptions(
            mode=TableFormerMode.ACCURATE,
        ),
        picture_description_options=create_picture_description_options(),
    )

def process_document(pdf_path: str):
    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(
                pipeline_options=create_pdf_pipeline_options(),
                backend=PyPdfiumDocumentBackend
            )
        }
    )
    result = converter.convert(pdf_path)
    doc = result.document

    content = doc.export_to_markdown(
        image_mode=ImageRefMode.PLACEHOLDER,
        image_placeholder="",
        page_break_placeholder=PAGE_BREAK_PLACEHOLDER,
        include_annotations=True,
        mark_annotations=True,
    )


    content = content.replace(
        ' <!--<annotation kind="description">-->', IMAGE_DESCRIPTION_START
    )

    content = content.replace("<!--<annotation/>-->", IMAGE_DESCRIPTION_END)

    return content


if __name__=="__main__":
    # file_name = Path("sp500-analysis.pdf")
    file_name = Path("/mnt/c/Projects/parse-documents/1706.03762v7.pdf")
    md_content = process_document(f"{file_name}")
    Path(f"{file_name.stem}.md").write_text(md_content)
