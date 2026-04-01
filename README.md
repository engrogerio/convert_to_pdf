
Step 1 — Prerequisites

Install Python from python.org (check "Add Python to PATH")
That's it — no manual pip installs needed

Step 2 — Build the exe (one time only)

Put both files (convert_to_pdf.py + build.bat) in the same folder
Double-click build.bat
It will automatically install all dependencies and compile the exe (~1 minute)
A convert_to_pdf.exe will appear in that same folder

Step 3 — Use it forever

Copy convert_to_pdf.exe to any folder you want to convert
Double-click it — it will convert everything in that folder and keep the window open so you can read the results


What's bundled inside the exe:

reportlab — text/code → PDF rendering
Pillow — image → PDF conversion
pypdf — PDF copying
PyInstaller — packages it all into a single self-contained file


Office files (.docx, .xlsx, etc.) additionally require LibreOffice installed on the machine — everything else works with zero external dependencies.