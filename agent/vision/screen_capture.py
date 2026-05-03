import mss
import base64
from PIL import Image
import io

class VisionSystem:
    def capture_base64(self) -> str:
        with mss.mss() as sct:
            # Capture the primary monitor
            monitor = sct.monitors[1]
            sct_img = sct.grab(monitor)
            
            # Convert to PIL Image
            img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
            
            # Save to bytes and base64 encode
            buffered = io.BytesIO()
            # Compress slightly to save token space if passed to LLM
            img.save(buffered, format="JPEG", quality=70)
            img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
            
            return img_str

    # In a full implementation, we'd add methods here to query the VLM
