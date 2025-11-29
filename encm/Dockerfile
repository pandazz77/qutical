FROM ghcr.io/osgeo/gdal:alpine-small-latest

RUN apk add \
    python3 \
    py3-pip \
    py3-gdal \
    py3-flask \
    py3-flask-cors

WORKDIR /app
COPY . .

EXPOSE 8080
CMD ["python3","/app/app.py"]