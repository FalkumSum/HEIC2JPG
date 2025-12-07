import io
import zipfile
import os

import streamlit as st
from PIL import Image
from pillow_heif import register_heif_opener

# Register HEIC/HEIF support in Pillow
register_heif_opener()

st.set_page_config(page_title="HEIC → JPG Batch Converter", page_icon="🖼")

st.title("🖼 HEIC → JPG Converter. Lenes og Tinas program")
st.write(
    "Upload one or more `.heic` / `.heif` images and convert them to `.jpg` in a single click."
)

uploaded_files = st.file_uploader(
    "Upload HEIC files",
    type=["heic", "HEIC", "heif", "HEIF"],
    accept_multiple_files=True,
)

quality = st.slider("JPG quality", min_value=50, max_value=100, value=90)

show_previews = st.checkbox("Show image previews (may be slow for many files)", value=False)

convert_button = st.button("Convert to JPG")

if convert_button:
    if not uploaded_files:
        st.warning("Please upload at least one HEIC file first.")
    else:
        zip_buffer = io.BytesIO()

        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zipf:
            for file in uploaded_files:
                try:
                    # Read file into bytes buffer
                    file_bytes = file.read()
                    img_bytes = io.BytesIO(file_bytes)

                    # Open as Pillow image (HEIC support via pillow_heif)
                    img = Image.open(img_bytes)

                    # Ensure RGB mode for JPEG
                    if img.mode != "RGB":
                        img = img.convert("RGB")

                    # Build output filename
                    base_name, _ = os.path.splitext(file.name)
                    out_name = f"{base_name}.jpg"

                    # Save to in-memory buffer as JPEG
                    out_buffer = io.BytesIO()
                    img.save(out_buffer, format="JPEG", quality=quality)
                    out_buffer.seek(0)

                    # Write to ZIP archive
                    zipf.writestr(out_name, out_buffer.read())

                    # Optionally show a preview
                    if show_previews:
                        st.image(img, caption=out_name, use_column_width=True)

                except Exception as e:
                    st.error(f"Error converting {file.name}: {e}")

        zip_buffer.seek(0)

        st.success("Conversion finished! Download your JPGs below 👇")
        st.download_button(
            label="Download all as ZIP",
            data=zip_buffer,
            file_name="converted_jpgs.zip",
            mime="application/zip",
        )

st.markdown("---")
st.caption("Built with Streamlit, Pillow, and pillow-heif.")
