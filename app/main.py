import pytesseract
from PIL import Image
import os
import re
import json

# ---------- Tesseract Path ----------
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ---------- Project Base Folder ----------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------- Image Path ----------
image_path = os.path.join(BASE_DIR, "samples", "invoice.png")

# ---------- Load Image ----------
img = Image.open(image_path)
img = img.convert("RGB")

# ---------- OCR ----------
text = pytesseract.image_to_string(img)

print("\n===== Extracted Text =====\n")
print(text)

# ---------- Document Classification ----------
text_lower = text.lower()

if "invoice" in text_lower:
    doc_type = "Invoice"
elif "packing list" in text_lower:
    doc_type = "Packing List"
else:
    doc_type = "Unknown"

print("\n===== Document Type =====")
print(doc_type)

# ---------- Extract Invoice Number ----------
invoice_number = "Not Found"

match = re.search(r"invoice\s*no\s*[:\-]?\s*(\d+)", text, re.IGNORECASE)
if match:
    invoice_number = match.group(1)

print("\n===== Extracted Invoice Number =====")
print(invoice_number)

# ---------- Extract Invoice Date ----------
invoice_date = "Not Found"

date_patterns = [
    r"\d{2}[./-]\d{2}[./-]\d{4}",
    r"\d{4}[./-]\d{2}[./-]\d{2}"
]

for pattern in date_patterns:
    match = re.search(pattern, text)
    if match:
        invoice_date = match.group()
        break

print("\n===== Extracted Invoice Date =====")
print(invoice_date)

# ---------- Extract Vendor Name ----------
vendor_name = "Not Found"

lines = [line.strip() for line in text.split("\n") if line.strip()]

for line in lines:
    if "issued to" in line.lower():
        continue

    # Handle merged OCR line (Name + DATE)
    if "date" in line.lower():
        vendor_name = line.split("DATE")[0].strip()
        break

    # fallback plain name detection
    if re.match(r"^[A-Za-z\s]+$", line):
        vendor_name = line
        break

print("\n===== Extracted Vendor Name =====")
print(vendor_name)

# ---------- Save JSON Output ----------
output_data = {
    "Source File": os.path.basename(image_path),
    "Document Type": doc_type,
    "Vendor Name": vendor_name,
    "Invoice Number": invoice_number,
    "Invoice Date": invoice_date
}

output_path = os.path.join(BASE_DIR, "output", "result.json")

with open(output_path, "w") as f:
    json.dump(output_data, f, indent=4)

print("\n===== Output saved to output/result.json =====")
