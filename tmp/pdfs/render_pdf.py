from pathlib import Path
import pypdfium2 as pdfium

source = Path("output/pdf/sani-construction-user-guide.pdf")
output = Path("tmp/pdfs/rendered")
output.mkdir(parents=True, exist_ok=True)
pdf = pdfium.PdfDocument(str(source))
for index in range(len(pdf)):
    page = pdf[index]
    bitmap = page.render(scale=1.4)
    bitmap.to_pil().save(output / f"page-{index + 1}.png")
    page.close()
print(f"rendered {len(pdf)} pages")
