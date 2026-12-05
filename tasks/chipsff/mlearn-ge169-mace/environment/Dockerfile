FROM python:3.9-slim@sha256:2d97f6910b16bd338d3060f261f53f144965f755599aab1acda1e13cf1731b1b
WORKDIR /app
ENV MPLBACKEND=Agg \
    PYTHONPATH=/app/source
COPY requirements.lock /app/requirements.lock
RUN apt-get update \
    && apt-get install -y --no-install-recommends git build-essential \
    && python -m pip install --no-cache-dir --index-url https://pypi.org/simple \
        --extra-index-url https://download.pytorch.org/whl/cpu torch==2.8.0+cpu \
    && python -m pip install --no-cache-dir -r /app/requirements.lock
COPY source /app/source
COPY workflow /app/workflow
COPY data /app/data
COPY MACE_LICENSE.txt /app/MACE_LICENSE.txt
RUN mkdir -p /app/artifacts \
    && python -c 'from chipsff.calcs import setup_calculator; setup_calculator("mace", {})' \
    && echo '01bfe22100139f424713cf921144e5509cbe353d67aa9fa1be9c6e1e0ed35845  /root/.cache/mace/20231203mace128L1_epoch199model' | sha256sum -c - \
    && apt-get purge -y --auto-remove git build-essential \
    && rm -rf /var/lib/apt/lists/*
