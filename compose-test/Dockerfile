FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && python -m pip install --no-cache-dir --upgrade pip setuptools\
    && python -m pip install --no-cache-dir -r requirements.txt \
    && rm -rf /var/lib/apt/lists/*
COPY . .
ENTRYPOINT [ "python", "manage.py" ]
CMD [ "runserver", "0.0.0.0:8000" ]
# CMD [ "python", "manage.py", "runserver", "0.0.0.0:8000" ]
