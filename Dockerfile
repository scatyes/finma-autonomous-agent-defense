FROM python:3.12-slim
WORKDIR /app
COPY src/ /app/src/
ENV PYTHONPATH=/app/src
ENV FINMA_MASTER_SECRET=change_me_in_production
EXPOSE 8443
CMD ["python", "-m", "finma_enterprise_gateway"]