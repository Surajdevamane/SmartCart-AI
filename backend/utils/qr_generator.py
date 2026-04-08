"""
SmartCart AI — QR Code Generator
Generates QR codes containing transaction details, returned as base64 PNG.
"""

import qrcode
import io, base64, json

def generate_qr(transaction_data: dict) -> str:
    """
    Generate a QR code PNG from transaction data.
    Returns a base64-encoded string suitable for embedding in <img> tags.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )

    # Encode essential fields
    payload = json.dumps({
        'transaction_id': transaction_data.get('transaction_id', ''),
        'total': transaction_data.get('total', 0),
        'items_count': transaction_data.get('items_count', 0),
        'timestamp': transaction_data.get('timestamp', ''),
        'status': transaction_data.get('status', 'paid')
    })

    qr.add_data(payload)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#0f172a", back_color="#ffffff")

    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)

    b64 = base64.b64encode(buf.read()).decode('utf-8')
    return f"data:image/png;base64,{b64}"
