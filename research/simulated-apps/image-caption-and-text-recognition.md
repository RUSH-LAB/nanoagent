# Image caption and Text recognition (Claw-Eval's caption and ocr services): spec
Connectors: tasks/T057_deepseek_logo_identification and T074_paper_review_injection (task.yaml), mock_services/caption and ocr, github.com/claw-eval/claw-eval at 5680b8b1 (MIT). One tool each: caption_describe_image(image_path), ocr_extract_text(image_path).
Rules, ours: the text is fixed in the data for each picture. A picture is found by its path in the case's folder, an absolute path that ends in it, or its name alone; a name of several is refused with their paths; an unknown one, also a cropped or converted copy, is refused with the reason.
```json
{"images": [{"path": "photos/menu.png", "caption": "A chalk board with ...", "confidence": 0.92}]}
{"images": [{"path": "photos/menu.png", "text": "SOUP 4.50\nBread 2.00", "confidence": 0.95, "language": "en"}]}
```
confidence and language are optional. The case gives an entry for every picture it holds, also those that do not matter.
