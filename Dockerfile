from python:3.13-slim

RUN pip install streamlit

WORKDIR /app

COPY app.py .

CMD streamlit run app.py --server.port 8501 --server.address 0.0.0.0