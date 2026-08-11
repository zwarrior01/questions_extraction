import os, sys
sys.path.append('c:/Users/namei/Downloads/projectAntigravity/app2/question_extract')
from backend.services.extractor import process_question_page
from dotenv import load_dotenv
import json

load_dotenv('c:/Users/namei/Downloads/projectAntigravity/app2/question_extract/backend/.env')

uploads = 'c:/Users/namei/Downloads/projectAntigravity/app2/question_extract/static/uploads'
if not os.path.exists(uploads):
    uploads = 'c:/Users/namei/Downloads/projectAntigravity/app2/question_extract/backend/static/uploads'

images = [os.path.join(uploads, f) for f in os.listdir(uploads) if f.endswith('.jpeg') or f.endswith('.jpg')]

if not images:
    with open('c:/Users/namei/Downloads/projectAntigravity/app2/question_extract/test_output.json', 'w') as f:
        f.write('No images found in ' + uploads)
else:
    img = max(images, key=os.path.getmtime)
    api_key = os.getenv('META_API_KEY')
    try:
        qs = process_question_page(img, api_key, model_name='muse-spark-1.2-contributor')
        with open('c:/Users/namei/Downloads/projectAntigravity/app2/question_extract/test_output.json', 'w') as f:
            json.dump(qs, f, indent=2)
    except Exception as e:
        with open('c:/Users/namei/Downloads/projectAntigravity/app2/question_extract/test_output.json', 'w') as f:
            f.write(str(e))
