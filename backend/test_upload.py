from rag import process_pdf
import traceback

try:
    process_pdf('uploads/OOPS in Java.pdf')
    print("SUCCESS")
except Exception as e:
    with open("err_upload.txt", "w") as f:
        f.write(traceback.format_exc())
    print("FAILED")

# Import the PDF processing function
# Try processing a PDF manually
# Detect errors
# Save full error details into a file
# Print SUCCESS or FAILED

# traceback helps capture detailed error information.
