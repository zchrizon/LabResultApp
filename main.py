from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import List

from fastapi import Depends
from fastapi import FastAPI
from fastapi import File
from fastapi import HTTPException
from fastapi import UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.params import Form
from fastapi.responses import FileResponse
from fastapi.responses import HTMLResponse
from fastapi.responses import Response
from sqlalchemy.orm import Session

from database import Base
from database import engine
from database import get_db
import models
from ocr import extract_text_from_file
import schemas


Base.metadata.create_all(bind=engine)


app = FastAPI(title="Lab Result Extraction")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.get("/")
def read_root() -> dict:
    return {"message": "Lab Result Extraction API is running"}


@app.get("/ui", response_class=HTMLResponse)
def ui() -> str:
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Lab Result Extraction</title>
        <style>
            body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: linear-gradient(135deg, #0f9bd7, #4bc0c8); color: #123047; }
            .app-shell { min-height: 100vh; display: flex; flex-direction: column; }
            .app-header { background: rgba(8, 29, 73, 0.9); color: #ffffff; padding: 20px 40px; box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25); display: flex; align-items: center; justify-content: space-between; }
            .brand { display: flex; align-items: center; gap: 12px; }
            .brand-logo { width: 40px; height: 40px; border-radius: 12px; background: radial-gradient(circle at 30% 30%, #ffdd57, #ff6b81); display: flex; align-items: center; justify-content: center; color: #081d49; font-weight: 700; font-size: 20px; }
            .brand-text-main { font-size: 24px; font-weight: 700; letter-spacing: 0.03em; }
            .brand-text-sub { font-size: 13px; opacity: 0.85; }
            .app-header-right { font-size: 13px; opacity: 0.9; }
            .app-main { flex: 1; display: flex; justify-content: center; padding: 32px 16px 40px; }
            .app-inner { width: 100%; max-width: 1100px; }
            .hero { background: rgba(255, 255, 255, 0.92); border-radius: 18px; padding: 20px 24px; box-shadow: 0 14px 35px rgba(0, 0, 0, 0.18); margin-bottom: 24px; display: flex; justify-content: space-between; align-items: center; gap: 16px; }
            .hero-text-main { font-size: 22px; font-weight: 700; margin-bottom: 4px; color: #081d49; }
            .hero-text-sub { font-size: 13px; color: #44607b; }
            .hero-pill { display: inline-flex; align-items: center; gap: 6px; background: linear-gradient(135deg, #4bc0c8, #c779d0); color: #ffffff; border-radius: 999px; padding: 6px 12px; font-size: 12px; font-weight: 500; }
            .hero-pill-dot { width: 8px; height: 8px; border-radius: 999px; background: #ffdd57; }
            .card-row { display: flex; gap: 24px; margin-bottom: 24px; flex-wrap: wrap; }
            .card { flex: 1; min-width: 280px; background: rgba(255, 255, 255, 0.96); border-radius: 18px; padding: 18px 18px 20px; box-shadow: 0 10px 28px rgba(0, 0, 0, 0.16); border: 1px solid rgba(255, 255, 255, 0.8); }
            .card-title { font-size: 16px; font-weight: 600; margin-bottom: 10px; color: #081d49; }
            .card-subtitle { font-size: 12px; color: #58708d; margin-bottom: 12px; }
            label { display: block; margin: 6px 0 2px; font-size: 12px; color: #364e68; }
            input, select { padding: 7px 8px; border-radius: 8px; border: 1px solid #c0c7d4; font-size: 13px; width: 100%; box-sizing: border-box; }
            input:focus, select:focus { outline: none; border-color: #0f9bd7; box-shadow: 0 0 0 2px rgba(15, 155, 215, 0.2); }
            button { margin-top: 10px; padding: 8px 14px; border-radius: 999px; border: none; font-size: 13px; font-weight: 600; cursor: pointer; background: linear-gradient(135deg, #0f9bd7, #4bc0c8); color: #ffffff; box-shadow: 0 6px 18px rgba(15, 155, 215, 0.4); transition: transform 0.1s ease, box-shadow 0.1s ease, opacity 0.15s ease; }
            button:hover { transform: translateY(-1px); box-shadow: 0 10px 24px rgba(15, 155, 215, 0.5); opacity: 0.95; }
            button:active { transform: translateY(0); box-shadow: 0 4px 10px rgba(15, 155, 215, 0.35); }
            .button-secondary { background: rgba(8, 29, 73, 0.06); color: #081d49; box-shadow: none; border-radius: 999px; padding-inline: 12px; }
            .button-secondary:hover { background: rgba(8, 29, 73, 0.1); box-shadow: none; }
            .inline-actions { display: flex; gap: 8px; margin-top: 8px; flex-wrap: wrap; }
            #message { margin-top: 8px; font-size: 13px; }
            .documents-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }
            .documents-title { font-size: 15px; font-weight: 600; color: #081d49; }
            .documents-note { font-size: 11px; color: #58708d; }
            .documents-box { background: rgba(255, 255, 255, 0.96); border-radius: 18px; padding: 16px 18px 18px; box-shadow: 0 10px 28px rgba(0, 0, 0, 0.16); border: 1px solid rgba(255, 255, 255, 0.8); }
            .document-card { border-radius: 12px; padding: 10px 10px 12px; margin-bottom: 10px; border: 1px solid #d4e2f2; background: linear-gradient(135deg, #ffffff, #f4f9ff); }
            .status { font-weight: 600; color: #0f4c81; font-size: 13px; }
            .status span { font-weight: 500; color: #10a37f; margin-left: 4px; }
            .meta { font-size: 11px; color: #6c7f98; margin-top: 2px; }
            pre { white-space: pre-wrap; background: #0f172a; color: #e5e7eb; padding: 8px; border-radius: 8px; max-height: 200px; overflow: auto; font-size: 12px; margin-top: 6px; }
            a { font-size: 12px; color: #0f9bd7; text-decoration: none; }
            a:hover { text-decoration: underline; }
            .badge { display: inline-block; background: rgba(16, 163, 127, 0.1); color: #10a37f; padding: 2px 8px; border-radius: 999px; font-size: 11px; margin-left: 8px; }
            @media (max-width: 768px) {
                .app-header { padding-inline: 20px; flex-direction: column; align-items: flex-start; gap: 8px; }
                .hero { flex-direction: column; align-items: flex-start; }
                .card-row { flex-direction: column; }
            }
        </style>
    </head>
    <body>
        <div class="app-shell">
            <header class="app-header">
                <div class="brand">
                    <div class="brand-logo">LR</div>
                    <div>
                        <div class="brand-text-main">Lab Result Extraction</div>
                        <div class="brand-text-sub">Patient-friendly capture of PDF and image lab reports</div>
                    </div>
                </div>
                <div class="app-header-right">
                    Securely upload results and view clear extracted text
                </div>
            </header>
            <main class="app-main">
                <div class="app-inner">
                    <section class="hero">
                        <div>
                            <div class="hero-pill">
                                <div class="hero-pill-dot"></div>
                                Instant OCR for patient lab results
                            </div>
                            <div class="hero-text-main">Upload, extract, and review results in one place.</div>
                            <div class="hero-text-sub">Create a patient, attach their PDF or image report, and scroll through the extracted text in seconds.</div>
                        </div>
                    </section>
                    <section class="card-row">
                        <div class="card">
                            <div class="card-title">Patients</div>
                            <div class="card-subtitle">Create or select a patient profile to link lab results.</div>
                            <form id="create-patient-form">
                                <label for="full_name">Full name</label>
                                <input id="full_name" name="full_name" type="text" required>
                                <label for="email">Email</label>
                                <input id="email" name="email" type="email">
                                <div class="inline-actions">
                                    <button type="submit">Create patient</button>
                                </div>
                            </form>
                            <div style="margin-top:14px;">
                                <label for="patient-select">Select patient <span class="badge">Step 1</span></label>
                                <select id="patient-select"></select>
                                <div class="inline-actions">
                                    <button type="button" class="button-secondary" id="refresh-patients">Refresh patients</button>
                                </div>
                            </div>
                        </div>
                        <div class="card">
                            <div class="card-title">Upload lab document</div>
                            <div class="card-subtitle">Attach a PDF or image result for the selected patient.</div>
                            <form id="upload-form">
                                <label for="file-input">Lab result file (PDF or image) <span class="badge">Step 2</span></label>
                                <input id="file-input" name="file" type="file" accept=".pdf,image/*" required>
                                <div class="inline-actions">
                                    <button type="submit">Upload and extract</button>
                                </div>
                            </form>
                            <div id="message"></div>
                        </div>
                    </section>
                    <section class="documents-box">
                        <div class="documents-header">
                            <div class="documents-title">Documents for selected patient</div>
                            <div class="documents-note">Load recent uploads and preview OCR text.</div>
                        </div>
                        <div class="inline-actions" style="margin-bottom:10px;">
                            <button type="button" class="button-secondary" id="load-documents">Load documents</button>
                        </div>
                        <div id="documents"></div>
                    </section>
                </div>
            </main>
        </div>

        <script>
            async function apiRequest(path, options) {
                const response = await fetch(path, options);
                if (!response.ok) {
                    const text = await response.text();
                    throw new Error(text || ("Request failed with status " + response.status));
                }
                const contentType = response.headers.get("content-type") || "";
                if (contentType.indexOf("application/json") !== -1) {
                    return await response.json();
                }
                return await response.text();
            }

            async function loadPatients() {
                try {
                    const patients = await apiRequest("/patients");
                    const select = document.getElementById("patient-select");
                    select.innerHTML = "";
                    if (patients.length === 0) {
                        const option = document.createElement("option");
                        option.value = "";
                        option.textContent = "No patients yet";
                        select.appendChild(option);
                        return;
                    }
                    for (const p of patients) {
                        const option = document.createElement("option");
                        option.value = p.id;
                        option.textContent = p.full_name + " (ID " + p.id + ")";
                        select.appendChild(option);
                    }
                } catch (error) {
                    showMessage(error.message);
                }
            }

            async function createPatient(event) {
                event.preventDefault();
                const fullName = document.getElementById("full_name").value.trim();
                const email = document.getElementById("email").value.trim();
                if (!fullName) {
                    showMessage("Full name is required");
                    return;
                }
                try {
                    const body = JSON.stringify({ full_name: fullName, email: email || null });
                    const patient = await apiRequest("/patients", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: body
                    });
                    document.getElementById("create-patient-form").reset();
                    await loadPatients();
                    const select = document.getElementById("patient-select");
                    select.value = patient.id;
                    showMessage("Patient created (ID " + patient.id + ")", false);
                } catch (error) {
                    showMessage(error.message);
                }
            }

            async function uploadDocument(event) {
                event.preventDefault();
                const select = document.getElementById("patient-select");
                const patientId = select.value;
                if (!patientId) {
                    showMessage("Select a patient first");
                    return;
                }
                const fileInput = document.getElementById("file-input");
                if (!fileInput.files.length) {
                    showMessage("Choose a file to upload");
                    return;
                }
                const formData = new FormData();
                formData.append("patient_id", patientId);
                formData.append("file", fileInput.files[0]);
                try {
                    showMessage("Uploading and processing document...", false);
                    const doc = await apiRequest("/lab-documents/upload", {
                        method: "POST",
                        body: formData
                    });
                    document.getElementById("upload-form").reset();
                    showMessage("Document processed with status: " + doc.status, false);
                    await loadDocuments();
                } catch (error) {
                    showMessage(error.message);
                }
            }

            async function loadDocuments() {
                const select = document.getElementById("patient-select");
                const patientId = select.value;
                if (!patientId) {
                    showMessage("Select a patient first");
                    return;
                }
                try {
                    const docs = await apiRequest("/patients/" + patientId + "/lab-documents");
                    const container = document.getElementById("documents");
                    container.innerHTML = "";
                    if (docs.length === 0) {
                        container.textContent = "No documents yet.";
                        return;
                    }
                    for (const d of docs) {
                        const div = document.createElement("div");
                        div.className = "document-card";
                        const status = document.createElement("div");
                        status.className = "status";
                        status.textContent = d.original_filename + " (" + d.status + ")";
                        div.appendChild(status);
                        const meta = document.createElement("div");
                        meta.textContent = "Created: " + (d.created_at || "") + (d.processed_at ? " | Processed: " + d.processed_at : "");
                        div.appendChild(meta);
                        if (d.ocr_text) {
                            const pre = document.createElement("pre");
                            const text = d.ocr_text.length > 1200 ? d.ocr_text.slice(0, 1200) + "..." : d.ocr_text;
                            pre.textContent = text;
                            div.appendChild(pre);
                        }
                        const actions = document.createElement("div");
                        const viewLink = document.createElement("a");
                        viewLink.href = "/lab-documents/" + d.id + "/ocr";
                        viewLink.target = "_blank";
                        viewLink.textContent = "View full OCR";
                        viewLink.style.marginRight = "12px";
                        actions.appendChild(viewLink);
                        const textLink = document.createElement("a");
                        textLink.href = "/lab-documents/" + d.id + "/text";
                        textLink.textContent = "Download text";
                        textLink.style.marginRight = "12px";
                        actions.appendChild(textLink);
                        const wordLink = document.createElement("a");
                        wordLink.href = "/lab-documents/" + d.id + "/docx";
                        wordLink.textContent = "Download Word";
                        wordLink.style.marginRight = "12px";
                        actions.appendChild(wordLink);
                        const downloadLink = document.createElement("a");
                        downloadLink.href = "/lab-documents/" + d.id + "/file";
                        downloadLink.textContent = "Download file";
                        actions.appendChild(downloadLink);
                        div.appendChild(actions);
                        container.appendChild(div);
                    }
                } catch (error) {
                    showMessage(error.message);
                }
            }

            function showMessage(message, isError) {
                if (isError === undefined) {
                    isError = true;
                }
                const element = document.getElementById("message");
                element.style.color = isError ? "#d9534f" : "#5cb85c";
                element.textContent = message;
            }

            document.getElementById("create-patient-form").addEventListener("submit", createPatient);
            document.getElementById("upload-form").addEventListener("submit", uploadDocument);
            document.getElementById("refresh-patients").addEventListener("click", loadPatients);
            document.getElementById("load-documents").addEventListener("click", loadDocuments);

            loadPatients();
        </script>
    </body>
    </html>
    """


@app.post("/patients", response_model=schemas.PatientRead)
def create_patient(
    patient: schemas.PatientCreate, db: Session = Depends(get_db)
) -> schemas.PatientRead:
    db_patient = models.Patient(full_name=patient.full_name, email=patient.email)
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient


@app.get("/patients", response_model=List[schemas.PatientRead])
def list_patients(db: Session = Depends(get_db)) -> List[schemas.PatientRead]:
    patients = db.query(models.Patient).all()
    return patients


@app.get("/patients/{patient_id}", response_model=schemas.PatientRead)
def get_patient(
    patient_id: int, db: Session = Depends(get_db)
) -> schemas.PatientRead:
    patient = db.query(models.Patient).get(patient_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


def _validate_content_type(content_type: str) -> None:
    if content_type.startswith("image/"):
        return
    if content_type == "application/pdf":
        return
    raise HTTPException(status_code=400, detail="Unsupported file type")


def _save_uploaded_file(upload_file: UploadFile) -> Path:
    file_ext = Path(upload_file.filename).suffix
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
    file_name = f"{timestamp}{file_ext}"
    destination = UPLOAD_DIR / file_name
    contents = upload_file.file.read()
    destination.write_bytes(contents)
    return destination


@app.post("/lab-documents/upload", response_model=schemas.LabDocumentRead)
def upload_lab_document(
    patient_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> schemas.LabDocumentRead:
    patient = db.query(models.Patient).get(patient_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    if not file.filename:
        raise HTTPException(status_code=400, detail="File is required")
    if not file.content_type:
        raise HTTPException(status_code=400, detail="Missing content type")
    _validate_content_type(file.content_type)
    saved_path = _save_uploaded_file(file)
    lab_document = models.LabDocument(
        patient_id=patient.id,
        original_filename=file.filename,
        content_type=file.content_type,
        storage_path=str(saved_path),
        status="processing",
        created_at=datetime.utcnow(),
    )
    db.add(lab_document)
    db.commit()
    db.refresh(lab_document)
    try:
        extracted_text = extract_text_from_file(str(saved_path))
    except Exception as exc:
        lab_document.status = "failed"
        lab_document.ocr_text = str(exc)
        lab_document.processed_at = datetime.utcnow()
        db.add(lab_document)
        db.commit()
        db.refresh(lab_document)
        raise HTTPException(
            status_code=500, detail="Failed to process document"
        ) from exc
    lab_document.status = "processed"
    lab_document.ocr_text = extracted_text
    lab_document.processed_at = datetime.utcnow()
    db.add(lab_document)
    db.commit()
    db.refresh(lab_document)
    return lab_document


@app.get(
    "/lab-documents/{document_id}",
    response_model=schemas.LabDocumentRead,
)
def get_lab_document(
    document_id: int, db: Session = Depends(get_db)
) -> schemas.LabDocumentRead:
    lab_document = db.query(models.LabDocument).get(document_id)
    if lab_document is None:
        raise HTTPException(status_code=404, detail="Lab document not found")
    return lab_document


@app.get("/lab-documents/{document_id}/text")
def download_lab_document_text(
    document_id: int, db: Session = Depends(get_db)
) -> Response:
    lab_document = db.query(models.LabDocument).get(document_id)
    if lab_document is None:
        raise HTTPException(status_code=404, detail="Lab document not found")
    text_content = lab_document.ocr_text or ""
    filename = Path(lab_document.original_filename).stem or "lab_document"
    headers = {
        "Content-Disposition": f'attachment; filename="{filename}.txt"',
    }
    return Response(content=text_content, media_type="text/plain; charset=utf-8", headers=headers)


@app.get("/lab-documents/{document_id}/docx")
def download_lab_document_docx(
    document_id: int, db: Session = Depends(get_db)
) -> Response:
    lab_document = db.query(models.LabDocument).get(document_id)
    if lab_document is None:
        raise HTTPException(status_code=404, detail="Lab document not found")
    try:
        from docx import Document
    except ImportError:
        raise HTTPException(status_code=500, detail="python-docx is not installed")
    document = Document()
    text_content = lab_document.ocr_text or ""
    if text_content:
        for line in text_content.splitlines():
            document.add_paragraph(line)
    else:
        document.add_paragraph("")
    buffer = BytesIO()
    document.save(buffer)
    buffer.seek(0)
    filename = Path(lab_document.original_filename).stem or "lab_document"
    headers = {
        "Content-Disposition": f'attachment; filename="{filename}.docx"',
    }
    return Response(
        content=buffer.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers=headers,
    )


@app.get(
    "/patients/{patient_id}/lab-documents",
    response_model=List[schemas.LabDocumentRead],
)
def list_patient_documents(
    patient_id: int, db: Session = Depends(get_db)
) -> List[schemas.LabDocumentRead]:
    documents = (
        db.query(models.LabDocument)
        .filter(models.LabDocument.patient_id == patient_id)
        .order_by(models.LabDocument.created_at.desc())
        .all()
    )
    return documents


@app.get("/lab-documents/{document_id}/file")
def download_lab_document_file(
    document_id: int, db: Session = Depends(get_db)
) -> FileResponse:
    lab_document = db.query(models.LabDocument).get(document_id)
    if lab_document is None:
        raise HTTPException(status_code=404, detail="Lab document not found")
    file_path = Path(lab_document.storage_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found on server")
    return FileResponse(
        path=str(file_path),
        media_type=lab_document.content_type,
        filename=lab_document.original_filename,
    )


@app.get("/lab-documents/{document_id}/ocr", response_class=HTMLResponse)
def view_lab_document_ocr(
    document_id: int, db: Session = Depends(get_db)
) -> str:
    lab_document = db.query(models.LabDocument).get(document_id)
    if lab_document is None:
        raise HTTPException(status_code=404, detail="Lab document not found")
    ocr_text = lab_document.ocr_text or ""
    title = f"OCR for {lab_document.original_filename}"
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>{title}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h1 {{ margin-bottom: 10px; }}
            pre {{ white-space: pre-wrap; background: #f7f7f7; padding: 12px; border-radius: 4px; max-height: 80vh; overflow: auto; }}
            a {{ text-decoration: none; color: #337ab7; }}
        </style>
    </head>
    <body>
        <h1>{title}</h1>
        <p><a href="/ui">&larr; Back to main UI</a></p>
        <pre>{ocr_text}</pre>
    </body>
    </html>
    """
