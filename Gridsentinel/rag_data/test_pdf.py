
import fitz
import os

pdf_path = "documents/overcurrent_protection.pdf"

if os.path.exists(pdf_path):
    document = fitz.open(pdf_path)

    print("PDF opened successfully!")
    print("Total pages:", len(document))

    print("\nFirst page text:\n")
    print(document[0].get_text()[:1500])

    document.close()
else:
    print("PDF not found. Check the filename and documents folder.")
