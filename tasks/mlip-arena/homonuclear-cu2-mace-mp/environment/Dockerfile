FROM python:3.11-slim@sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34

WORKDIR /app
COPY requirements.lock /tmp/requirements.lock
RUN python -m pip install --no-cache-dir -r /tmp/requirements.lock

RUN mkdir -p /opt/mlip-arena && python -c 'import hashlib, pathlib, urllib.request; url="https://github.com/ACEsuit/mace-foundations/releases/download/mace_mp_0/2023-12-03-mace-128-L1_epoch-199.model"; path=pathlib.Path("/opt/mlip-arena/model.model"); urllib.request.urlretrieve(url, path); digest=hashlib.sha256(path.read_bytes()).hexdigest(); expected="01bfe22100139f424713cf921144e5509cbe353d67aa9fa1be9c6e1e0ed35845"; print("checkpoint_sha256", digest); digest == expected or (_ for _ in ()).throw(SystemExit("MACE checkpoint SHA256 mismatch"))'

COPY sitecustomize.py /usr/local/lib/python3.11/site-packages/sitecustomize.py
COPY agent_view /app/agent_view
