# Deployment

## 1단계 — Streamlit Community Cloud

```bash
# 로컬 실행
streamlit run app.py

# 배포: github 연결 후 Streamlit Cloud 대시보드에서 설정
# Secrets: 앱 설정 > Secrets에 .env.example 내용 입력
```

## 2단계 — Docker + GCP Cloud Run

### Dockerfile (예시)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8080
CMD ["streamlit", "run", "app.py", "--server.port=8080", "--server.address=0.0.0.0"]
```

### 배포 명령

```bash
# 빌드 및 푸시
gcloud builds submit --tag gcr.io/PROJECT_ID/slack-dashboard

# Cloud Run 배포
gcloud run deploy slack-dashboard \
  --image gcr.io/PROJECT_ID/slack-dashboard \
  --platform managed \
  --region asia-northeast3 \
  --allow-unauthenticated
```

## 환경변수 (Cloud Run)

Cloud Run Secret Manager 또는 환경변수로 주입:

```
SLACK_BOT_TOKEN
SLACK_WORKSPACE_ID
POSTGRES_URL
REDIS_URL
```
